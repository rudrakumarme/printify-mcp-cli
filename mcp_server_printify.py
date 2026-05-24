#!/usr/bin/env python3
"""
Printify REST API v1 MCP Server
Full print-on-demand product management: create products, publish to channels,
generate mockups, manage webhooks, explore catalog
"""

import os
import json
from typing import Optional, List, Dict, Any
import httpx
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.server import TransportSecuritySettings
from dotenv import load_dotenv

load_dotenv()

mcp = FastMCP(
    "Printify API v1",
    transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False),
    instructions=(
        "You have access to Printify's print-on-demand API for managing products and orders.\n\n"

        "QUICK START:\n"
        "1. list_print_providers() - See all available print partners (no auth needed)\n"
        "2. list_blueprints(category='mugs') - Browse product templates\n"
        "3. get_blueprint_details(blueprint_id) - See variants and pricing\n"
        "4. create_product(shop_id, blueprint_id, title) - Create product\n"
        "5. publish_to_channels(shop_id, product_id, ['shopify']) - Go live\n"
        "6. generate_mockup(shop_id, product_id, variant_id) - Preview design\n\n"

        "AUTHENTICATION:\n"
        "- Requires PRINTIFY_API_TOKEN from Printify dashboard\n"
        "- Requires PRINTIFY_SHOP_ID (can be passed per tool call)\n"
        "- Some endpoints work without shop_id (blueprints, providers)\n\n"

        "DISCOVERY (No shop_id needed):\n"
        "- list_blueprints(category) - All available products\n"
        "- get_blueprint_details(blueprint_id) - Variants, print areas\n"
        "- list_print_providers() - Print partner info\n\n"

        "PRODUCTS (Requires shop_id):\n"
        "- list_products(shop_id) - Your products\n"
        "- get_product(shop_id, product_id) - Full details\n"
        "- create_product(shop_id, blueprint_id, title, description)\n"
        "- update_product(shop_id, product_id, title, description, tags)\n"
        "- delete_product(shop_id, product_id)\n\n"

        "PUBLISHING:\n"
        "- publish_to_channels(shop_id, product_id, channels=['shopify', 'etsy'])\n"
        "- get_publication_status(shop_id, product_id)\n"
        "- unpublish_product(shop_id, product_id, channels)\n\n"

        "MOCKUPS (Async, returns task_id):\n"
        "- generate_mockup(shop_id, product_id, variant_id)\n"
        "- get_mockup_status(shop_id, task_id) - Poll for completion\n\n"

        "WEBHOOKS:\n"
        "- list_webhooks() - All subscriptions\n"
        "- create_webhook(events, url, retry_policy)\n"
        "- delete_webhook(webhook_id)\n\n"

        "SHIPPING:\n"
        "- get_shipping_rates(product_id, country)\n"
    ),
)

BASE_URL = "https://api.printify.com/v1"
SHOP_ID = os.environ.get("PRINTIFY_SHOP_ID", "").strip()


def _get_token() -> str:
    token = os.environ.get("PRINTIFY_API_TOKEN", "").strip()
    if not token:
        raise RuntimeError(
            "PRINTIFY_API_TOKEN not set. Get from Printify dashboard: "
            "Connections → API tokens → Copy 'claude' token. Add to .env"
        )
    return token


def _headers() -> dict[str, str]:
    """Printify API requires User-Agent header"""
    return {
        "Authorization": f"Bearer {_get_token()}",
        "User-Agent": "Printify-MCP/1.0",
        "Content-Type": "application/json;charset=utf-8",
    }


def _clean_params(params: dict) -> dict:
    """Remove None values from query params"""
    return {k: v for k, v in params.items() if v is not None}


async def _get(path: str, params: dict = None) -> Any:
    """GET request to Printify API (auto-adds .json suffix)"""
    async with httpx.AsyncClient(timeout=30) as client:
        url = f"{BASE_URL}{path}.json" if not path.endswith(".json") else f"{BASE_URL}{path}"
        response = await client.get(
            url,
            headers=_headers(),
            params=_clean_params(params) if params else {},
        )
        response.raise_for_status()
        return response.json()


async def _get_public(path: str, params: dict = None) -> Any:
    """GET request without authentication (for public catalog endpoints)"""
    async with httpx.AsyncClient(timeout=30) as client:
        url = f"{BASE_URL}{path}.json" if not path.endswith(".json") else f"{BASE_URL}{path}"
        response = await client.get(
            url,
            headers={
                "User-Agent": "Printify-MCP/1.0",
                "Content-Type": "application/json;charset=utf-8",
            },
            params=_clean_params(params) if params else {},
        )
        response.raise_for_status()
        return response.json()


