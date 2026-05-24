# Local AI CLI - Like Claude Code, Codex, Gemini (For Your Computer)

## What You'll Get

A **local AI assistant CLI** that:
- ✅ Runs completely on your computer (no cloud needed)
- ✅ Works like Claude Code / Codex
- ✅ Can run AI models locally (offline)
- ✅ Integrates with tools like Printify
- ✅ Free and open-source
- ✅ Private (your data stays on your PC)

---

## 🎯 How It Works (Overview)

```
Your Command
    ↓
Local AI CLI (Python tool)
    ↓
Local LLM (Ollama/LM Studio)
    ↓
AI Model (runs on your PC)
    ↓
Response Generated
    ↓
Display to User
```

**Unlike Claude Code:** 
- Claude Code = Cloud-based (requires internet)
- **Our Tool** = Local (works offline, free)

---

## 📦 Installation (3 Steps)

### Step 1: Install Ollama (The AI Model Manager)

**Download:** https://ollama.ai

**Installation:**
1. Download the Windows installer
2. Run the installer
3. Restart your computer
4. Open PowerShell and test:
   ```powershell
   ollama --version
   ```

**What it does:** Ollama lets you run AI models locally (like downloading a program that can think)

### Step 2: Download an AI Model

Open PowerShell and run:

```powershell
# Download Mistral (7B - fast, good quality)
ollama pull mistral

# OR download Llama 2 (slower but better)
ollama pull llama2

# OR download Neural Chat (good for code)
ollama pull neural-chat
```

**Download times:** 5-15 minutes depending on model (4-7GB)

**After download:** Model is ready to use offline

### Step 3: Create Local AI CLI

Already created! File: `local_ai_cli.py` (see next section)

---

## 💻 Local AI CLI Tool

I'll create `local_ai_cli.py` for you that:
- Connects to Ollama running on your PC
- Provides a chat interface (like Claude Code)
- Can run tools (like Printify)
- Saves conversation history

---

## 🚀 Quick Start

### Step 1: Start Ollama Server

```powershell
# Open PowerShell, run:
ollama serve

# You should see:
# Listening on 127.0.0.1:11434
# (Keep this window open)
```

### Step 2: Use the CLI (New PowerShell Window)

```powershell
cd C:\Coding\etsy\everbee
python local_ai_cli.py

# You'll see:
# Local AI CLI (Powered by Ollama + Mistral)
# Type 'help' for commands
# Type 'exit' to quit
# 
# You: _
```

### Step 3: Chat with AI

```
You: What is Printify?

AI: Printify is a print-on-demand platform that lets you create and 
sell custom products...

You: List available print providers

AI: I can help with that. Let me check the Printify catalog...
[Uses Printify CLI tool]
Found 97 print providers...

You: exit
```

---

## 📚 Available Models (Comparison)

| Model | Size | Speed | Quality | Code | Memory |
|-------|------|-------|---------|------|--------|
| **Mistral** | 7B | ⚡⚡⚡ | ⭐⭐⭐ | Good | 4GB |
| **Neural Chat** | 7B | ⚡⚡⚡ | ⭐⭐⭐ | **Best** | 4GB |
| **Llama 2** | 7B/13B | ⚡⚡ | ⭐⭐⭐⭐ | Good | 4GB/8GB |
| **Dolphin** | 7B/13B | ⚡⚡ | ⭐⭐⭐⭐ | **Excellent** | 4GB/8GB |

**Recommendation:**
- **Quick start:** Mistral (fast, small)
- **Best code:** Neural Chat or Dolphin
- **Best quality:** Llama 2 (13B)

---

## 🔧 How It Works (Technical)

### Architecture

```
┌─────────────────────────────────────┐
│     Local AI CLI (Python)           │
│   - Chat interface                  │
│   - Tool integration                │
│   - History management              │
└──────────┬──────────────────────────┘
           │ HTTP Request
           ↓
┌─────────────────────────────────────┐
│   Ollama (localhost:11434)          │
│   - Model management                │
│   - API server                      │
└──────────┬──────────────────────────┘
           │ Loads model
           ↓
┌─────────────────────────────────────┐
│   AI Model (Mistral/Llama/etc)      │
│   - Runs on your GPU/CPU            │
│   - Generates responses             │
│   - ~6-7GB RAM usage                │
└─────────────────────────────────────┘
```

