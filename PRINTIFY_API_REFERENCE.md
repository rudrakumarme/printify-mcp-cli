# Printify API v2 Reference

Technical documentation for all 18 MCP tools and their underlying Printify API endpoints.

---

## Authentication

All requests require a Bearer token in the `Authorization` header:

```
Authorization: Bearer YOUR_API_TOKEN
```

**Getting a token:**
1. Printify Dashboard → Settings → API Tokens
2. Click "Create Token"
3. Copy the token value
4. Set in `.env`: `PRINTIFY_API_TOKEN=<token>`

---

## Base URL

```
https://api.printify.com/v2/
```

All endpoints are relative to this base.

---

## Response Format

All responses follow JSON:API specification with a `data` envelope. The MCP server automatically unwraps this for convenience.

**Raw API response:**
```json
{
  "data": {
    "id": "123",
    "type": "product",
    "attributes": {
      "title": "My Mug",
      "description": "..."
    }
  }
}
```

**What you get in Claude:**
```json
{
  "id": "123",
  "title": "My Mug",
  "description": "..."
}
```

---

## HTTP Status Codes

| Code | Meaning | What to do |
|------|---------|-----------|
| 200 | OK | Request succeeded |
| 201 | Created | New resource created (POST) |
| 204 | No Content | Deletion succeeded |
| 400 | Bad Request | Check request format |
| 401 | Unauthorized | Check PRINTIFY_API_TOKEN |
| 404 | Not Found | Resource doesn't exist |
| 422 | Unprocessable Entity | Validation error (invalid data) |
| 429 | Too Many Requests | Rate limited; wait and retry |
| 500+ | Server Error | Printify API is down; retry later |

---

## GROUP 1: PRODUCT MANAGEMENT

### list_products(shop_id, page=1, limit=50)

**MCP Tool:**
```
list_products(shop_id='YOUR_SHOP_ID', page=1, limit=50)
```

**Underlying Endpoint:**
```
GET /shops/{shop_id}/products.json?page=1&limit=50
```

**Response Fields:**
- `id` (int) — Product ID
- `title` (string) — Product name
- `description` (string) — Product description
- `status` (enum) — 'draft' | 'active'
- `variants` (array) — Product variants
  - `id` (string) — Variant identifier
  - `title` (string) — Variant title
  - `sku` (string) — Stock keeping unit
  - `options` (array) — [{ name, values }]
- `images` (array) — Product images [{ src }]

**Example Request:**
```python
list_products(shop_id='12345', page=1, limit=50)
```

**Example Response:**
```json
{
  "products": [
    {
      "id": 67890,
      "title": "Custom Photo Mug",
      "description": "High-quality ceramic",
      "status": "active",
      "variants": [
        {
          "id": "variant-1",
          "title": "White 11oz",
          "options": [
            {"name": "Color", "values": ["White"]},
            {"name": "Size", "values": ["11oz"]}
          ]
        }
      ],
      "images": [
        {"src": "https://cdn.printify.com/..."}
      ]
    }
  ],
  "page": 1,
  "note": "limit capped at 50 (Printify API max)"
}
```

---

### get_product(shop_id, product_id)

**MCP Tool:**
```
get_product(shop_id='YOUR_SHOP_ID', product_id=67890)
```

**Underlying Endpoint:**
```
GET /shops/{shop_id}/products/{product_id}.json
```

**Response Fields:**
Same as list_products (single product).

---

### create_product(shop_id, blueprint_id, title, description)

**MCP Tool:**
```
create_product(
  shop_id='YOUR_SHOP_ID',
  blueprint_id=12345,
  title='Custom Mug',
  description='High-quality ceramic'
)
```

**Underlying Endpoint:**
```
POST /shops/{shop_id}/products.json
```

**Request Body:**
```json
{
  "title": "Custom Mug",
  "description": "High-quality ceramic",
  "blueprint_id": 12345
}
```

**Response:** Created product object (same as get_product).

**Notes:**
- `blueprint_id` determines which Printify template to use
- Get IDs from `list_blueprints()`
- Product starts in 'draft' status

---

### update_product(shop_id, product_id, title, description, tags)

**MCP Tool:**
```
update_product(
  shop_id='YOUR_SHOP_ID',
  product_id=67890,
  title='Updated Mug Title',
  description='New description',
  tags=['mug', 'custom']
)
```