async def _post(path: str, data: dict = None) -> Any:
    """POST request to Printify API"""
    async with httpx.AsyncClient(timeout=30) as client:
        url = f"{BASE_URL}{path}.json" if not path.endswith(".json") else f"{BASE_URL}{path}"
        response = await client.post(
            url,
            headers=_headers(),
            json=data or {},
        )
        response.raise_for_status()
        return response.json()


async def _put(path: str, data: dict = None) -> Any:
    """PUT request to Printify API"""
    async with httpx.AsyncClient(timeout=30) as client:
        url = f"{BASE_URL}{path}.json" if not path.endswith(".json") else f"{BASE_URL}{path}"
        response = await client.put(
            url,
            headers=_headers(),
            json=data or {},
        )
        response.raise_for_status()
        return response.json()


async def _delete(path: str) -> dict:
    """DELETE request to Printify API"""
    async with httpx.AsyncClient(timeout=30) as client:
        url = f"{BASE_URL}{path}.json" if not path.endswith(".json") else f"{BASE_URL}{path}"
        response = await client.delete(
            url,
            headers=_headers(),
        )
        response.raise_for_status()
        return {"status": "deleted"}


def _require_shop_id(shop_id: Optional[str]) -> str:
    """Validate shop_id, use PRINTIFY_SHOP_ID default if available"""
    if not shop_id:
        shop_id = SHOP_ID
    if not shop_id:
        raise ValueError(
            "shop_id required. Pass it to the tool or set PRINTIFY_SHOP_ID in .env. "
            "Find at Printify dashboard → Account → Shops"
        )
    return shop_id


# ============================================================================
# GROUP 1: CATALOG DISCOVERY (No auth needed)
# ============================================================================

@mcp.tool()
async def list_blueprints(
    category: Optional[str] = None,
    page: int = 1,
    limit: int = 20,
) -> dict:
    """
    Browse available product blueprints (templates).

    Args:
        category: Filter by category (e.g., 'mugs', 't-shirts', 'hoodies')
        page: Page number (default: 1)
        limit: Results per page (default: 20, max: 100)

    Returns:
    - Array of blueprints with: id, title, description, brand, product_type
    """
    try:
        params = {"page": page, "limit": min(limit, 100)}
        if category:
            params["category"] = category
        return await _get_public("/catalog/blueprints", params)
    except Exception as e:
        raise ValueError(f"Failed to list blueprints: {str(e)}")


@mcp.tool()
async def get_blueprint_details(blueprint_id: int) -> dict:
    """
    Get full details for a blueprint including variants and pricing.

    Args:
        blueprint_id: Blueprint ID from list_blueprints()

    Returns:
    - Variants: id, title, sku, options, costs
    - Print areas: name, position, dimensions
    - Brand and description
    """
    try:
        return await _get_public(f"/catalog/blueprints/{blueprint_id}")
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            raise ValueError(f"Blueprint {blueprint_id} not found")
        raise


@mcp.tool()
async def list_print_providers() -> dict:
    """
    List all available print providers.

    Returns:
    - Array of providers: id, title, location, capabilities
    """
    try:
        return await _get_public("/catalog/print_providers")
    except Exception as e:
        raise ValueError(f"Failed to list providers: {str(e)}")


# ============================================================================
# GROUP 2: PRODUCTS
# ============================================================================

@mcp.tool()
async def list_products(
    shop_id: Optional[str] = None,
    page: int = 1,
    limit: int = 20,
) -> dict:
    """
    List all products for a shop.

    Args:
        shop_id: Shop ID (defaults to PRINTIFY_SHOP_ID from .env)
        page: Page number
        limit: Results per page (default: 20)

    Returns:
    - Array of products with: id, title, description, status, variants
    """
    shop_id = _require_shop_id(shop_id)
    try:
        return await _get(f"/shops/{shop_id}/products", {
            "page": page,
            "limit": limit,
        })
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            raise ValueError(f"Shop {shop_id} not found")
        raise


@mcp.tool()
async def get_product(
    shop_id: Optional[str] = None,
    product_id: int = None,
) -> dict:
    """
    Get full details for a product.

    Args:
        shop_id: Shop ID
        product_id: Product ID

    Returns:
    - Product: title, description, status, variants, images, tags
    """
    shop_id = _require_shop_id(shop_id)
    if not product_id:
        raise ValueError("product_id required")
    try:
        return await _get(f"/shops/{shop_id}/products/{product_id}")
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            raise ValueError(f"Product {product_id} not found in shop {shop_id}")
        raise