### Request Flow

1. **You type:** "What print providers are available?"
2. **CLI sends:** HTTP POST to `http://localhost:11434/api/generate`
3. **Ollama loads:** AI model into memory
4. **Model processes:** Your question
5. **Model generates:** Response token by token (streaming)
6. **CLI displays:** Response in real-time
7. **Saves to:** Local conversation history

### API Endpoint

```python
# Ollama API (local)
POST http://localhost:11434/api/generate

Request:
{
    "model": "mistral",
    "prompt": "What is Printify?",
    "stream": true
}

Response (streaming):
{
    "response": "Printify is a print-on-demand...",
    "done": false
}
```

---

## 🎯 Features Included

### 1. Chat Interface
```
You: Hello
AI: Hi! I'm your local AI assistant...
```

### 2. Tool Integration
```
You: List Printify providers
AI: [Runs: python printify_cli.py providers]
Found 97 print providers...
```

### 3. Conversation History
```
You: Remember this: My favorite color is blue
AI: I'll remember that for this conversation

You: What color do I like?
AI: You mentioned your favorite color is blue
```

### 4. Commands
```
/help           - Show commands
/clear          - Clear history
/tools          - Show available tools
/models         - List installed models
/settings       - Show configuration
exit/quit       - Exit CLI
```

### 5. Model Switching
```
/model mistral  - Switch to Mistral
/model llama2   - Switch to Llama 2
/model neural-chat - Switch to Neural Chat
```

---

## 💡 Use Cases

### 1. General Questions
```
You: Explain machine learning
AI: Machine learning is a subset of AI where...
```

### 2. Code Generation
```
You: Write a Python function to read CSV files
AI: 
def read_csv_file(filename):
    import csv
    with open(filename, 'r') as f:
        reader = csv.DictReader(f)
        return list(reader)
```

### 3. Integration with Tools
```
You: Show me the 5 cheapest print providers
AI: [Runs Printify tool]
AI: Here are the providers sorted by cost...
```

### 4. Problem Solving
```
You: I have a Python error: "TypeError: unsupported operand type"
AI: This error occurs when you try to add incompatible types...
Let me see your code...
```

### 5. Learning
```
You: Teach me about REST APIs
AI: REST stands for Representational State Transfer...
Here are the key concepts:
1. Resources
2. Methods
3. Status Codes
...
```

---

## 📊 Comparison: Local vs Cloud

| Feature | Local (Ollama) | Claude Code | Codex |
|---------|---|---|---|
| **Cost** | Free ✅ | $20/month | Pay per API |
| **Internet** | Not needed ✅ | Required | Required |
| **Speed** | Fast (local) ✅ | Medium | Fast |
| **Privacy** | 100% Private ✅ | Anthropic servers | OpenAI servers |
| **Offline** | Yes ✅ | No | No |
| **Installation** | Easy (Ollama) | Not available | API key only |
| **Data** | Stays on PC ✅ | Uploaded | Uploaded |
| **Quality** | Good (7-13B) | Excellent | Excellent |

---

## 🖥️ System Requirements

### Minimum
- **CPU:** Intel i5 / AMD Ryzen 5
- **RAM:** 8GB (4GB minimum, slower)
- **Storage:** 10GB (for model + OS)
- **Internet:** Only for download (not needed after)

### Recommended
- **CPU:** Intel i7+ / AMD Ryzen 7+
- **RAM:** 16GB+
- **GPU:** Optional (speeds up processing 2-5x)
  - NVIDIA: CUDA support (best)
  - AMD: ROCm support
  - CPU only: Works fine, slower
- **Storage:** 20GB+ SSD

### GPU Acceleration (Optional)

**NVIDIA (Recommended):**
```powershell
# Download CUDA 11.8+
# https://developer.nvidia.com/cuda-downloads

# Ollama will auto-detect and use GPU
ollama serve
# You'll see: "GPU" in output if detected
```

**Without GPU:** Still works, just slower (5-30 sec per response)

---

## 🎓 Learning Resources

### Understand How It Works

1. **LLMs (Large Language Models)**
   - They're AI models trained on billions of texts
   - Can answer questions, write code, explain concepts
   - Run locally without cloud

