# GearUp 🏋️ — Backend API

**"Rent Sports & Outdoor Gear Instantly"**

A backend API for a sports and outdoor equipment rental service. Customers browse gear, place rental orders, and pay via Stripe. Providers manage gear inventory and fulfill orders. Admins oversee users, gear, orders, and categories.

---

## Tech Stack

- **Node.js + Express** — REST API
- **TypeScript**
- **PostgreSQL + Prisma ORM**
- **JWT** — authentication (access token)
- **Stripe** — payment integration (Checkout Sessions + webhooks)
- **Zod** — request validation
- **bcryptjs** — password hashing

---

## Getting Started

### 1. Install dependencies

```bash
npm install
```

### 2. Configure environment variables

Copy `.env.example` to `.env` and fill in real values:

```bash
cp .env.example .env
```

Required:
- `DATABASE_URL` — your Postgres connection string
- `JWT_ACCESS_SECRET`, `JWT_REFRESH_SECRET` — any long random strings
- `STRIPE_SECRET_KEY` — from your Stripe dashboard (test mode is fine)
- `STRIPE_WEBHOOK_SECRET` — from `stripe listen` (see below) or your Stripe webhook endpoint config

### 3. Set up the database

```bash
npx prisma generate
npx prisma migrate dev --name init
npm run seed
```

The seed script creates:
- An **admin** account (`ADMIN_EMAIL` / `ADMIN_PASSWORD` from `.env`, defaults to `admin@gearup.com` / `Admin@123`)
- A sample **provider** (`provider@gearup.com` / `Provider@123`)
- A sample **customer** (`customer@gearup.com` / `Customer@123`)
- Sample categories and gear items

### 4. Run the server

```bash
npm run dev      # development, with hot-reload
npm run build    # compile TypeScript
npm start        # run compiled build
```

Server starts on `http://localhost:5000` by default.

### 5. Stripe webhook (local development)

Use the Stripe CLI to forward webhook events to your local server:

```bash
stripe listen --forward-to localhost:5000/api/payments/webhook
```

Copy the `whsec_...` value it prints into `STRIPE_WEBHOOK_SECRET` in `.env`.

If you don't want to run the Stripe CLI, use `POST /api/payments/confirm` instead — it verifies the Checkout Session status directly with Stripe's API without needing a webhook.

---

## Roles

| Role | Description |
|------|-------------|
| **Customer** | Browses gear, places rental orders, pays via Stripe, tracks orders, leaves reviews |
| **Provider** | Manages gear inventory, views incoming orders, updates order status |
| **Admin** | Manages all users, gear, orders, and categories |

Users choose `CUSTOMER` or `PROVIDER` at registration (`POST /api/auth/register`). Admin accounts are not self-registrable — create one via the seed script or directly in the database.

---

## API Overview

All responses use a consistent envelope:

```json
{ "success": true, "message": "...", "data": {}, "meta": {} }
```

Errors:

```json
{ "success": false, "message": "...", "errorDetails": {} }
```

### Auth
| Method | Endpoint | Access |
|---|---|---|
| POST | `/api/auth/register` | Public |
| POST | `/api/auth/login` | Public |
| GET | `/api/auth/me` | Authenticated |

### Categories & Gear (Public)
| Method | Endpoint | Access |
|---|---|---|
| GET | `/api/categories` | Public |
| GET | `/api/gear?category=&brand=&minPrice=&maxPrice=&search=&page=&limit=` | Public |
| GET | `/api/gear/:id` | Public |

### Rental Orders
| Method | Endpoint | Access |
|---|---|---|
| POST | `/api/rentals` | Customer |
| GET | `/api/rentals` | Authenticated (own orders; admin sees all) |
| GET | `/api/rentals/:id` | Owner / involved provider / admin |
| PATCH | `/api/rentals/:id/cancel` | Customer (owner) |