@mcp.tool()
async def create_product(
    shop_id: Optional[str] = None,
    blueprint_id: int = None,
    title: str = None,
    description: str = None,
) -> dict:
    """
    Create a new product from a blueprint.

    Args:
        shop_id: Shop ID
        blueprint_id: Blueprint ID (from list_blueprints)
        title: Product title (required)
        description: Product description

    Returns:
    - New product: id, title, status (draft)
    """
    shop_id = _require_shop_id(shop_id)
    if not blueprint_id or not title:
        raise ValueError("blueprint_id and title required")

    payload = {
        "title": title,
        "description": description or "",
        "blueprint_id": blueprint_id,
    }

    try:
        return await _post(f"/shops/{shop_id}/products", payload)
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 422:
            raise ValueError(f"Invalid product data: {e.response.text}")
        raise


@mcp.tool()
async def update_product(
    shop_id: Optional[str] = None,
    product_id: int = None,
    title: str = None,
    description: str = None,
    tags: Optional[List[str]] = None,
) -> dict:
    """
    Update product metadata.

    Args:
        shop_id: Shop ID
        product_id: Product ID
        title: New title
        description: New description
        tags: Product tags

    Returns:
    - Updated product details
    """
    shop_id = _require_shop_id(shop_id)
    if not product_id:
        raise ValueError("product_id required")

    payload = {}
    if title:
        payload["title"] = title
    if description is not None:
        payload["description"] = description
    if tags:
        payload["tags"] = tags

    try:
        return await _put(f"/shops/{shop_id}/products/{product_id}", payload)
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            raise ValueError(f"Product {product_id} not found")
        raise


@mcp.tool()
async def delete_product(
    shop_id: Optional[str] = None,
    product_id: int = None,
) -> dict:
    """
    Delete a product permanently.

    Args:
        shop_id: Shop ID
        product_id: Product ID

    Returns:
    - status: "deleted"
    """
    shop_id = _require_shop_id(shop_id)
    if not product_id:
        raise ValueError("product_id required")

    try:
        return await _delete(f"/shops/{shop_id}/products/{product_id}")
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            raise ValueError(f"Product {product_id} not found")
        raise


# ============================================================================
# GROUP 3: PUBLISHING
# ============================================================================

@mcp.tool()
async def publish_to_channels(
    shop_id: Optional[str] = None,
    product_id: int = None,
    channels: Optional[List[str]] = None,
) -> dict:
    """
    Publish product to sales channels.

    Args:
        shop_id: Shop ID
        product_id: Product ID
        channels: List of channels: ['shopify', 'etsy', 'woocommerce', 'tiktok_shop', 'facebook', 'pinterest']

    Returns:
    - Confirmation with published channels
    """
    shop_id = _require_shop_id(shop_id)
    if not product_id or not channels:
        raise ValueError("product_id and channels list required")

    payload = {"channels": channels}

    try:
        return await _post(f"/shops/{shop_id}/products/{product_id}/publish", payload)
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            raise ValueError(f"Product {product_id} not found")
        if e.response.status_code == 422:
            raise ValueError(f"Cannot publish: product may be incomplete (needs design/images)")
        raise


@mcp.tool()
async def unpublish_product(
    shop_id: Optional[str] = None,
    product_id: int = None,
    channels: Optional[List[str]] = None,
) -> dict:
    """
    Unpublish product from channels.

    Args:
        shop_id: Shop ID
        product_id: Product ID
        channels: Channels to remove from

    Returns:
    - Confirmation
    """
    shop_id = _require_shop_id(shop_id)
    if not product_id or not channels:
        raise ValueError("product_id and channels list required")

    payload = {"channels": channels}

    try:
        return await _post(f"/shops/{shop_id}/products/{product_id}/unpublish", payload)
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            raise ValueError(f"Product {product_id} not found")
        raise


@mcp.tool()
async def get_publication_status(
    shop_id: Optional[str] = None,
    product_id: int = None,
) -> dict:
    """
    Check which channels a product is published on.

    Args:
        shop_id: Shop ID
        product_id: Product ID

    Returns:
    - Array of channels with status and handles
    """
    shop_id = _require_shop_id(shop_id)
    if not product_id:
        raise ValueError("product_id required")

    try:
        return await _get(f"/shops/{shop_id}/products/{product_id}/publishing_data")
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            raise ValueError(f"Product {product_id} not found")
        raise


# ============================================================================
# GROUP 4: MOCKUPS
# ============================================================================

