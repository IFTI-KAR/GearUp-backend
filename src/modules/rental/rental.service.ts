import { Prisma, Role, OrderStatus } from "@prisma/client";
import prisma from "../../config/prisma";
import { ApiError } from "../../utils/ApiError";

interface CreateRentalInput {
  startDate: string;
  endDate: string;
  notes?: string;
  gearId?: string;
  quantity?: number;
  items?: { gearItemId: string; quantity: number }[];
}

const msPerDay = 1000 * 60 * 60 * 24;

const toDateOnly = (d: Date | string) =>
  new Date(d).toISOString().slice(0, 10);

/**
 * Transforms a Prisma RentalOrder (with items, customer, payments)
 * into the flat frontend RentalOrder contract.
 */
export function formatRentalForFrontend(order: any) {
  const firstItem = order.items && order.items[0];
  const gear = firstItem?.gearItem || null;
  const provider = gear?.provider || null;
  const lastPayment =
    order.payments && order.payments.length > 0
      ? order.payments[order.payments.length - 1]
      : null;

  const totalAmount =
    Number(order.totalAmount) ||
    (order.items || []).reduce((acc: number, it: any) => acc + Number(it.subtotal ?? 0), 0);

  return {
    id: order.id,
    gearId: gear?.id || firstItem?.gearItemId || "",
    gearTitle: gear?.name || "Rental Equipment",
    gearImage: (gear?.images && gear.images[0]) || "",
    customerId: order.customerId,
    customerName: order.customer?.name || (order.customerId ? "Customer" : ""),
    customerEmail: order.customer?.email || "",
    providerId: provider?.id || gear?.providerId || firstItem?.gearItem?.providerId || "",
    providerName: provider?.name || gear?.providerName || "Provider",
    startDate: toDateOnly(order.startDate),
    endDate: toDateOnly(order.endDate),
    totalDays: firstItem?.days || Math.max(Math.ceil((new Date(order.endDate).getTime() - new Date(order.startDate).getTime()) / msPerDay), 1),
    pricePerDay: gear ? Number(gear.pricePerDay) : Number(firstItem?.pricePerDay ?? 0),
    totalPrice: totalAmount,
    status: order.status,
    paymentStatus: lastPayment?.status || "PENDING",
    paymentId: lastPayment?.id || lastPayment?.transactionId || undefined,
    createdAt: order.createdAt instanceof Date ? order.createdAt.toISOString() : order.createdAt,
    updatedAt: order.updatedAt instanceof Date ? order.updatedAt.toISOString() : order.updatedAt,
  };
}

const rentalInclude = {
  items: {
    include: {
      gearItem: { include: { provider: { select: { id: true, name: true, email: true } } } },
    },
  },
  customer: { select: { id: true, name: true, email: true } },
  payments: true,
} as const;

export const createRentalOrder = async (customerId: string, input: CreateRentalInput) => {
  const startDate = new Date(input.startDate);
  const endDate = new Date(input.endDate);
  const days = Math.max(Math.ceil((endDate.getTime() - startDate.getTime()) / msPerDay), 1);

  const items =
    input.items && input.items.length > 0
      ? input.items
      : input.gearId
      ? [{ gearItemId: input.gearId, quantity: input.quantity || 1 }]
      : [];

  if (items.length === 0) {
    throw ApiError.badRequest("At least one gear item is required");
  }

  const order = await prisma.$transaction(async (tx) => {
    let totalAmount = new Prisma.Decimal(0);
    const orderItemsData: {
      gearItemId: string;
      quantity: number;
      pricePerDay: Prisma.Decimal;
      days: number;
      subtotal: Prisma.Decimal;
    }[] = [];

    for (const item of items) {
      const gear = await tx.gearItem.findUnique({ where: { id: item.gearItemId } });
      if (!gear) {
        throw ApiError.notFound(`Gear item not found: ${item.gearItemId}`);
      }
      if (gear.status !== "ACTIVE") {
        throw ApiError.badRequest(`Gear item is not available for rent: ${gear.name}`);
      }
      if (gear.quantityAvailable < item.quantity) {
        throw ApiError.badRequest(
          `Insufficient stock for "${gear.name}". Available: ${gear.quantityAvailable}`
        );
      }

      const subtotal = gear.pricePerDay.mul(item.quantity).mul(days);
      totalAmount = totalAmount.add(subtotal);

      orderItemsData.push({
        gearItemId: gear.id,
        quantity: item.quantity,
        pricePerDay: gear.pricePerDay,
        days,
        subtotal,
      });

      await tx.gearItem.update({
        where: { id: gear.id },
        data: { quantityAvailable: { decrement: item.quantity } },
      });
    }

    const created = await tx.rentalOrder.create({
      data: {
        customerId,
        startDate,
        endDate,
        totalAmount,
        notes: input.notes,
        items: { create: orderItemsData },
      },
      include: rentalInclude,
    });

    return created;
  });

  return formatRentalForFrontend(order);
};

