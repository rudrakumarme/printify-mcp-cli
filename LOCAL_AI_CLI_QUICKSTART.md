# Local AI CLI - Quick Start Guide

## What You Have

A **fully working local AI CLI** that:
- ✅ Runs completely on your computer (no cloud needed)
- ✅ Works exactly like Claude Code, Codex, or Gemini CLI
- ✅ Integrates with your Printify tools
- ✅ Keeps conversation history
- ✅ Lets you switch AI models
- ✅ Works offline (after initial setup)

---

## 🚀 Getting Started (3 Steps)

### Step 1: Install Ollama

If you haven't already:

```powershell
# Download from https://ollama.ai
# Run the Windows installer
# Restart your computer
# Verify:
ollama --version
```

### Step 2: Download a Model

```powershell
# Pick ONE of these (recommend Mistral for speed)

# Fast, 4GB (recommended for getting started)
ollama pull mistral

# Better quality, 7GB
ollama pull llama2

# Best for coding, 4GB  
ollama pull neural-chat

# Excellent for code, 7GB
ollama pull dolphin
```

**Takes 5-15 minutes depending on model and internet speed.**

### Step 3: Start Using the CLI

**Open TWO PowerShell windows:**

**Window 1** - Start the Ollama server (keep it running):
```powershell
ollama serve
```

You should see:
```
Listening on 127.0.0.1:11434
```

**Window 2** - Start the CLI:
```powershell
cd C:\Coding\etsy\everbee
python local_ai_cli.py
```

You should see:
```
╔═══════════════════════════════════════════════════════════════╗
║           Local AI CLI - Powered by Ollama                    ║
║  Like Claude Code, Codex, or Gemini CLI - Runs on Your PC    ║
╚═══════════════════════════════════════════════════════════════╝

Checking for Ollama server... ✓
Available models: mistral, llama2
Using model: mistral

Type 'help' for commands, 'exit' to quit.

You: _
```

---

## 💬 Basic Usage

### Chat with AI

```
You: What is Printify?
Assistant: Printify is a print-on-demand platform that lets you create and 
sell custom products without holding inventory...

You: List available print providers
Assistant: I can help with that. Let me check the Printify catalog...
[Runs the Printify tool]
Found 97 print providers available including:
- Printful
- Redbubble
- Gooten
...

You: exit
Goodbye!
```

### Use External Tools

Run any command from within the chat:

```
You: /tool printify providers
[Running: printify providers]

Found 97 providers (showing first 20):

id | name                           | location
---------------------------------------------------
104 | Acrylic Idea Factory           | Tucson, AZ
 14 | ArtsAdd                        | Putian City, Fujian
402 | Atelier Katanga                | Cornebarrieu
...

You: /tool printify blueprints --limit 5
[Running: printify blueprints --limit 5]

Blueprints (page 1, showing 5):

id | title                                    | brand
--------------------------------------------------------------------
 5 | Unisex Cotton Crew Tee                   | Next Level
 6 | Unisex Heavy Cotton Tee                  | Gildan
 9 | Women's Favorite Tee                     | Bella+Canvas
...
```

---

## ⚙️ Commands

### Help & Settings

```
/help           - Show all available commands
/clear          - Clear conversation history (start fresh)
/models         - List installed models
/settings       - Show current configuration
/tool <cmd>     - Run external tool
```

### Model Switching

```
/model mistral      - Fast, 4GB (quick answers)
/model llama2       - Better quality, 7-13GB
/model neural-chat  - Best for code, 4GB
/model dolphin      - Excellent coding, 7-13GB
```

Example:
```
You: /model llama2
Switched to model: llama2

You: Explain machine learning
Assistant: Machine learning is a subset of artificial intelligence...
(Uses the more capable llama2 model)
```

### Exit

```
exit
quit
Ctrl+C
```

---

## 🛠️ Available Tools

### Printify CLI

List print providers:
```
/tool printify providers
```

Browse product templates:
```
/tool printify blueprints
/tool printify blueprints --limit 10
/tool printify blueprints --page 2
```

See all commands:
```
/tool printify --help
```

---

## 📝 Configuration

Optional: Edit `.env.local_ai` to customize:

```ini
# How creative the AI is (0.0-1.0, higher = more creative)
OLLAMA_TEMPERATURE=0.7

# Maximum response length
OLLAMA_MAX_TOKENS=2048

# How many previous messages to remember
OLLAMA_CONTEXT_LINES=10

# Where to save conversation history
OLLAMA_HISTORY_FILE=chat_history.json
```

**Default values work fine for most people.**

---

## 💡 Usage Examples

### Example 1: Get Printify Info

```
You: Show me mug blueprints
Assistant: Let me fetch the available mugs from Printify...

You: /tool printify blueprints | grep -i mug
[Running: printify blueprints | grep -i mug]

147 | Ceramic Mug 11oz               | Printful
148 | Sublimation Ceramic Mug        | Printful
...

You: There are ceramic mugs available. Create a product from blueprint 147
Assistant: I can help you create a mug product. You'll need your shop ID...
```