@mcp.tool()
async def generate_mockup(
    shop_id: Optional[str] = None,
    product_id: int = None,
    variant_id: str = None,
    options: Optional[Dict] = None,
) -> dict:
    """
    Generate mockup image for a variant (async operation).

    Args:
        shop_id: Shop ID
        product_id: Product ID
        variant_id: Variant ID (e.g., 'color-white')
        options: Additional options for mockup

    Returns:
    - task_id for polling status
    """
    shop_id = _require_shop_id(shop_id)
    if not product_id or not variant_id:
        raise ValueError("product_id and variant_id required")

    payload = {"variant_ids": [variant_id]}
    if options:
        payload.update(options)

    try:
        result = await _post(f"/shops/{shop_id}/products/{product_id}/mockup-tasks", payload)
        return {
            "task_id": result.get("id") if isinstance(result, dict) else result,
            "status": "pending",
            "message": "Mockup generation started. Poll get_mockup_status in 10-30s",
        }
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            raise ValueError(f"Product {product_id} or variant {variant_id} not found")
        if e.response.status_code == 422:
            raise ValueError(f"Cannot generate mockup for this variant")
        raise


@mcp.tool()
async def get_mockup_status(
    shop_id: Optional[str] = None,
    task_id: str = None,
) -> dict:
    """
    Poll mockup generation status.

    Args:
        shop_id: Shop ID
        task_id: Task ID from generate_mockup()

    Returns:
    - status: 'pending', 'completed', or 'failed'
    - If completed: mockups array with image URLs
    """
    shop_id = _require_shop_id(shop_id)
    if not task_id:
        raise ValueError("task_id required")

    try:
        return await _get(f"/shops/{shop_id}/mockup-tasks/{task_id}")
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            raise ValueError(f"Task {task_id} not found")
        raise


# ============================================================================
# GROUP 5: WEBHOOKS
# ============================================================================

@mcp.tool()
async def list_webhooks() -> dict:
    """
    List all webhook subscriptions.

    Returns:
    - Array of webhooks: id, url, events, retry_policy
    """
    try:
        return await _get("/webhook-subscriptions")
    except Exception as e:
        return {"webhooks": [], "error": str(e)}


@mcp.tool()
async def create_webhook(
    events: Optional[List[str]] = None,
    url: str = None,
    retry_policy: str = "exponential",
) -> dict:
    """
    Subscribe to webhook events.

    Args:
        events: Event types like ['mockup_task_finished', 'product_published', 'order_fulfillment_requested']
        url: HTTPS endpoint to receive webhooks
        retry_policy: 'exponential' or 'linear'

    Returns:
    - Created webhook: id, url, events
    """
    if not events or not url:
        raise ValueError("events list and url required")

    if not url.startswith("https://"):
        raise ValueError("Webhook URL must use HTTPS")

    payload = {
        "url": url,
        "events": events,
        "retry_policy": retry_policy,
    }

    try:
        return await _post("/webhook-subscriptions", payload)
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 422:
            raise ValueError(f"Invalid webhook config")
        raise


@mcp.tool()
async def delete_webhook(webhook_id: str = None) -> dict:
    """
    Delete a webhook subscription.

    Args:
        webhook_id: Webhook ID from list_webhooks()

    Returns:
    - status: "deleted"
    """
    if not webhook_id:
        raise ValueError("webhook_id required")

    try:
        return await _delete(f"/webhook-subscriptions/{webhook_id}")
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            raise ValueError(f"Webhook {webhook_id} not found")
        raise


# ============================================================================
# GROUP 6: SHIPPING
# ============================================================================

@mcp.tool()
async def get_shipping_rates(
    product_id: int = None,
    country: str = None,
) -> dict:
    """
    Get shipping rates for a product to a country.

    Args:
        product_id: Product ID
        country: Country code (e.g., 'US', 'GB', 'DE') or name

    Returns:
    - Array of shipping options: method, cost, delivery_time
    """
    if not product_id or not country:
        raise ValueError("product_id and country required")

    try:
        return await _get(f"/products/{product_id}/shipping", {"country": country})
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            raise ValueError(f"Product {product_id} not found or no shipping to {country}")
        raise
    except Exception as e:
        raise ValueError(f"Failed to get shipping rates: {str(e)}")


if __name__ == "__main__":
    import sys
    if "--http" in sys.argv:
        # Streamable-HTTP mode — works through tunnels, compatible with Claude.ai
        try:
            idx = sys.argv.index("--http")
            port = int(sys.argv[idx + 1])
        except (IndexError, ValueError):
            port = 8001
        mcp.port = port
        mcp.host = "0.0.0.0"
        print(f"Starting Printify MCP server on http://0.0.0.0:{port}/mcp", flush=True)
        mcp.run(transport="streamable-http")
    else:
        # Default stdio mode — for Claude Desktop and Claude Code
        mcp.run(debug=False)
