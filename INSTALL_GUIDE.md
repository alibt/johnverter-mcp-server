# Johnverter MCP Server - Installation Guide for Teammates

This guide will help you set up the Johnverter MCP server on your machine in under 5 minutes.

## 🎯 What You'll Get

After installation, you'll be able to use Claude Code to generate Flutter Clean Architecture code:
- **14 code generation tools** available directly in Claude
- Generate DTOs, Entities, Mappers, Services, Repositories, and Use Cases
- Works from **any directory** on your machine

## 📋 Prerequisites

Before you begin, make sure you have:

1. **Python 3.10 or higher**
   ```bash
   python3 --version  # Should show 3.10 or higher
   ```

2. **Claude Code CLI installed**
   ```bash
   claude --version  # Should show version number
   ```
   If not installed: https://claude.com/download

3. **Git** (to clone the repository)

## 🚀 Quick Installation (5 minutes)

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd johnverter-mcp-server
```

### Step 2: Run the Installation Script

```bash
python3 install.py
```

That's it! The script will:
- ✅ Check your Python version
- ✅ Verify Claude Code CLI is installed
- ✅ Create a virtual environment
- ✅ Install all dependencies
- ✅ Create the server wrapper script
- ✅ Register the MCP server with Claude Code
- ✅ Verify the installation

**Installation takes ~2-3 minutes** depending on your internet speed.

### Step 3: Test It

1. **Start Claude Code** (from any directory):
   ```bash
   claude
   ```

2. **In the conversation, ask**:
   ```
   What Johnverter tools are available?
   ```

3. **You should see 14 tools listed**, including:
   - `johnverter_generate_dto`
   - `johnverter_generate_entity`
   - `johnverter_generate_mapper`
   - `johnverter_generate_complete_stack`
   - And 10 more...

4. **Try generating code**:
   ```
   Generate a User DTO with fields: id (int), name (string), email (string)
   ```

If Claude calls the `johnverter_generate_dto` tool and shows you Dart code, **you're all set!** 🎉

## 🔧 Installation Options

### User Scope (Default - Recommended)

Installs for **all your projects**:
```bash
python3 install.py --scope user
```

### Local Scope

Installs **only for this project**:
```bash
python3 install.py --scope local
```

## 📊 Verify Installation

Check if the server is registered:
```bash
claude mcp list
```

You should see:
```
johnverter: /path/to/run-server.sh - ✓ Connected
```

Get detailed info:
```bash
claude mcp get johnverter
```

## 🐛 Troubleshooting

### "Claude Code CLI not found"

Install Claude Code from: https://claude.com/download

### "Python version too old"

Upgrade Python to 3.10 or higher:
```bash
# macOS (using Homebrew)
brew install python@3.11

# Linux (Ubuntu/Debian)
sudo apt update
sudo apt install python3.11
```

### "Server not connected"

1. Check the server status:
   ```bash
   claude mcp get johnverter
   ```

2. If it shows an error, try reinstalling:
   ```bash
   python3 install.py
   ```

3. Restart Claude Code and try again

### "Tools not appearing in Claude"

1. Make sure you're in a **new conversation** (MCP servers load at conversation start)
2. Close Claude Code completely and reopen it
3. Check server status: `claude mcp get johnverter`

## 🔄 Updating the Server

When there's a new version:

```bash
# Pull the latest changes
git pull

# Reinstall
python3 install.py
```

## ❌ Uninstalling

To remove the Johnverter MCP server:

```bash
# Remove from user scope
claude mcp remove johnverter -s user

# Remove from local scope
claude mcp remove johnverter -s local

# Optionally, delete the virtual environment
rm -rf venv
```

## 🎓 How It Works

```
You type in Claude Code
        ↓
Claude sees Johnverter tools
        ↓
Claude calls johnverter_generate_dto
        ↓
MCP Server generates Dart code
        ↓
Claude shows you the code
```

The MCP server runs in the background automatically. You never need to start it manually!

## 📚 Learn More

- **[README.md](./README.md)** - Full project documentation
- **[CONFIGURATION.md](./CONFIGURATION.md)** - Advanced configuration
- **[MCP_OVERVIEW.md](./MCP_OVERVIEW.md)** - How MCP protocol works
- **[SHARING_GUIDE.md](./SHARING_GUIDE.md)** - Share with your team

## 💡 Example Usage

### Generate a Simple DTO
```
Generate a Product DTO with: id (int), name (string), price (double), inStock (bool)
```

### Generate a Complete Service
```
Generate a complete service for GET /api/products/{id}
Response: id, name, price, description, category (name, slug)
```

### Generate Request DTO
```
Create a request DTO for creating a product with:
- name and description in body
- categoryId in path
- notify=true in query params
```

## ❓ Need Help?

- Check the troubleshooting section above
- Read the documentation in `docs/` directory
- Ask your team lead
- Open an issue in the project repository

---

**Installation time**: ~3-5 minutes
**Difficulty**: Easy
**Required knowledge**: Basic terminal usage
