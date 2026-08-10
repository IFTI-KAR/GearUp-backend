import { z } from "zod";

export const createRentalSchema = z.object({
  body: z
    .object({
      startDate: z.string().datetime({ message: "startDate must be a valid ISO date" }),
      endDate: z.string().datetime({ message: "endDate must be a valid ISO date" }),
      notes: z.string().optional(),
      quantity: z.number().int().positive().optional(),
      gearId: z.string().min(1).optional(),
      items: z
        .array(
          z
            .object({
              gearItemId: z.string().uuid("Invalid gear item id"),
              quantity: z.number().int().positive("Quantity must be a positive integer"),
            })
            .strict()
        )
        .optional(),
    })
    .strict()
    .refine((data) => data.gearId || (data.items && data.items.length > 0), {
      message: "Either gearId or at least one gear item is required",
      path: ["gearId"],
    })
    .refine((data) => new Date(data.endDate) > new Date(data.startDate), {
      message: "endDate must be after startDate",
      path: ["endDate"],
    }),
});

export const updateRentalSchema = z.object({
  body: z
    .object({
      status: z
        .enum(["PLACED", "CONFIRMED", "PAID", "PICKED_UP", "RETURNED", "CANCELLED"], {
          message: "Invalid order status",
        })
        .optional(),
      paymentStatus: z.string().optional(),
      paymentId: z.string().optional(),
    })
    .strict()
    .refine((data) => data.status || data.paymentStatus, {
      message: "status is required",
      path: ["status"],
    }),
  params: z.object({
    id: z.string().uuid("Invalid rental order id"),
  }),
});

export const rentalQuerySchema = z.object({
  query: z
    .object({
      customerId: z.string().optional(),
      providerId: z.string().optional(),
    })
    .partial(),
});

export const rentalIdParamSchema = z.object({
  params: z.object({
    id: z.string().uuid("Invalid rental order id"),
  }),
});