### Example 2: Code Help

```
You: /model neural-chat
Switched to model: neural-chat

You: Write a Python function to download a file
Assistant: Here's a simple Python function:

def download_file(url, filename):
    import requests
    response = requests.get(url)
    with open(filename, 'wb') as f:
        f.write(response.content)
    print(f"Downloaded: {filename}")

You: How do I use this?
Assistant: You can use it like this:
    download_file('https://example.com/file.zip', 'myfile.zip')
```

### Example 3: Workflow: Create & Explore Products

```
You: /tool printify providers
[Lists 97 print partners]

You: Which providers are in the US?
Assistant: Let me check the output... I see these US providers:
- Printful
- Redbubble
- Gooten
...

You: Show me t-shirt options
Assistant: Let me get those for you

You: /tool printify blueprints --limit 20
[Shows first 20 blueprints]

You: I see t-shirts from ID 5-9. Can you create a product from blueprint 5?
Assistant: I can help with that. You'll need to use the Printify MCP server
or have your shop ID set up. See PRINTIFY_MCP_READY.md for full product creation.
```

---

## 🔄 Workflow: From CLI to Full Production

1. **Use Local CLI** (local_ai_cli.py)
   - Explore Printify catalog
   - Research products
   - Get help and ideas

2. **Use Printify MCP** (mcp_server_printify.py)
   - Full product management
   - Publishing to sales channels
   - Mockup generation
   - Connect to Claude.ai

**Local AI CLI** = Exploration & learning
**Printify MCP + Claude.ai** = Full production management

---

## ⚡ Performance Tips

### Make It Faster

1. **Use Mistral model** (fastest)
   ```
   /model mistral
   ```

2. **Shorter prompts** work faster:
   ```
   GOOD: "List Printify providers"
   SLOW: "Can you please show me a comprehensive list of all the print providers..."
   ```

3. **Close other apps** to free RAM

4. **GPU acceleration** (if you have NVIDIA GPU)
   - Download CUDA from nvidia.com
   - Ollama will auto-detect and use it
   - 2-5x speed improvement

### Monitor Performance

```powershell
# Open Task Manager while running
Ctrl+Shift+Esc

# Watch: python.exe memory usage
```

---

## 🐛 Troubleshooting

### "Cannot connect to Ollama"

```
Error: Cannot connect to Ollama at http://localhost:11434
```

**Fix:** Make sure Ollama is running in another window:
```powershell
ollama serve
```

### "No models found"

```
No models found. Run: ollama pull mistral
```

**Fix:** Download a model:
```powershell
ollama pull mistral
# Wait 5-15 minutes
```

### "Request timed out"

```
Error: Request timed out. Model might be loading. Try again.
```

**Fix:** 
- First response loads model into memory (slow)
- Subsequent responses are faster
- Try again or use a smaller model (mistral)

### Very slow responses

**Solutions:**
1. Switch to faster model: `/model mistral`
2. Close heavy apps (Chrome, VS Code)
3. Check if using CPU only (no GPU) — close other apps to free RAM
4. Use shorter prompts

### Tool execution fails

```
You: /tool printify providers
Error running tool: ...
```

**Fix:**
- Make sure you're in the correct directory: `cd C:\Coding\etsy\everbee`
- Check Python is installed: `python --version`
- Check Printify API token in `.env`: `PRINTIFY_API_TOKEN=your_token`

---

## 📊 Model Comparison

| Model | Speed | Quality | Best For | Memory |
|-------|-------|---------|----------|--------|
| **Mistral** | ⚡⚡⚡ | Good | Quick answers, exploration | 4GB |
| **LLama 2** | ⚡⚡ | Better | Detailed responses | 7GB |
| **Neural Chat** | ⚡⚡⚡ | Good | Code generation | 4GB |
| **Dolphin** | ⚡⚡ | Excellent | Advanced coding | 7GB |

**Recommendation:**
- Start with **Mistral** (fast, easy to use)
- Switch to **LLama 2** for better quality if you have time
- Use **Neural Chat** or **Dolphin** for code-heavy work

---

## 📚 Next Steps

1. **Get Ollama working** - Run `ollama serve`
2. **Download a model** - Run `ollama pull mistral`
3. **Start the CLI** - Run `python local_ai_cli.py`
4. **Explore** - Type `/help` to see commands
5. **Integrate with Printify** - Use `/tool printify providers`

---

## 🎯 Success!

You now have your own **local AI CLI** that:
- Works like Claude Code, Codex, or Gemini CLI
- Runs completely offline on your computer
- Integrates with your Printify tools
- Is free and open-source
- Can be customized and extended

**Enjoy building!** 🚀