**Underlying Endpoint:**
```
PUT /shops/{shop_id}/products/{product_id}.json
```

**Request Body:**
```json
{
  "title": "Updated Mug Title",
  "description": "New description",
  "tags": ["mug", "custom"]
}
```

**Notes:**
- All fields are optional; send only what you're changing
- Changes take effect immediately

---

### delete_product(shop_id, product_id)

**MCP Tool:**
```
delete_product(shop_id='YOUR_SHOP_ID', product_id=67890)
```

**Underlying Endpoint:**
```
DELETE /shops/{shop_id}/products/{product_id}.json
```

**Response:**
```json
{
  "status": "deleted",
  "path": "/shops/12345/products/67890.json"
}
```

**Notes:**
- Deletion is permanent
- If product is published, it's automatically unpublished first

---

## GROUP 2: PUBLISHING

### publish_to_channels(shop_id, product_id, channels)

**MCP Tool:**
```
publish_to_channels(
  shop_id='YOUR_SHOP_ID',
  product_id=67890,
  channels=['shopify', 'etsy']
)
```

**Underlying Endpoint:**
```
POST /shops/{shop_id}/products/{product_id}/publish.json
```

**Request Body:**
```json
{
  "channels": ["shopify", "etsy"]
}
```

**Valid Channels:**
- `shopify` — Shopify sales channel
- `etsy` — Etsy marketplace
- `woocommerce` — WooCommerce store
- `tiktok_shop` — TikTok Shop
- `pinterest` — Pinterest Catalog
- `facebook` — Facebook/Instagram Catalog
- `amazon` — Amazon (region-dependent)

**Response:**
```json
{
  "channels": [
    {
      "id": "shopify",
      "status": "published",
      "handle": "custom-photo-mug"
    }
  ]
}
```

**Errors:**
- **422**: Product incomplete (missing design, images, variants)
  - Solution: Add design via Printify dashboard first
- **404**: Product not found
- **429**: Rate limited (max 200/30min)

---

### unpublish_product(shop_id, product_id, channels)

**MCP Tool:**
```
unpublish_product(
  shop_id='YOUR_SHOP_ID',
  product_id=67890,
  channels=['etsy']
)
```

**Underlying Endpoint:**
```
POST /shops/{shop_id}/products/{product_id}/unpublish.json
```

**Request Body:**
```json
{
  "channels": ["etsy"]
}
```

**Response:** Same as publish_to_channels.

---

### get_publication_status(shop_id, product_id)

**MCP Tool:**
```
get_publication_status(shop_id='YOUR_SHOP_ID', product_id=67890)
```

**Underlying Endpoint:**
```
GET /shops/{shop_id}/products/{product_id}/publishing_data.json
```

**Response:**
```json
{
  "channels": [
    {
      "id": "shopify",
      "status": "published",
      "created_at": "2025-01-15T10:30:00Z",
      "handle": "custom-photo-mug"
    },
    {
      "id": "etsy",
      "status": "published",
      "listing_id": "123456789"
    }
  ]
}
```

---

## GROUP 3: MOCKUPS

### generate_mockup(shop_id, product_id, variant_id, options)

**MCP Tool:**
```
generate_mockup(
  shop_id='YOUR_SHOP_ID',
  product_id=67890,
  variant_id='color-white',
  options={}
)
```

**Underlying Endpoint:**
```
POST /shops/{shop_id}/products/{product_id}/mockup-tasks.json
```

**Request Body:**
```json
{
  "variant_ids": ["color-white"]
}
```

**Response:**
```json
{
  "task_id": "abc123def456",
  "status": "pending",
  "message": "Mockup generation started. Poll with get_mockup_status() in 5-30s",
  "poll_interval": "5-10 seconds recommended"
}
```

**Notes:**
- Generation is **asynchronous** (takes 5-30 seconds typically)
- Use `get_mockup_status()` to poll for completion
- Printify will emit `mockup_task_finished` webhook when ready
- `variant_id` examples: 'color-white', 'size-large', 'color-blue-size-xl'

---

### get_mockup_status(shop_id, task_id)

**MCP Tool:**
```
get_mockup_status(shop_id='YOUR_SHOP_ID', task_id='abc123def456')
```