export const getUserRentalOrders = async (
  userId: string,
  role: Role,
  query: { customerId?: string; providerId?: string } = {}
) => {
  if (role === "ADMIN") {
    const customerId = query.customerId || userId;
    const orders = await prisma.rentalOrder.findMany({
      where: customerId ? { customerId } : undefined,
      include: rentalInclude,
      orderBy: { createdAt: "desc" },
    });
    return orders.map(formatRentalForFrontend);
  }

  if (role === "PROVIDER") {
    const orders = await prisma.rentalOrder.findMany({
      where: {
        items: { some: { gearItem: { providerId: query.providerId || userId } } },
      },
      include: rentalInclude,
      orderBy: { createdAt: "desc" },
    });
    return orders.map(formatRentalForFrontend);
  }

  const orders = await prisma.rentalOrder.findMany({
    where: { customerId: query.customerId || userId },
    include: rentalInclude,
    orderBy: { createdAt: "desc" },
  });
  return orders.map(formatRentalForFrontend);
};

export const getRentalOrderById = async (orderId: string, userId: string, role: Role) => {
  const order = await prisma.rentalOrder.findUnique({
    where: { id: orderId },
    include: rentalInclude,
  });

  if (!order) {
    throw ApiError.notFound("Rental order not found");
  }

  const isOwner = order.customerId === userId;
  const isProviderOfAnItem = order.items.some((item) => item.gearItem.providerId === userId);

  if (role !== "ADMIN" && !isOwner && !isProviderOfAnItem) {
    throw ApiError.forbidden("You do not have permission to view this order");
  }

  return formatRentalForFrontend(order);
};

export const updateOrderStatus = async (
  orderId: string,
  userId: string,
  role: Role,
  status: string
) => {
  const order = await prisma.rentalOrder.findUnique({
    where: { id: orderId },
    include: { items: { select: { gearItem: { select: { providerId: true } } } } },
  });

  if (!order) {
    throw ApiError.notFound("Rental order not found");
  }

  const isProviderOfAnItem = order.items.some((item) => item.gearItem.providerId === userId);
  if (role !== "ADMIN" && !isProviderOfAnItem) {
    throw ApiError.forbidden("You do not have permission to update this order");
  }

  const allowed: OrderStatus[] = ["PLACED", "CONFIRMED", "PAID", "PICKED_UP", "RETURNED", "CANCELLED"];
  if (!allowed.includes(status as OrderStatus)) {
    throw ApiError.badRequest(`Invalid order status: ${status}`);
  }

  const updated = await prisma.rentalOrder.update({
    where: { id: orderId },
    data: { status: status as OrderStatus },
    include: rentalInclude,
  });

  return formatRentalForFrontend(updated);
};

export const cancelRentalOrder = async (orderId: string, customerId: string) => {
  const order = await prisma.rentalOrder.findUnique({
    where: { id: orderId },
    include: { items: true },
  });

  if (!order) {
    throw ApiError.notFound("Rental order not found");
  }
  if (order.customerId !== customerId) {
    throw ApiError.forbidden("You do not have permission to cancel this order");
  }
  if (!["PLACED", "CONFIRMED"].includes(order.status)) {
    throw ApiError.badRequest(`Order in status ${order.status} can no longer be cancelled`);
  }

  return prisma.$transaction(async (tx) => {
    for (const item of order.items) {
      await tx.gearItem.update({
        where: { id: item.gearItemId },
        data: { quantityAvailable: { increment: item.quantity } },
      });
    }
    return tx.rentalOrder.update({ where: { id: orderId }, data: { status: "CANCELLED" } });
  });
};
