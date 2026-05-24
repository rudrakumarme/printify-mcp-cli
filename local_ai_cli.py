#!/usr/bin/env python3
"""
Local AI CLI - Like Claude Code, Codex, or Gemini CLI
Runs completely on your computer using Ollama

Usage:
    python local_ai_cli.py

Commands:
    /help           - Show available commands
    /clear          - Clear conversation history
    /model <name>   - Switch AI model (mistral, llama2, neural-chat, dolphin)
    /models         - List installed models
    /tools          - Show available tools
    /settings       - Show current configuration
    /tool <cmd>     - Run a tool (e.g. '/tool printify providers')
    exit/quit       - Exit the CLI
"""

import os
import sys
import json
import time
import requests
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, List, Any

class OllamaConfig:
    def __init__(self):
        self.base_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
        self.default_model = os.getenv("OLLAMA_MODEL", "mistral")
        self.temperature = float(os.getenv("OLLAMA_TEMPERATURE", "0.7"))
        self.max_tokens = int(os.getenv("OLLAMA_MAX_TOKENS", "2048"))
        self.context_lines = int(os.getenv("OLLAMA_CONTEXT_LINES", "10"))
        self.history_file = os.getenv("OLLAMA_HISTORY_FILE", "chat_history.json")
        self.enable_tools = os.getenv("OLLAMA_TOOLS", "true").lower() == "true"

