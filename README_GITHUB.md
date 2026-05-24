# Printify MCP Server & CLI

**Build print-on-demand products with Printify through Claude.ai and your terminal.**

A complete Model Context Protocol (MCP) server and command-line interface for managing Printify print-on-demand operations. Create products, publish to multiple sales channels, generate mockups, and manage webhooks — all from Claude.ai or your terminal.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9+-blue)](https://www.python.org/downloads/)
[![FastMCP](https://img.shields.io/badge/FastMCP-1.0+-green)](https://github.com/anthropics/mcp)

---

## 🎯 Features

### Printify MCP Server
Connect to Claude.ai with 18 powerful tools:

#### Discovery (No Auth)
- Browse 1,409+ product blueprints
- View 97 print providers
- Get blueprint details with variants and pricing

#### Product Management
- List, create, update, delete products
- Pagination support
- Full product metadata control

#### Publishing
- Publish to Shopify, Etsy, WooCommerce, custom channels
- Check publication status
- Unpublish from specific channels

#### Mockups
- Generate visual previews asynchronously
- Poll mockup generation status
- Get image URLs for product variants

#### Webhooks
- Subscribe to events (product_published, mockup_task_finished, etc.)
- List active webhooks
- Manage subscriptions

#### Shipping & Location
- Get shipping rates by country
- View supported shipping destinations

### Printify CLI
Standalone terminal tool for quick operations:

```bash
# Browse catalog
printify providers              # List 97 print partners
printify blueprints            # Browse 1,409+ templates
printify blueprints --limit 10 # Limit results
printify blueprints --page 2   # Pagination

# Manage products
printify products              # List your products
printify product <id>          # Get product details
printify create <blueprint_id> "<title>"
printify delete <id>
printify publish <id> shopify,etsy

# Generate previews
printify mockup <product_id> <variant_id>
printify mockup-status <task_id>

# Get help
printify --help
```

### Local AI CLI
Optional: Run a local Claude Code-like CLI using Ollama:

```bash
python local_ai_cli.py

You: What print providers are available?
AI: Let me check...
You: /tool printify providers
[Lists 97 providers]
```

---

## 🚀 Quick Start

### Option 1: Use with Claude.ai (Recommended)

1. **Get your Printify API token:**
   - Go to [Printify Dashboard](https://printify.com) → Settings → API
   - Copy your Personal Access Token

2. **Clone & configure:**
   ```bash
   git clone https://github.com/yourusername/printify-mcp.git
   cd printify-mcp
   cp .env.example .env
   # Edit .env and paste your token:
   # PRINTIFY_API_TOKEN=your_token_here
   # PRINTIFY_SHOP_ID=12345  (optional)
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements-printify.txt
   ```

4. **Start the MCP server:**
   ```powershell
   # Windows
   .\start_printify_mcp.ps1
   
   # Linux/Mac
   python mcp_server_printify.py --http 8000
   ```

5. **Add to Claude.ai:**
   - Copy the tunnel URL from the script output
   - Go to [Claude.ai](https://claude.ai) → Settings → Integrations
   - Paste URL → Add integration
   - Now you have 18 Printify tools in Claude!

### Option 2: Use the CLI (Terminal Only)

```bash
# Install
pip install -r requirements-printify.txt

# Configure
cp .env.example .env
# Edit .env with your PRINTIFY_API_TOKEN

# Use
python printify_cli.py providers
python printify_cli.py blueprints --limit 20
python printify_cli.py create 5 "My Product Title"
```

### Option 3: Use Local AI CLI

```bash
# Prerequisites: Ollama installed (https://ollama.ai)
ollama pull mistral  # Or llama2, neural-chat, dolphin

# Terminal 1: Start Ollama
ollama serve

# Terminal 2: Start Local AI CLI
python local_ai_cli.py

# In the CLI:
You: Show me available mugs
You: /tool printify blueprints | grep -i mug
You: /model llama2
You: /help
```

---

## 📚 Documentation

| File | Purpose |
|------|---------|
| [`PRINTIFY_QUICKSTART.md`](PRINTIFY_QUICKSTART.md) | Get started with the MCP server |
| [`PRINTIFY_CLI_GUIDE.md`](PRINTIFY_CLI_GUIDE.md) | CLI usage and examples |
| [`PRINTIFY_API_REFERENCE.md`](PRINTIFY_API_REFERENCE.md) | Complete API endpoint documentation |
| [`LOCAL_AI_SETUP_GUIDE.md`](LOCAL_AI_SETUP_GUIDE.md) | Set up Ollama for local AI |
| [`LOCAL_AI_CLI_QUICKSTART.md`](LOCAL_AI_CLI_QUICKSTART.md) | Use the local Claude Code-like CLI |

---

## 🛠️ Architecture

```
┌─────────────────────────────────────┐
│      Claude.ai                      │
│   (uses 18 MCP tools)               │
└──────────┬──────────────────────────┘
           │ HTTPS tunnel (localhost.run)
           ↓
┌─────────────────────────────────────┐
│  FastMCP Server                     │
│  (mcp_server_printify.py)           │
│  - Tool definitions                 │
│  - Error handling                   │
│  - Response formatting              │
└──────────┬──────────────────────────┘
           │ HTTP requests
           ↓
┌─────────────────────────────────────┐
│  Printify API v1                    │
│  https://api.printify.com/v1        │
│  - 18 endpoints                     │
│  - Bearer token auth                │
└─────────────────────────────────────┘
```

**CLI Architecture:**
```
User Terminal
    ↓
printify_cli.py
    ↓
PrintifyAPI class (httpx)
    ↓
Printify REST API v1
```

**Local AI Architecture:**
```
local_ai_cli.py
    ↓
Ollama (localhost:11434)
    ↓
AI Model (Mistral, Llama, etc.)
    ↓
Can also run: /tool printify providers
```

---

## 📋 Requirements

- **Python 3.9+**
- **Printify API token** (get from https://printify.com dashboard)
- **Printify shop ID** (optional, for product management)
- **httpx, mcp, fastmcp** (auto-installed)
- **Ollama** (only if using local AI CLI)

---

## 🔑 Configuration

### Environment Variables

Create `.env` file:

```bash
# Required
PRINTIFY_API_TOKEN=your_token_here

# Optional
PRINTIFY_SHOP_ID=12345                    # Default shop ID
PRINTIFY_API_BASE_URL=https://api.printify.com/v1
OLLAMA_URL=http://localhost:11434         # For local AI CLI
OLLAMA_MODEL=mistral                      # Default model
```

See `.env.example` for all available options.

---

## 🧪 Testing

### Test Catalog (No Auth)
```bash
# This works without authentication
python printify_cli.py providers
python printify_cli.py blueprints --limit 5
```

### Test with Auth
```bash
# Requires PRINTIFY_API_TOKEN
python test_printify_mcp.py
```

### Test MCP Server
```bash
python mcp_server_printify.py --http 8000
# Should start on localhost:8000
# Check at http://localhost:8000/sse
```

---

## 💡 Common Workflows

### Workflow 1: Explore Products

```bash
# 1. Browse providers
python printify_cli.py providers

# 2. Find mugs
python printify_cli.py blueprints | grep -i mug

# 3. Get mug details
python printify_cli.py blueprint 147

# 4. Output as JSON for processing
python printify_cli.py blueprints --json > blueprints.json
```

### Workflow 2: Create & Publish (with MCP)

```
Claude: "Create a t-shirt product from blueprint 5"
→ Uses: create_product(shop_id=123, blueprint_id=5, title="My Tee")
→ Returns: product_id=999

Claude: "Publish it to Shopify and Etsy"
→ Uses: publish_to_channels(shop_id=123, product_id=999, channels=['shopify','etsy'])
→ Returns: Success!

Claude: "Generate a mockup of the white variant"
→ Uses: generate_mockup(shop_id=123, product_id=999, variant_id='white')
→ Returns: task_id=abc123
→ (wait 10-30s)
→ Uses: get_mockup_status(shop_id=123, task_id=abc123)
→ Returns: image URL
```

### Workflow 3: Webhook Monitoring

```
Claude: "Subscribe to when my products are published"
→ Uses: create_webhook(events=['product_published'], url='https://example.com/hook')

Claude: "Show me my webhooks"
→ Uses: list_webhooks()
→ Returns: All active subscriptions
```

---

## 🔗 API Endpoints (18 Tools)

### Catalog (3)
- `list_blueprints(category, page, limit)` 
- `get_blueprint_details(blueprint_id)`
- `list_print_providers()`

### Products (5)
- `list_products(shop_id, page, limit)`
- `get_product(shop_id, product_id)`
- `create_product(shop_id, blueprint_id, title, description)`
- `update_product(shop_id, product_id, ...)`
- `delete_product(shop_id, product_id)`

### Publishing (3)
- `publish_to_channels(shop_id, product_id, channels)`
- `unpublish_product(shop_id, product_id, channels)`
- `get_publication_status(shop_id, product_id)`

### Mockups (2)
- `generate_mockup(shop_id, product_id, variant_id, options)`
- `get_mockup_status(shop_id, task_id)`

### Webhooks (3)
- `list_webhooks()`
- `create_webhook(events, url, retry_policy)`
- `delete_webhook(webhook_id)`

### Shipping & Location (2)
- `get_shipping_rates(product_id, country)`
- `list_supported_countries()`

---

## ⚠️ Important Notes

1. **Shop ID Required** — Most operations need your shop ID (get from Printify dashboard)
2. **Rate Limits** — 600 req/min global, 200 req/30min for publishing
3. **Async Mockups** — Mockup generation returns task_id; poll status to get image
4. **Token Scope** — Some endpoints limited by token permissions (catalog always works)

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| "Cannot connect to Ollama" | Run `ollama serve` first |
| "Unauthorized" (401) | Check PRINTIFY_API_TOKEN in .env |
| "Shop not found" (404) | Verify PRINTIFY_SHOP_ID is correct |
| "Rate limited" (429) | Wait 30-60 seconds, retry |
| Models endpoint 401 | Token limitation; works without auth for catalog |
| Mockup stuck pending | Check Printify dashboard; product may need design |

See [`PRINTIFY_API_REFERENCE.md`](PRINTIFY_API_REFERENCE.md) for detailed error codes.

---

## 📦 Project Structure

```
printify-mcp/
├── mcp_server_printify.py        # MCP server (18 tools)
├── printify_cli.py               # CLI tool
├── local_ai_cli.py               # Optional: Local Claude Code-like CLI
├── start_printify_mcp.ps1        # Launch script (Windows)
├── test_printify_mcp.py          # Test suite
├── requirements-printify.txt     # Python dependencies
├── .env.example                  # Configuration template
├── .gitignore                    # Git ignore rules
├── PRINTIFY_QUICKSTART.md        # Getting started
├── PRINTIFY_CLI_GUIDE.md         # CLI documentation
├── PRINTIFY_API_REFERENCE.md     # API docs
├── LOCAL_AI_SETUP_GUIDE.md       # Ollama setup
└── README.md                     # This file
```

---

## 🤝 Contributing

Pull requests welcome! Areas for improvement:
- Additional error handling
- Performance optimizations
- More comprehensive testing
- Documentation improvements
- Support for additional sales channels

---

## 📄 License

MIT License - see LICENSE file for details.

---

## 🚀 Getting Help

1. **CLI Help:**
   ```bash
   python printify_cli.py --help
   python printify_cli.py providers --help
   ```

2. **MCP Server:**
   - Check startup logs in `printify_mcp.log`
   - Verify token: `python test_printify_mcp.py`

3. **Printify API Docs:**
   - https://developers.printify.com/

4. **MCP Framework:**
   - https://modelcontextprotocol.io/

---

## 📞 Support

- **Printify:** https://printify.com/help
- **Claude/MCP:** https://modelcontextprotocol.io/docs
- **Issues:** Open a GitHub issue for bugs/requests

---

## ✨ What's Next?

1. **Get Token** → Printify dashboard → Settings → API
2. **Clone Repo** → `git clone <this-repo>`
3. **Install** → `pip install -r requirements-printify.txt`
4. **Configure** → Edit `.env` with your token
5. **Start** → `start_printify_mcp.ps1` (MCP) or `python printify_cli.py` (CLI)
6. **Build** → Create awesome print-on-demand products!

---

**Made with ❤️ for print-on-demand entrepreneurs**
