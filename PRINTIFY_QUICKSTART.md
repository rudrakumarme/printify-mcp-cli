# Printify MCP — Quick Start Guide

Connect Claude to Printify's print-on-demand API for managing products, publishing to sales channels, and generating mockups.

## Setup (5 minutes)

### 1. Get Your API Token

1. Go to [Printify Dashboard](https://printify.com/app)
2. Click **Settings** → **API Tokens**
3. Click **Create Token**
4. Copy the token value

### 2. Create `.env` File

Copy `.env.printify.example` to `.env`:

```bash
cp .env.printify.example .env
```

Then edit `.env` and paste your token:

```
PRINTIFY_API_TOKEN=<your_token_here>
PRINTIFY_SHOP_ID=<optional_shop_id>
```

### 3. Start the Server

```powershell
.\start_printify_mcp.ps1
```

You'll see:
```
Your Printify MCP URL:
   https://xxxx-xxxx.lhr.life/sse
```

Copy that URL.

### 4. Add to Claude.ai

1. Go to https://claude.ai
2. Profile icon (top right) → **Settings**
3. Left menu → **Integrations**
4. **Add custom integration**
5. Paste the URL → **Add**

You'll see **Printify API v2** appear with 18 tools.

---

## What Each Tool Does

| Tool | Purpose |
|------|---------|
| **DISCOVERY** | |
| `list_blueprints(category)` | Browse 1000+ product templates (mugs, shirts, hats, etc.) |
| `get_blueprint_details(id)` | See variants, print areas, and pricing for a blueprint |
| `list_print_providers()` | View available printing partners |
| **PRODUCTS** | |
| `list_products(shop_id)` | See all your products |
| `get_product(shop_id, id)` | Full details: variants, images, tags |
| `create_product(shop_id, blueprint_id, title, description)` | Create new product from blueprint |
| `update_product(shop_id, id, title, description)` | Edit title, description, tags |
| `delete_product(shop_id, id)` | Remove product |
| **PUBLISHING** | |
| `publish_to_channels(shop_id, id, channels)` | Go live on Shopify, Etsy, WooCommerce, TikTok Shop, etc. |
| `get_publication_status(shop_id, id)` | Check which channels are active |
| `unpublish_product(shop_id, id, channels)` | Remove from specific channels |
| **MOCKUPS** | |
| `generate_mockup(shop_id, id, variant_id)` | Start async image generation (returns task_id) |
| `get_mockup_status(shop_id, task_id)` | Poll for completion and get image URL |
| **WEBHOOKS** | |
| `list_webhooks()` | See all subscriptions |
| `create_webhook(events, url, retry_policy)` | Subscribe to async notifications |
| `delete_webhook(id)` | Unsubscribe |
| **SHIPPING** | |
| `list_supported_countries()` | Where you can ship |
| `get_shipping_rates(product_id, country)` | Shipping costs by region |

---

## Common Workflows

### Workflow 1: Discover & Create a Product

```
Claude: "Help me create a custom mug product."

1. list_blueprints(category='mugs')
   → Returns: Ceramic mug (500+ variations), metal mug, plastic mug, etc.

2. get_blueprint_details(blueprint_id=12345)
   → Returns: variants (color, size), print_areas, base_price=$8.50

3. create_product(
     shop_id='YOUR_SHOP_ID',
     blueprint_id=12345,
     title='Custom Photo Mug',
     description='High-quality ceramic mug with your custom design'
   )
   → Returns: product_id=67890, status='draft'
```

### Workflow 2: Publish to Multiple Channels

```
Claude: "Publish that mug to my Shopify store and Etsy."

1. publish_to_channels(
     shop_id='YOUR_SHOP_ID',
     product_id=67890,
     channels=['shopify', 'etsy']
   )
   → Returns: confirmation

2. get_publication_status(shop_id, product_id)
   → Returns: [
       { channel: 'shopify', status: 'published', handle: 'custom-photo-mug' },
       { channel: 'etsy', status: 'published', listing_id: '123456789' }
     ]
```

### Workflow 3: Generate a Mockup (Preview)

```
Claude: "Generate a mockup of the mug to show customers."

1. generate_mockup(
     shop_id='YOUR_SHOP_ID',
     product_id=67890,
     variant_id='color-white'  # or whatever variant you want
   )
   → Returns: task_id='abc123', status='pending'
   → Instructions: "Poll every 5-10 seconds"

2. (wait 10 seconds)

3. get_mockup_status(shop_id='YOUR_SHOP_ID', task_id='abc123')
   → Returns: status='completed', mockups=[{
       url: 'https://cdn.printify.com/mockups/...',
       variant_id: 'color-white'
     }]
```

### Workflow 4: Update Product & Republish

```
Claude: "The mug description needs updating."

1. update_product(
     shop_id='YOUR_SHOP_ID',
     product_id=67890,
     title='Custom Photo Mug - Premium Ceramic',
     description='High-quality ceramic mug, dishwasher safe, 11oz'
   )

2. get_publication_status(shop_id, product_id)
   → Verify it's still on your sales channels
```

---

## Finding Your Shop ID

If you didn't set `PRINTIFY_SHOP_ID` in `.env`:

1. Go to [Printify Dashboard](https://printify.com/app)
2. Click **Account** (top left)
3. Click **Shops**
4. Copy the number under your shop name

Then pass it to every tool:
```
list_products(shop_id='12345')
```

Or add it to `.env`:
```
PRINTIFY_SHOP_ID=12345
```

---

## Rate Limits

- **Global**: 600 requests/minute
- **Publishing**: 200 requests/30 minutes
- **Mockup generation**: Limits apply per day

If you hit a rate limit (429 error), wait the time shown in the response and retry.

---

## Supported Sales Channels

- **shopify** — Shopify stores
- **etsy** — Etsy shops
- **woocommerce** — WooCommerce stores
- **tiktok_shop** — TikTok Shop
- **pinterest** — Pinterest
- **facebook** — Facebook/Instagram
- **amazon** — Amazon (if available in your region)

---

## Product Statuses

- **draft** — Created but not publishable yet (need to add design/images)
- **active** — Ready to publish
- **unpublished** — Published before but now offline

---

## Webhook Events

You can subscribe to these events via `create_webhook()`:

- `mockup_task_finished` — Mockup generation completed
- `product_published` — Product went live on a channel
- `product_updated` — Product metadata changed
- `product_deleted` — Product was removed
- `order_fulfillment_requested` — Customer order placed

Example:
```
create_webhook(
  events=['mockup_task_finished', 'product_published'],
  url='https://yourserver.com/printify-webhook'
)
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "PRINTIFY_API_TOKEN not set" | Add token to `.env` |
| "Shop not found" | Check your PRINTIFY_SHOP_ID is correct |
| "429 Too Many Requests" | Wait 30+ seconds before retrying |
| "Mockup stuck on pending" | Try a different variant or check Printify status page |
| "Can't publish to channel" | Product needs design/images. Check Printify dashboard. |

---

## Next Steps

- **Explore blueprints**: `list_blueprints()` → scroll through categories
- **Create your first product**: Pick a blueprint → create_product()
- **Check Printify dashboard**: https://printify.com/app to verify changes
- **Set up webhooks**: `create_webhook()` for real-time notifications
- **Generate mockups**: `generate_mockup()` → `get_mockup_status()`

---

## Docs

- **Full API Reference**: See PRINTIFY_API_REFERENCE.md
- **Printify Official Docs**: https://developers.printify.com/
- **Help**: https://help.printify.com/