2. **Ollama**
   - Manages models (download, update, run)
   - Provides HTTP API for accessing models
   - Works offline

3. **Your CLI Tool**
   - Sends requests to Ollama
   - Displays responses
   - Integrates with other tools

### Model Sizes Explained

- **7B (7 billion parameters)** = ~7GB, fast, good
- **13B (13 billion parameters)** = ~13GB, medium speed, better
- **70B (70 billion)** = ~70GB+, very good, needs GPU

Think of parameters like neurons in a brain - more = smarter but slower/bigger

---

## ⚡ Performance Tips

### Make It Faster

1. **Use smaller model**
   ```powershell
   ollama pull mistral  # Fastest
   ```

2. **Get GPU acceleration**
   - Download CUDA (NVIDIA)
   - Or use AMD ROCm
   - 2-5x speed improvement

3. **Close other apps**
   - Frees up RAM
   - Faster processing

4. **Use shorter prompts**
   ```
   GOOD: "List Printify providers"
   BAD: "Can you please show me a comprehensive list of all the print providers available in the Printify platform with their details?"
   ```

### Monitor Performance

```powershell
# Check CPU/RAM usage while running
# Open Task Manager (Ctrl+Shift+Esc)
# Watch: Python.exe memory usage
```

---

## 🚨 Troubleshooting

### "Connection refused"
```
Error: Failed to connect to http://localhost:11434

Fix: Start Ollama server first
- Open PowerShell
- Run: ollama serve
- Keep it running
```

### "Model not found"
```
Error: Model 'mistral' not found

Fix: Download the model
- ollama pull mistral
- Wait for download to complete
```

### "Out of memory"
```
Error: Cannot load model (not enough RAM)

Fix:
1. Close other apps
2. Use smaller model (mistral instead of llama2-13b)
3. Increase virtual memory/swap
```

### "Very slow responses"
```
Solution:
1. Check if using CPU only (no GPU)
2. Close heavy apps (Chrome, VS Code, etc)
3. Use smaller model
```

---

## 🔄 Workflow Example

### Your Goal: Create a Printify Product

```
You: Help me create a Printify product

AI: I can help! Let me check what products are available.

You: Show me available blueprints

AI: [Runs: printify_cli.py blueprints --limit 5]
    Found 1409 blueprints. Here are 5:
    - ID 5: Unisex Cotton Crew Tee
    - ID 6: Unisex Heavy Cotton Tee
    - ID 9: Women's Favorite Tee
    ...

You: Create a product from blueprint 5 with title "My Custom Tee"

AI: [Runs: printify_cli.py create 5 "My Custom Tee"]
    Product created!
    ID: 999
    Title: My Custom Tee
    Status: Draft

You: Can you publish it to Shopify?

AI: I'll publish your product to Shopify
    [Runs: printify_cli.py publish 999 shopify]
    ✅ Published successfully!
```

---

## 📝 Configuration

### Create `config.json`

```json
{
  "ollama_url": "http://localhost:11434",
  "default_model": "mistral",
  "temperature": 0.7,
  "max_tokens": 2048,
  "context_lines": 10,
  "history_file": "chat_history.txt",
  "enable_tools": true
}
```

### Settings
- **temperature:** 0-1 (lower = more consistent, higher = creative)
- **max_tokens:** Response length
- **context_lines:** Remember last N messages
- **enable_tools:** Use Printify CLI tools

---

## 🎯 Next: Build the CLI

See `local_ai_cli.py` (next file) for the actual tool implementation.

Key features:
- Connect to Ollama
- Chat interface
- Tool integration
- History management
- Model switching
- Streaming responses

---

## Summary

| Step | Action | Time |
|------|--------|------|
| 1 | Download Ollama | 5 min |
| 2 | Install Ollama | 5 min |
| 3 | Download model | 10-20 min |
| 4 | Create CLI tool | 5 min |
| 5 | Start using | 0 min |

**Total:** ~30-40 minutes first time

After that: Just run `python local_ai_cli.py` and start chatting!

---

## Resources

- **Ollama:** https://ollama.ai
- **Models:** https://ollama.ai/library
- **LLM Guide:** https://platform.openai.com/docs/guides/gpt
- **REST API:** https://developers.google.com/learn/libraries/api-basics

You now understand how to run AI locally like Claude Code! 🚀
