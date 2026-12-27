# India Orders API — Frontend Integration Guide

## Endpoint

- **Create Order:** `POST /api/india-orders/`
- **List Orders:** `GET /api/india-orders/`
- **Order Detail / Update / Delete:** `GET | PUT | PATCH | DELETE /api/india-orders/<id>/`

No authentication is required (`AllowAny`).

---

## Request Payload (`POST /api/india-orders/`)

Send `Content-Type: application/json`.

| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| `full_name` | `string` | Yes | Max 100 chars |
| `mobile_number` | `string` | Yes | Max 100 chars |
| `email` | `string \| null` | No | Valid email or `null` |
| `pin_code` | `string` | Yes | Max 100 chars |
| `address` | `string` | Yes | Max 100 chars |
| `landmark` | `string` | Yes | Max 100 chars |
| `city` | `string` | Yes | Max 100 chars |
| `state` | `string` | Yes | Max 100 chars |
| `payment_type` | `"UPI" \| "COD"` | No | Defaults to `"COD"` |
| `total_amount` | `number` | Yes | Must be `>= 0` |
| `order_item` | `string \| null` | No | **JSON-stringified array of items** (see below) |

---

## `order_item` Format (Important)

`order_item` is stored as a `TextField` on the backend. To make parsing and rendering easy in both the frontend and admin/reports, **always serialize the cart items as a JSON string** using `JSON.stringify(...)` with at least `product_name` and `price` (and optionally `quantity`):

```json
[
  {
    "product_name": "Yachu Hair Oil 100ml",
    "price": 499,
    "quantity": 2
  },
  {
    "product_name": "Yachu Shampoo 200ml",
    "price": 350,
    "quantity": 1
  }
]
```

When sending the request, `order_item` must be a **string** (result of `JSON.stringify(items)`), not a raw JSON array:

```json
{
  "full_name": "Rahul Sharma",
  "mobile_number": "9876543210",
  "email": "rahul@example.com",
  "pin_code": "110001",
  "address": "12 MG Road",
  "landmark": "Near Metro Station",
  "city": "New Delhi",
  "state": "Delhi",
  "payment_type": "COD",
  "total_amount": 1348,
  "order_item": "[{\"product_name\":\"Yachu Hair Oil 100ml\",\"price\":499,\"quantity\":2},{\"product_name\":\"Yachu Shampoo 200ml\",\"price\":350,\"quantity\":1}]"
}
```

When reading an order back from the API, parse `order_item` safely with `JSON.parse(order.order_item)` (with a `try/catch` fallback in case of legacy plain-text entries).

---

## Frontend TypeScript Example

```ts
export interface IndiaOrderItem {
  product_name: string;
  price: number;
  quantity?: number;
}

export interface CreateIndiaOrderPayload {
  full_name: string;
  mobile_number: string;
  email?: string | null;
  pin_code: string;
  address: string;
  landmark: string;
  city: string;
  state: string;
  payment_type: "UPI" | "COD";
  total_amount: number;
  items: IndiaOrderItem[];
}

export async function createIndiaOrder(
  apiBase: string,
  payload: CreateIndiaOrderPayload
) {
  const { items, ...rest } = payload;

  const res = await fetch(`${apiBase}/india-orders/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      ...rest,
      order_item: JSON.stringify(
        items.map((item) => ({
          product_name: item.product_name,
          price: item.price,
          quantity: item.quantity ?? 1,
        }))
      ),
    }),
  });

  if (!res.ok) {
    const error = await res.json().catch(() => ({}));
    throw new Error(JSON.stringify(error));
  }

  return res.json();
}
```

---

## Success Response (`201 Created`)

```json
{
  "id": 1,
  "full_name": "Rahul Sharma",
  "mobile_number": "9876543210",
  "email": "rahul@example.com",
  "pin_code": "110001",
  "address": "12 MG Road",
  "landmark": "Near Metro Station",
  "city": "New Delhi",
  "state": "Delhi",
  "payment_type": "COD",
  "total_amount": 1348.0,
  "order_item": "[{\"product_name\":\"Yachu Hair Oil 100ml\",\"price\":499,\"quantity\":2},{\"product_name\":\"Yachu Shampoo 200ml\",\"price\":350,\"quantity\":1}]",
  "created_at": "2026-12-27T06:00:00Z",
  "updated_at": "2026-12-27T06:00:00Z"
}
```