class LocalAICLI:
    def __init__(self):
        self.config = OllamaConfig()
        self.current_model = self.config.default_model
        self.history: List[Dict[str, str]] = []
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "LocalAI-CLI/1.0"})
        self.load_history()

    def check_ollama(self) -> bool:
        """Check if Ollama server is running."""
        try:
            response = self.session.get(f"{self.config.base_url}/api/tags", timeout=2)
            return response.status_code == 200
        except requests.exceptions.ConnectionError:
            return False
        except Exception:
            return False

    def get_available_models(self) -> List[str]:
        """Get list of available models from Ollama."""
        try:
            response = self.session.get(f"{self.config.base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                data = response.json()
                models = [m["name"].split(":")[0] for m in data.get("models", [])]
                return sorted(set(models))  # Unique model names
            return []
        except Exception as e:
            return []

    def load_history(self):
        """Load conversation history from file."""
        try:
            if os.path.exists(self.config.history_file):
                with open(self.config.history_file, 'r') as f:
                    self.history = json.load(f)
        except Exception as e:
            print(f"Warning: Could not load history: {e}")
            self.history = []

    def save_history(self):
        """Save conversation history to file."""
        try:
            with open(self.config.history_file, 'w') as f:
                json.dump(self.history, f, indent=2)
        except Exception as e:
            print(f"Warning: Could not save history: {e}")

    def get_context(self) -> str:
        """Build context from conversation history."""
        if not self.history:
            return ""

        # Get last N context lines
        context_messages = self.history[-self.config.context_lines * 2:]
        context = "\n".join([
            f"{'User' if m['role'] == 'user' else 'Assistant'}: {m['content']}"
            for m in context_messages
        ])
        return context

    def stream_response(self, prompt: str) -> str:
        """Get streaming response from Ollama."""
        try:
            url = f"{self.config.base_url}/api/generate"

            full_prompt = prompt
            if self.get_context():
                full_prompt = f"{self.get_context()}\n\nUser: {prompt}"

            payload = {
                "model": self.current_model,
                "prompt": full_prompt,
                "stream": True,
                "temperature": self.config.temperature,
                "num_predict": self.config.max_tokens,
            }

            response = self.session.post(url, json=payload, stream=True, timeout=60)

            if response.status_code != 200:
                return f"Error: Ollama returned status {response.status_code}"

            full_response = ""
            print("\nAssistant: ", end="", flush=True)

            for line in response.iter_lines():
                if line:
                    try:
                        data = json.loads(line)
                        chunk = data.get("response", "")
                        if chunk:
                            print(chunk, end="", flush=True)
                            full_response += chunk
                    except json.JSONDecodeError:
                        pass

            print("\n")
            return full_response

        except requests.exceptions.Timeout:
            return "Error: Request timed out. Model might be loading. Try again."
        except requests.exceptions.ConnectionError:
            return "Error: Cannot connect to Ollama. Make sure it's running (ollama serve)"
        except Exception as e:
            return f"Error: {str(e)}"

    def run_tool(self, command: str) -> str:
        """Execute an external tool (e.g., printify_cli.py)."""
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30
            )

            output = result.stdout
            if result.stderr:
                output += f"\nErrors:\n{result.stderr}"

            return output if output else "(no output)"

        except subprocess.TimeoutExpired:
            return "Error: Tool execution timed out"
        except Exception as e:
            return f"Error running tool: {str(e)}"

    def handle_tool_request(self, user_input: str) -> Optional[str]:
        """Check if user is requesting a tool and execute it."""
        if user_input.startswith("/tool "):
            command = user_input[6:].strip()
            if not command:
                print("Usage: /tool <command>")
                print("Example: /tool printify providers")
                return None

            print(f"\n[Running: {command}]")
            output = self.run_tool(command)
            print(output)
            return output

        return None

    def handle_commands(self, user_input: str) -> bool:
        """Handle special commands. Returns True if command was handled."""
        cmd = user_input.strip().lower()

        if cmd in ["exit", "quit"]:
            print("\nGoodbye!")
            self.save_history()
            sys.exit(0)

        elif cmd == "/help":
            print("""
Available Commands:
  /help           - Show this help message
  /clear          - Clear conversation history
  /model <name>   - Switch model (mistral, llama2, neural-chat, dolphin)
  /models         - List available models
  /tools          - Show available tools
  /settings       - Show current settings
  /tool <cmd>     - Run external tool
  exit/quit       - Exit CLI

Tools:
  printify        - Printify print-on-demand CLI
                   Example: /tool printify providers
                   Example: /tool printify blueprints --limit 10

Model Commands:
  /model mistral    - Fast, 4GB, good for quick answers
  /model llama2     - Better quality, 7-13GB
  /model neural-chat - Best for code, 4GB
  /model dolphin    - Excellent coding, 7-13GB
""")
            return True

        elif cmd == "/clear":
            self.history = []
            self.save_history()
            print("Conversation history cleared.")
            return True

        elif cmd == "/models":
            models = self.get_available_models()
            if models:
                print(f"\nAvailable models: {', '.join(models)}")
                print(f"Currently using: {self.current_model}")
            else:
                print("No models found. Run: ollama pull mistral")
            return True

        elif cmd == "/tools":
            print("""
Available Tools:
  printify        - Printify CLI for print-on-demand products
                   Usage: /tool printify <command>

Commands:
  /tool printify providers           - List 97 print partners
  /tool printify blueprints          - List 1409+ product templates
  /tool printify blueprints --limit 5 - Limit results
  /tool printify --help             - Show all Printify commands
""")
            return True

        elif cmd == "/settings":
            print(f"""
Current Settings:
  Ollama URL:       {self.config.base_url}
  Current Model:    {self.current_model}
  Temperature:      {self.config.temperature}
  Max Tokens:       {self.config.max_tokens}
  Context Lines:    {self.config.context_lines}
  History File:     {self.config.history_file}
  Tools Enabled:    {self.config.enable_tools}
""")
            return True

        elif cmd.startswith("/model "):
            model_name = cmd[7:].strip()
            if not model_name:
                print("Usage: /model <name>")
                return True

            available = self.get_available_models()
            if model_name not in available:
                print(f"Model '{model_name}' not found.")
                print(f"Available: {', '.join(available)}")
                print(f"\nTo download: ollama pull {model_name}")
                return True

            self.current_model = model_name
            print(f"Switched to model: {self.current_model}")
            return True

        return False

    def run(self):
        """Main CLI loop."""
        print("╔═══════════════════════════════════════════════════════════════╗")
        print("║           Local AI CLI - Powered by Ollama                    ║")
        print("║  Like Claude Code, Codex, or Gemini CLI - Runs on Your PC    ║")
        print("╚═══════════════════════════════════════════════════════════════╝\n")

        # Check if Ollama is running
        print("Checking for Ollama server...", end=" ", flush=True)
        if not self.check_ollama():
            print("❌")
            print(f"\nError: Cannot connect to Ollama at {self.config.base_url}")
            print("\nTo start Ollama, open PowerShell and run:")
            print("  ollama serve")
            sys.exit(1)
        print("✓")

        # Check for models
        models = self.get_available_models()
        if not models:
            print("No models found.")
            print("\nTo download a model, open PowerShell and run:")
            print("  ollama pull mistral    # Fast, 4GB")
            print("  ollama pull llama2     # Better, 7GB")
            sys.exit(1)

        print(f"Available models: {', '.join(models)}")
        print(f"Using model: {self.current_model}\n")
        print("Type 'help' for commands, 'exit' to quit.\n")

        while True:
            try:
                user_input = input("You: ").strip()

                if not user_input:
                    continue

                # Handle commands
                if user_input.startswith("/"):
                    self.handle_commands(user_input)
                    continue

                # Handle tool requests
                if user_input.startswith("/tool"):
                    self.handle_tool_request(user_input)
                    continue

                # Get AI response
                response = self.stream_response(user_input)

                # Save to history
                self.history.append({"role": "user", "content": user_input})
                self.history.append({"role": "assistant", "content": response})
                self.save_history()

            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                self.save_history()
                sys.exit(0)
            except Exception as e:
                print(f"\nError: {e}")

def main():
    cli = LocalAICLI()
    cli.run()

if __name__ == "__main__":
    main()