**Underlying Endpoint:**
```
GET /shops/{shop_id}/mockup-tasks/{task_id}.json
```

**Response (Pending):**
```json
{
  "id": "abc123def456",
  "status": "pending",
  "request_at": "2025-01-15T10:30:00Z"
}
```

**Response (Completed):**
```json
{
  "id": "abc123def456",
  "status": "completed",
  "mockups": [
    {
      "id": "mockup-1",
      "url": "https://cdn.printify.com/mockups/...",
      "variant_ids": ["color-white"],
      "print_area": "front"
    }
  ],
  "completed_at": "2025-01-15T10:32:00Z"
}
```

**Response (Failed):**
```json
{
  "id": "abc123def456",
  "status": "failed",
  "error": "Could not generate mockup for this variant"
}
```

---

## GROUP 4: WEBHOOKS

### list_webhooks()

**MCP Tool:**
```
list_webhooks()
```

**Underlying Endpoint:**
```
GET /webhook-subscriptions.json
```

**Response:**
```json
{
  "webhooks": [
    {
      "id": "webhook-1",
      "url": "https://yourserver.com/printify",
      "events": ["mockup_task_finished", "product_published"],
      "retry_policy": "exponential",
      "created_at": "2025-01-15T10:00:00Z"
    }
  ]
}
```

---

### create_webhook(events, url, retry_policy)

**MCP Tool:**
```
create_webhook(
  events=['mockup_task_finished', 'product_published'],
  url='https://yourserver.com/printify',
  retry_policy='exponential'
)
```

**Underlying Endpoint:**
```
POST /webhook-subscriptions.json
```

**Request Body:**
```json
{
  "url": "https://yourserver.com/printify",
  "events": ["mockup_task_finished", "product_published"],
  "retry_policy": "exponential"
}
```

**Valid Events:**
- `mockup_task_finished` — Mockup generation completed
- `product_published` — Product published to a channel
- `product_updated` — Product metadata changed
- `product_deleted` — Product deleted
- `order_fulfillment_requested` — Order placed by customer

**Retry Policies:**
- `exponential` — Retry with increasing delays (1s, 2s, 4s, 8s, ...)
- `linear` — Retry with fixed delays

**Response:**
```json
{
  "id": "webhook-1",
  "url": "https://yourserver.com/printify",
  "events": ["mockup_task_finished"],
  "retry_policy": "exponential"
}
```

**Requirements:**
- URL must use **HTTPS**
- Your endpoint must respond with **200 OK** to webhook POSTs
- Body is JSON with event data

**Example webhook POST:**
```json
{
  "event": "mockup_task_finished",
  "data": {
    "task_id": "abc123",
    "product_id": 67890,
    "mockups": [...]
  }
}
```

---

### delete_webhook(webhook_id)

**MCP Tool:**
```
delete_webhook(webhook_id='webhook-1')
```

**Underlying Endpoint:**
```
DELETE /webhook-subscriptions/{webhook_id}.json
```

**Response:**
```json
{
  "status": "deleted",
  "path": "/webhook-subscriptions/webhook-1.json"
}
```

---

## GROUP 5: CATALOG DISCOVERY

### list_blueprints(category, page, limit)

**MCP Tool:**
```
list_blueprints(category='mugs', page=1, limit=50)
```

**Underlying Endpoint:**
```
GET /catalog/blueprints.json?category=mugs&page=1&limit=50
```

**Response:**
```json
{
  "blueprints": [
    {
      "id": 12345,
      "title": "Ceramic Mug 11oz",
      "description": "High-quality ceramic",
      "brand": "PrintifyBrand",
      "variants_count": 5,
      "print_areas": ["front", "handle"],
      "images": [
        {"src": "https://cdn.printify.com/..."}
      ]
    }
  ],
  "page": 1,
  "note": "Printify has 1000+ blueprints across apparel, home, accessories, etc."
}
```

**Valid Categories:**
- `mugs` — Drinkware
- `t-shirts` — Apparel
- `hats` — Headwear
- `phone-cases` — Tech accessories
- `tote-bags` — Bags
- `posters` — Wall art
- `pillows` — Home decor
- [See Printify docs for full list]

---

### get_blueprint_details(blueprint_id)

**MCP Tool:**
```
get_blueprint_details(blueprint_id=12345)
```

