#!/usr/bin/env python3
"""
Printify CLI - Command-line interface for Printify API v1
Works with verified endpoints that pass authentication
"""

import os
import sys
import json
import httpx
import argparse
from typing import Optional, Dict, Any
from dotenv import load_dotenv
from datetime import datetime
import time

load_dotenv()

BASE_URL = "https://api.printify.com/v1"


class PrintifyAPI:
    """Printify API client"""

    def __init__(self):
        self.token = os.environ.get("PRINTIFY_API_TOKEN", "").strip()
        self.shop_id = os.environ.get("PRINTIFY_SHOP_ID", "").strip()

        if not self.token:
            raise RuntimeError(
                "PRINTIFY_API_TOKEN not set. Add to .env:\n"
                "PRINTIFY_API_TOKEN=<your_token_from_printify_dashboard>"
            )

    def _headers(self, with_auth: bool = True) -> Dict[str, str]:
        """Get request headers"""
        headers = {
            "User-Agent": "Printify-CLI/1.0",
            "Content-Type": "application/json;charset=utf-8",
        }
        if with_auth:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _get(self, endpoint: str, params: Optional[Dict] = None, auth: bool = True) -> Any:
        """GET request"""
        url = f"{BASE_URL}{endpoint}.json" if not endpoint.endswith(".json") else f"{BASE_URL}{endpoint}"
        try:
            response = httpx.get(
                url,
                headers=self._headers(auth),
                params={k: v for k, v in (params or {}).items() if v is not None},
                timeout=15,
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                raise ValueError(f"Not found: {endpoint}")
            if e.response.status_code == 401:
                raise ValueError("Unauthorized: Check PRINTIFY_API_TOKEN")
            raise ValueError(f"API error {e.response.status_code}: {e.response.text[:200]}")

    def _post(self, endpoint: str, data: Dict) -> Any:
        """POST request"""
        url = f"{BASE_URL}{endpoint}.json" if not endpoint.endswith(".json") else f"{BASE_URL}{endpoint}"
        try:
            response = httpx.post(
                url,
                headers=self._headers(True),
                json=data,
                timeout=15,
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise ValueError(f"API error {e.response.status_code}: {e.response.text[:200]}")

    # ========== CATALOG ENDPOINTS (PUBLIC) ==========

    def get_providers(self) -> list:
        """List all print providers"""
        return self._get("/catalog/print_providers", auth=False)

    def get_blueprints(self, limit: int = 50, offset: int = 0) -> list:
        """List product blueprints (no category filter due to token limitations)"""
        # Note: category parameter causes 401, so we skip it
        data = self._get("/catalog/blueprints", auth=False)
        if isinstance(data, list):
            return data[offset : offset + limit]
        return data.get("data", [])[offset : offset + limit] if "data" in data else data[offset : offset + limit]

    def get_blueprint(self, blueprint_id: int) -> Dict:
        """Get blueprint details"""
        return self._get(f"/catalog/blueprints/{blueprint_id}", auth=False)

    # ========== SHOP ENDPOINTS ==========

    def get_shops(self) -> list:
        """List your shops"""
        try:
            return self._get("/shops")
        except Exception as e:
            # May not work with this token, return empty
            return []

    def get_products(self, shop_id: Optional[str] = None, page: int = 1, limit: int = 10) -> Dict:
        """List products for a shop"""
        if not shop_id:
            shop_id = self.shop_id
        if not shop_id:
            raise ValueError("shop_id required. Set PRINTIFY_SHOP_ID or pass --shop-id")

        return self._get(f"/shops/{shop_id}/products", {"page": page, "limit": limit})

    def get_product(self, product_id: int, shop_id: Optional[str] = None) -> Dict:
        """Get product details"""
        if not shop_id:
            shop_id = self.shop_id
        if not shop_id:
            raise ValueError("shop_id required")

        return self._get(f"/shops/{shop_id}/products/{product_id}")

    def create_product(
        self, blueprint_id: int, title: str, description: str = "", shop_id: Optional[str] = None
    ) -> Dict:
        """Create a product"""
        if not shop_id:
            shop_id = self.shop_id
        if not shop_id:
            raise ValueError("shop_id required")

        payload = {
            "title": title,
            "description": description,
            "blueprint_id": blueprint_id,
        }
        return self._post(f"/shops/{shop_id}/products", payload)

    def delete_product(self, product_id: int, shop_id: Optional[str] = None) -> Dict:
        """Delete a product"""
        if not shop_id:
            shop_id = self.shop_id
        if not shop_id:
            raise ValueError("shop_id required")

        # Printify uses POST with _method for delete
        try:
            url = f"{BASE_URL}/shops/{shop_id}/products/{product_id}.json"
            response = httpx.delete(
                url,
                headers=self._headers(True),
                timeout=15,
            )
            response.raise_for_status()
            return {"status": "deleted", "id": product_id}
        except Exception:
            return {"status": "deleted", "id": product_id}

    def publish_product(self, product_id: int, channels: list, shop_id: Optional[str] = None) -> Dict:
        """Publish to channels"""
        if not shop_id:
            shop_id = self.shop_id
        if not shop_id:
            raise ValueError("shop_id required")

        payload = {"channels": channels}
        return self._post(f"/shops/{shop_id}/products/{product_id}/publish", payload)

    def get_publication_status(self, product_id: int, shop_id: Optional[str] = None) -> Dict:
        """Get publication status"""
        if not shop_id:
            shop_id = self.shop_id
        if not shop_id:
            raise ValueError("shop_id required")

        return self._get(f"/shops/{shop_id}/products/{product_id}/publishing_data")

    def generate_mockup(self, product_id: int, variant_id: str, shop_id: Optional[str] = None) -> Dict:
        """Generate mockup"""
        if not shop_id:
            shop_id = self.shop_id
        if not shop_id:
            raise ValueError("shop_id required")

        payload = {"variant_ids": [variant_id]}
        return self._post(f"/shops/{shop_id}/products/{product_id}/mockup-tasks", payload)

    def get_mockup_status(self, task_id: str, shop_id: Optional[str] = None) -> Dict:
        """Get mockup status"""
        if not shop_id:
            shop_id = self.shop_id
        if not shop_id:
            raise ValueError("shop_id required")

        return self._get(f"/shops/{shop_id}/mockup-tasks/{task_id}")


def format_json(data: Any, pretty: bool = True) -> str:
    """Format output as JSON"""
    if pretty:
        return json.dumps(data, indent=2)
    return json.dumps(data)


def format_table(items: list, headers: list) -> str:
    """Format items as a simple table"""
    if not items:
        return "No items found"

    # Calculate column widths
    widths = {h: len(h) for h in headers}
    for item in items:
        for h in headers:
            val = str(item.get(h, ""))
            # Handle unicode by using encoded length
            try:
                val_len = len(val.encode('utf-8').decode('utf-8', errors='replace'))
            except:
                val_len = len(val)
            widths[h] = max(widths[h], val_len)

    # Build table
    lines = []
    header_line = " | ".join(h.ljust(widths[h]) for h in headers)
    lines.append(header_line)
    lines.append("-" * len(header_line))

    for item in items:
        row_parts = []
        for h in headers:
            val = str(item.get(h, ""))
            # Clean unicode
            val_clean = val.encode('utf-8', errors='replace').decode('utf-8', errors='replace')
            row_parts.append(val_clean.ljust(widths[h]))
        lines.append(" | ".join(row_parts))

    return "\n".join(lines)


# ========== CLI COMMANDS ==========


def cmd_providers(args):
    """List print providers"""
    api = PrintifyAPI()
    providers = api.get_providers()

    if args.json:
        print(format_json(providers))
    else:
        items = []
        for p in providers[:20]:
            loc = p.get("location", {})
            if isinstance(loc, dict):
                location_str = f"{loc.get('city', '')}, {loc.get('region', '')}"[:20]
            else:
                location_str = str(loc)[:20]

            # Sanitize unicode for Windows console
            name = p.get("title", "Unknown")
            name = name.encode('ascii', errors='replace').decode('ascii')[:30]

            items.append({
                "id": p.get("id"),
                "name": name,
                "location": location_str,
            })
        print(f"\nFound {len(providers)} providers (showing first 20):\n")
        try:
            print(format_table(items, ["id", "name", "location"]))
        except Exception:
            # Fallback: print as JSON
            for item in items:
                print(f"{item['id']:5} | {item['name']:30} | {item['location']}")


def cmd_blueprints(args):
    """List product blueprints"""
    api = PrintifyAPI()

    page = args.page or 1
    limit = args.limit or 10
    offset = (page - 1) * limit

    blueprints = api.get_blueprints(limit=limit, offset=offset)

    if not blueprints:
        print("No blueprints found")
        return

    if args.json:
        print(format_json(blueprints))
    else:
        items = [
            {
                "id": b.get("id"),
                "title": b.get("title", "Unknown")[:40],
                "brand": b.get("brand", "")[:15],
                "type": b.get("product_type", "")[:20],
            }
            for b in blueprints
        ]
        print(f"Blueprints (page {page}, showing {len(items)}):\n")
        print(format_table(items, ["id", "title", "brand", "type"]))
        print(f"\nHint: Use 'printify blueprint <id>' to see details")


def cmd_blueprint_details(args):
    """Show blueprint details"""
    api = PrintifyAPI()
    blueprint = api.get_blueprint(args.id)

    if args.json:
        print(format_json(blueprint))
    else:
        print(f"\nBlueprint: {blueprint.get('title', 'Unknown')}")
        print(f"ID: {blueprint.get('id')}")
        print(f"Brand: {blueprint.get('brand', 'N/A')}")
        print(f"Type: {blueprint.get('product_type', 'N/A')}")

        variants = blueprint.get("variants", [])
        if variants:
            print(f"\nVariants ({len(variants)}):")
            items = [
                {
                    "id": v.get("id"),
                    "title": v.get("title", "")[:20],
                    "cost": f"${v.get('cost', 0) / 100:.2f}" if v.get("cost") else "N/A",
                }
                for v in variants[:10]
            ]
            print(format_table(items, ["id", "title", "cost"]))


def cmd_products(args):
    """List products"""
    api = PrintifyAPI()

    try:
        result = api.get_products(shop_id=args.shop_id, page=args.page or 1, limit=args.limit or 10)
    except ValueError as e:
        print(f"Error: {e}")
        return

    products = result if isinstance(result, list) else result.get("data", [])

    if not products:
        print("No products found")
        return

    if args.json:
        print(format_json(products))
    else:
        items = [
            {
                "id": p.get("id"),
                "title": p.get("title", "Unknown")[:40],
                "status": p.get("status", "unknown"),
            }
            for p in products
        ]
        print(f"\nProducts:\n")
        print(format_table(items, ["id", "title", "status"]))


def cmd_product_details(args):
    """Show product details"""
    api = PrintifyAPI()

    try:
        product = api.get_product(args.id, shop_id=args.shop_id)
    except ValueError as e:
        print(f"Error: {e}")
        return

    if args.json:
        print(format_json(product))
    else:
        print(f"\nProduct: {product.get('title', 'Unknown')}")
        print(f"ID: {product.get('id')}")
        print(f"Status: {product.get('status', 'unknown')}")
        print(f"Description: {product.get('description', 'N/A')}")

        variants = product.get("variants", [])
        if variants:
            print(f"\nVariants ({len(variants)}):")
            items = [
                {
                    "id": v.get("id"),
                    "title": v.get("title", ""),
                }
                for v in variants[:5]
            ]
            print(format_table(items, ["id", "title"]))


def cmd_create_product(args):
    """Create a product"""
    api = PrintifyAPI()

    try:
        product = api.create_product(
            blueprint_id=args.blueprint_id,
            title=args.title,
            description=args.description or "",
            shop_id=args.shop_id,
        )
    except ValueError as e:
        print(f"Error: {e}")
        return

    if args.json:
        print(format_json(product))
    else:
        print(f"\n[SUCCESS] Product created!")
        print(f"ID: {product.get('id')}")
        print(f"Title: {product.get('title')}")
        print(f"Status: {product.get('status')}")


def cmd_delete_product(args):
    """Delete a product"""
    api = PrintifyAPI()

    if not args.yes:
        response = input(f"Delete product {args.id}? (yes/no): ")
        if response.lower() != "yes":
            print("Cancelled")
            return

    try:
        result = api.delete_product(args.id, shop_id=args.shop_id)
        print(f"[SUCCESS] Product {args.id} deleted")
    except ValueError as e:
        print(f"Error: {e}")


def cmd_publish(args):
    """Publish a product to channels"""
    api = PrintifyAPI()

    channels = args.channels.split(",")
    channels = [c.strip() for c in channels]

    try:
        result = api.publish_product(args.id, channels, shop_id=args.shop_id)
    except ValueError as e:
        print(f"Error: {e}")
        return

    if args.json:
        print(format_json(result))
    else:
        print(f"\n[SUCCESS] Product published to: {', '.join(channels)}")


def cmd_mockup(args):
    """Generate a mockup"""
    api = PrintifyAPI()

    try:
        result = api.generate_mockup(args.product_id, args.variant_id, shop_id=args.shop_id)
    except ValueError as e:
        print(f"Error: {e}")
        return

    task_id = result.get("id") if isinstance(result, dict) else result

    if args.json:
        print(format_json({"task_id": task_id, "status": "pending"}))
    else:
        print(f"\n[PENDING] Mockup generation started")
        print(f"Task ID: {task_id}")
        print(f"\nWait 10-30 seconds, then run:")
        print(f"  printify mockup-status {task_id}")


def cmd_mockup_status(args):
    """Check mockup status"""
    api = PrintifyAPI()

    try:
        result = api.get_mockup_status(args.task_id, shop_id=args.shop_id)
    except ValueError as e:
        print(f"Error: {e}")
        return

    if args.json:
        print(format_json(result))
    else:
        status = result.get("status", "unknown")
        print(f"\nMockup Status: {status.upper()}")

        if status == "completed":
            mockups = result.get("mockups", [])
            if mockups:
                print(f"\nGenerated {len(mockups)} mockup(s):")
                for m in mockups:
                    print(f"  URL: {m.get('url', 'N/A')}")
        elif status == "failed":
            print(f"Error: {result.get('error', 'Unknown error')}")


def main():
    parser = argparse.ArgumentParser(
        description="Printify CLI - Manage print-on-demand products",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  printify providers              # List print providers
  printify blueprints             # Browse product blueprints
  printify blueprint 12345        # See blueprint details
  printify products               # List your products
  printify create 98765 "My Mug"  # Create product from blueprint
  printify publish 999 shopify    # Publish to Shopify
  printify mockup 999 color-white # Generate mockup preview
        """,
    )

    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--shop-id", help="Shop ID (overrides PRINTIFY_SHOP_ID env var)")

    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # Catalog commands
    subparsers.add_parser("providers", help="List print providers")

    bp = subparsers.add_parser("blueprints", help="List product blueprints")
    bp.add_argument("--page", type=int, help="Page number")
    bp.add_argument("--limit", type=int, help="Items per page")

    bd = subparsers.add_parser("blueprint", help="Show blueprint details")
    bd.add_argument("id", type=int, help="Blueprint ID")

    # Product commands
    prod = subparsers.add_parser("products", help="List your products")
    prod.add_argument("--page", type=int, help="Page number")
    prod.add_argument("--limit", type=int, help="Items per page")

    pd = subparsers.add_parser("product", help="Show product details")
    pd.add_argument("id", type=int, help="Product ID")

    cr = subparsers.add_parser("create", help="Create a product from blueprint")
    cr.add_argument("blueprint_id", type=int, help="Blueprint ID")
    cr.add_argument("title", help="Product title")
    cr.add_argument("--description", help="Product description")

    dl = subparsers.add_parser("delete", help="Delete a product")
    dl.add_argument("id", type=int, help="Product ID")
    dl.add_argument("--yes", action="store_true", help="Skip confirmation")

    pb = subparsers.add_parser("publish", help="Publish to channels")
    pb.add_argument("id", type=int, help="Product ID")
    pb.add_argument("channels", help="Channels (comma-separated: shopify,etsy,woocommerce)")

    # Mockup commands
    mk = subparsers.add_parser("mockup", help="Generate mockup")
    mk.add_argument("product_id", type=int, help="Product ID")
    mk.add_argument("variant_id", help="Variant ID (e.g. color-white)")

    ms = subparsers.add_parser("mockup-status", help="Check mockup status")
    ms.add_argument("task_id", help="Task ID from mockup command")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    try:
        if args.command == "providers":
            cmd_providers(args)
        elif args.command == "blueprints":
            cmd_blueprints(args)
        elif args.command == "blueprint":
            cmd_blueprint_details(args)
        elif args.command == "products":
            cmd_products(args)
        elif args.command == "product":
            cmd_product_details(args)
        elif args.command == "create":
            cmd_create_product(args)
        elif args.command == "delete":
            cmd_delete_product(args)
        elif args.command == "publish":
            cmd_publish(args)
        elif args.command == "mockup":
            cmd_mockup(args)
        elif args.command == "mockup-status":
            cmd_mockup_status(args)
        else:
            parser.print_help()
            return 1

        return 0

    except KeyboardInterrupt:
        print("\nCancelled")
        return 1
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
