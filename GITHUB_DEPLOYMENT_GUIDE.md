# GitHub Deployment Guide

Your Printify MCP & CLI is ready to be pushed to GitHub! Follow these steps:

---

## Step 1: Create a GitHub Repository

1. **Go to GitHub.com** and log in (create account if needed)
2. **Click the "+" icon** (top right) → Select "New repository"
3. **Fill in the details:**
   - Repository name: `printify-mcp` (or your preferred name)
   - Description: "Printify MCP Server & CLI for print-on-demand products"
   - Visibility: Choose "Public" (for open source) or "Private"
   - Do NOT initialize with README, .gitignore, or license (we have those)
4. **Click "Create repository"**

---

## Step 2: Get Your Repository URL

After creating, you'll see a page with commands. **Copy your repository URL** — it looks like:
```
https://github.com/yourusername/printify-mcp.git
```

Or if using SSH:
```
git@github.com:yourusername/printify-mcp.git
```

---

## Step 3: Push Your Code (Choose One)

### Option A: Using HTTPS (Easier)

```powershell
# Add the remote repository
git remote add origin https://github.com/yourusername/printify-mcp.git

# Rename branch to main (optional but recommended)
git branch -M main

# Push to GitHub
git push -u origin main
```

**You'll be prompted for credentials:**
- Username: Your GitHub username
- Password: Your GitHub personal access token (not password)

### Option B: Using SSH (More Secure)

```powershell
# Add the remote repository
git remote add origin git@github.com:yourusername/printify-mcp.git

# Rename branch to main (optional)
git branch -M main

# Push to GitHub
git push -u origin main
```

**Note:** You need SSH keys set up on GitHub (see below)

---

## Step 4: Verify It Worked

Go to your GitHub repository URL and you should see:
- All 18 files ✓
- Clean file structure ✓
- README_GITHUB.md as the main README ✓
- All documentation ✓

---

## 📝 GitHub Personal Access Token (HTTPS Method)

If using HTTPS, you'll need a personal access token:

1. **Go to GitHub Settings:**
   - Top right profile icon → Settings
   - Left menu → Developer settings → Personal access tokens → Tokens (classic)

2. **Generate new token:**
   - Click "Generate new token"
   - Name: "Printify-MCP-CLI"
   - Select scopes: `repo` (all)
   - Click "Generate token"

3. **Copy the token** (shown only once!)

4. **Use in Git:**
   ```powershell
   git push -u origin main
   # When prompted for password, paste your token (not your GitHub password)
   ```

---

## 🔐 SSH Setup (Optional, More Secure)

If you prefer SSH:

1. **Check for existing keys:**
   ```powershell
   ls ~/.ssh/
   ```

2. **If not found, generate SSH key:**
   ```powershell
   ssh-keygen -t ed25519 -C "your-email@example.com"
   # Press Enter for all prompts to use defaults
   ```

3. **Add to SSH agent:**
   ```powershell
   # Start SSH agent
   Start-Service ssh-agent
   
   # Add key
   ssh-add $env:USERPROFILE\.ssh\id_ed25519
   ```

4. **Add to GitHub:**
   - Go to GitHub Settings → SSH and GPG keys
   - Click "New SSH key"
   - Paste contents of `~/.ssh/id_ed25519.pub`
   - Save

5. **Push with SSH:**
   ```powershell
   git remote add origin git@github.com:yourusername/printify-mcp.git
   git push -u origin main
   ```

---

## 🎯 Quick Commands (Copy-Paste)

### HTTPS (Easiest)
```powershell
git remote add origin https://github.com/yourusername/printify-mcp.git
git branch -M main
git push -u origin main
```

### SSH (Recommended)
```powershell
git remote add origin git@github.com:yourusername/printify-mcp.git
git branch -M main
git push -u origin main
```

**Replace `yourusername` with your GitHub username!**

---

## ✅ Verify Deployment

After pushing, check your GitHub repository:

```
✓ Files visible on GitHub
✓ README_GITHUB.md displays as main README
✓ All 18 files present
✓ .gitignore hiding unnecessary files
✓ LICENSE visible
✓ Documentation files in root
```

You should see:
```
📄 README_GITHUB.md          (Main README - describes the project)
📄 PRINTIFY_QUICKSTART.md    (Getting started with MCP)
📄 PRINTIFY_CLI_GUIDE.md     (CLI documentation)
📄 PRINTIFY_API_REFERENCE.md (API endpoint docs)
📄 LOCAL_AI_SETUP_GUIDE.md   (Ollama setup)
📄 LOCAL_AI_CLI_QUICKSTART.md (Local CLI setup)
📄 setup.py                   (Python package config)
📄 requirements-printify.txt  (Dependencies)
📄 LICENSE                    (MIT License)
📄 .gitignore                 (Git ignore rules)
🐍 mcp_server_printify.py    (MCP server - 18 tools)
🐍 printify_cli.py           (CLI tool)
🐍 local_ai_cli.py           (Optional local AI)
🔧 start_printify_mcp.ps1    (Launch script)
🔧 printify.bat              (Windows wrapper)
.env.example                  (Configuration template)
.env.printify.example         (Printify config)
.env.local_ai                 (Local AI config)
```

---

## 🐛 Troubleshooting

### "fatal: remote origin already exists"
```powershell
git remote remove origin
# Then run the add remote command again
```

### "Permission denied (publickey)" (SSH)
```powershell
# Check if SSH agent is running
ssh-add -l

# If not, start it
Start-Service ssh-agent

# Add your key
ssh-add $env:USERPROFILE\.ssh\id_ed25519

# Test SSH connection
ssh -T git@github.com
```

### "Authentication failed" (HTTPS)
```powershell
# Make sure you're using a personal access token, not your password
# Go to GitHub Settings → Developer settings → Personal access tokens
# Generate a new token if expired
```

### "rejected — branch is behind"
```powershell
# This shouldn't happen on a new repo, but if it does:
git pull origin main
git push -u origin main
```

---

## 📌 After Deployment

Now that your code is on GitHub, you can:

1. **Share the link** with others
2. **Open issues** for bug reports
3. **Accept pull requests** from contributors
4. **Release versions** with GitHub releases
5. **Set up CI/CD** with GitHub Actions
6. **Add badges** to your README

Example badge in README:
```markdown
![GitHub stars](https://img.shields.io/github/stars/yourusername/printify-mcp)
![GitHub license](https://img.shields.io/github/license/yourusername/printify-mcp)
```

---

## 🚀 Next Steps

1. **Deploy to GitHub** using the commands above
2. **Share your repo** with friends/colleagues
3. **Add to PyPI** (optional) for easier pip install
4. **Set up GitHub Actions** for automated testing
5. **Get feedback** from the community

---

## 📞 Need Help?

- **Git help:** `git help <command>`
- **GitHub help:** https://github.com/git-tips/tips
- **SSH troubleshooting:** https://docs.github.com/en/authentication/troubleshooting-ssh

---

**Your Printify MCP & CLI is ready to share with the world! 🚀**