**Underlying Endpoint:**
```
GET /catalog/blueprints/{blueprint_id}.json
```

**Response:**
```json
{
  "id": 12345,
  "title": "Ceramic Mug 11oz",
  "description": "...",
  "variants": [
    {
      "id": "color-white",
      "title": "White",
      "options": [
        {"name": "Color", "values": ["White"]}
      ],
      "cost": 8.50,
      "retail_price": 14.99
    },
    {
      "id": "color-black",
      "title": "Black",
      "cost": 8.50,
      "retail_price": 14.99
    }
  ],
  "print_areas": [
    {
      "name": "front",
      "title": "Front Print Area",
      "description": "Main area for design",
      "position": { "x": 0, "y": 0 },
      "dimensions": { "width": 4, "height": 4 }
    }
  ]
}
```

---

### list_print_providers()

**MCP Tool:**
```
list_print_providers()
```

**Underlying Endpoint:**
```
GET /catalog/print_providers.json
```

**Response:**
```json
{
  "providers": [
    {
      "id": 1,
      "name": "PrintifyUS",
      "location": "USA",
      "capabilities": ["mugs", "t-shirts", "hats"],
      "production_time_days": 1,
      "regions": ["US", "EU", "AU"]
    }
  ]
}
```

---

## GROUP 6: SHIPPING & LOCATION

### list_supported_countries()

**MCP Tool:**
```
list_supported_countries()
```

**Underlying Endpoint:**
```
GET /shipping/countries.json
```

**Response:**
```json
{
  "countries": [
    {
      "name": "United States",
      "code": "US"
    },
    {
      "name": "Canada",
      "code": "CA"
    },
    {
      "name": "United Kingdom",
      "code": "GB"
    }
  ]
}
```

---

### get_shipping_rates(product_id, country)

**MCP Tool:**
```
get_shipping_rates(product_id=67890, country='US')
```

**Underlying Endpoint:**
```
GET /products/{product_id}/shipping.json?country=US
```

**Response:**
```json
{
  "rates": [
    {
      "method": "Standard",
      "cost": 5.99,
      "currency": "USD",
      "delivery_time": "7-14 business days"
    },
    {
      "method": "Express",
      "cost": 12.99,
      "currency": "USD",
      "delivery_time": "3-5 business days"
    }
  ]
}
```

---

## Error Handling

**Common Errors:**

| Error | Cause | Fix |
|-------|-------|-----|
| 401 Unauthorized | Invalid/missing token | Check PRINTIFY_API_TOKEN in .env |
| 404 Not Found | Wrong shop_id or product_id | Verify IDs match (use list_products) |
| 422 Unprocessable | Invalid request data | Check field formats (e.g., channels array) |
| 429 Too Many Requests | Rate limited | Wait 30s and retry |
| 500 Internal Server Error | Printify API issue | Check status.printify.com and retry |

**Retry Strategy:**

For 429 (rate limit):
1. Read `Retry-After` header (seconds to wait)
2. Wait that many seconds
3. Retry the same request

```python
# Retry after 30 seconds if rate limited
import time
try:
    result = get_product(...)
except HTTPStatusError as e:
    if e.status_code == 429:
        retry_after = int(e.response.headers.get('Retry-After', 30))
        time.sleep(retry_after)
        result = get_product(...)  # Retry
```

---

## Rate Limits

| Endpoint Type | Limit |
|---------------|-------|
| Global | 600 requests/minute |
| Catalog (blueprints, providers) | 100 requests/minute |
| Publishing | 200 requests/30 minutes |

**Compliance:** MCP server doesn't enforce these, but Printify API will return 429 if exceeded.

---

## Data Types

| Type | Format | Example |
|------|--------|---------|
| shop_id | Integer | `12345` |
| product_id | Integer | `67890` |
| blueprint_id | Integer | `12345` |
| variant_id | String | `'color-white'` or `'color-white-size-xl'` |
| task_id | String (UUID) | `'abc123def456ghi789'` |
| webhook_id | String (UUID) | `'webhook-1'` |
| timestamp | ISO 8601 | `'2025-01-15T10:30:00Z'` |

---

## Links

- **Printify Docs**: https://developers.printify.com/
- **API Status**: https://status.printify.com/
- **Help Center**: https://help.printify.com/
- **Dashboard**: https://printify.com/app