### Payments (Stripe)
| Method | Endpoint | Access |
|---|---|---|
| POST | `/api/payments/create` | Customer — creates a Checkout Session for a CONFIRMED order |
| POST | `/api/payments/confirm` | Customer — verifies a session directly (no webhook needed) |
| POST | `/api/payments/webhook` | Stripe only (signature-verified) |
| GET | `/api/payments` | Authenticated (own history; provider sees related; admin sees all) |
| GET | `/api/payments/:id` | Owner / involved provider / admin |

### Provider
| Method | Endpoint | Access |
|---|---|---|
| POST | `/api/provider/gear` | Provider |
| GET | `/api/provider/gear` | Provider |
| PUT | `/api/provider/gear/:id` | Provider (owner) |
| DELETE | `/api/provider/gear/:id` | Provider (owner) |
| GET | `/api/provider/orders` | Provider |
| PATCH | `/api/provider/orders/:id` | Provider — `{ status }` |

### Reviews
| Method | Endpoint | Access |
|---|---|---|
| POST | `/api/reviews` | Customer — only after order status is `RETURNED` |

### Admin
| Method | Endpoint | Access |
|---|---|---|
| GET | `/api/admin/users` | Admin |
| PATCH | `/api/admin/users/:id` | Admin — `{ status: "ACTIVE" \| "SUSPENDED" }` |
| GET | `/api/admin/gear` | Admin |
| GET | `/api/admin/rentals` | Admin |
| POST | `/api/admin/categories` | Admin |
| PUT | `/api/admin/categories/:id` | Admin |
| DELETE | `/api/admin/categories/:id` | Admin |

Full request/response examples: `docs/GearUp.postman_collection.json` (import into Postman).

---

## Order & Payment Lifecycle

```
PLACED --(provider confirms)--> CONFIRMED --(Stripe payment succeeds)--> PAID
   |                                |
   +--(provider/customer cancels)--+--> CANCELLED

PAID --(provider marks picked up)--> PICKED_UP --(provider marks returned)--> RETURNED
```

- Payment can only be created once an order is `CONFIRMED`.
- On successful Stripe payment (webhook or `/confirm`), the order automatically moves to `PAID`.
- Cancelling an order restocks the reserved gear quantity.
- Reviews can only be submitted once an order reaches `RETURNED`.

---

## Error Handling & Validation

- All input is validated with **Zod** at the route boundary; validation failures return `400` with an `errorDetails` array of `{ path, message }`.
- Domain errors (not found, forbidden, conflict, etc.) are raised via the `ApiError` class and shaped by a single global error handler into the standard error envelope.
- Prisma errors (unique constraint violations, missing records, invalid foreign keys) are translated into friendly messages automatically.
- Unmatched routes return a structured `404`.

---

## Project Structure

```
src/
  app.ts                  # Express app: middleware, routes, error handling
  server.ts               # Entrypoint, graceful shutdown
  config/                 # env, prisma client, stripe client
  middlewares/            # auth, validate, errorHandler, notFound
  utils/                  # ApiError, catchAsync, sendResponse, jwt
  modules/
    auth/
    category/
    gear/
    rental/
    payment/
    provider/
    review/
    admin/
  routes/index.ts         # mounts all module routers under /api
prisma/
  schema.prisma
  seed.ts
docs/
  GearUp.postman_collection.json
```

---

## Notes for Grading / Submission

- Fill in `Live API`, `Backend Repo`, `API Docs`, `Demo Video`, and `Admin Credentials` per the assignment README once deployed.
- Remember: **20 meaningful commits** — commit as you build (auth → gear → rentals → payments → provider → admin → reviews → docs), not all at once.
- Deploy to Vercel/Render and point `DATABASE_URL` at a hosted Postgres instance (e.g. Neon, Supabase, Railway).
- Set the real Stripe webhook endpoint URL (`https://your-domain/api/payments/webhook`) in the Stripe dashboard once deployed, and update `STRIPE_WEBHOOK_SECRET` accordingly.
