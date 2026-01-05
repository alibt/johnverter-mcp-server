# Johnverter MCP Server - Setup Summary

This document explains how the Johnverter MCP server works and what we did to set it up.

---

## 🏗️ Architecture Overview

### The Complete Flow

```
┌─────────────────────────────────────────────────────────────┐
│                     User's Machine                          │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Terminal: claude                                    │  │
│  └────────────────┬─────────────────────────────────────┘  │
│                   │                                         │
│                   ▼                                         │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Claude Code CLI                                     │  │
│  │  • Reads ~/.claude.json                              │  │
│  │  • Finds "johnverter" MCP server config              │  │
│  └────────────────┬─────────────────────────────────────┘  │
│                   │                                         │
│                   ▼                                         │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Starts: run-server.sh                               │  │
│  │  #!/bin/bash                                         │  │
│  │  cd "/path/to/johnverter-mcp-server"                 │  │
│  │  exec "./venv/bin/python" -m src.server              │  │
│  └────────────────┬─────────────────────────────────────┘  │
│                   │                                         │
│                   ▼                                         │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Python Process: src/server.py                       │  │
│  │  • Loads tool_definitions.py (14 tools)              │  │
│  │  • Loads tool_handlers.py (implementation)           │  │
│  │  • Starts stdio_server() (stdin/stdout)              │  │
│  │  • Waits for MCP requests                            │  │
│  └────────────────┬─────────────────────────────────────┘  │
│                   │                                         │
│         ┌─────────┴─────────┐                              │
│         ▼                   ▼                              │
│  ┌─────────────┐     ┌─────────────┐                      │
│  │ Tool Calls  │ ... │ Tool Calls  │                      │
│  │ (via stdio) │     │ (via stdio) │                      │
│  └─────────────┘     └─────────────┘                      │
│         │                   │                              │
│         ▼                   ▼                              │
│  ┌─────────────────────────────────┐                      │
│  │  Code Generators                │                      │
│  │  • response_generator.py        │                      │
│  │  • request_generator.py         │                      │
│  │  • service_generator.py         │                      │
│  └─────────────┬───────────────────┘                      │
│                │                                            │
│                ▼                                            │
│       Generated Dart Code                                  │
│       (returned via stdio)                                 │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔍 Key Concepts

### 1. **MCP (Model Context Protocol)**

MCP is a standard protocol that allows Claude to use external tools. Think of it as a plugin system.

**Two types:**
- **Stdio servers** (your Johnverter): Started automatically by Claude Code
- **HTTP servers** (like Figma): You start separately, Claude connects to them

### 2. **Stdio Transport**

Your server uses **stdio** (standard input/output) for communication:

```python
# In src/server.py
async with stdio_server() as (read_stream, write_stream):
    await app.run(read_stream, write_stream, ...)
```

This means:
- ✅ Claude Code starts the server as a child process
- ✅ Communicates via pipes (stdin/stdout)
- ✅ No network ports needed
- ✅ Simple and secure

### 3. **Server Registration**

The server is registered in `~/.claude.json`:

```json
{
  "mcpServers": {
    "johnverter": {
      "type": "stdio",
      "command": "/path/to/run-server.sh",
      "args": [],
      "env": {}
    }
  }
}
```

**Important:** This is added via CLI command, not manually edited!

---

## 📝 What We Did (Step by Step)

### Problem #1: Wrong Configuration Location ❌

**What we tried:**
```bash
# Created config in wrong location
echo '{...}' > ~/.claude/config.json  # WRONG!
```

**Why it failed:**
- Claude Code reads `~/.claude.json` (no "config" in the name)
- Not `~/.claude/config.json`

### Problem #2: Missing Python Command ❌

**What we tried:**
```json
{
  "command": "python",  // WRONG! No "python" command in PATH
  "args": ["-m", "src.server"]
}
```

**Why it failed:**
- Your system has `python3`, not `python`
- Command not found error

### Problem #3: Module Import Errors ❌

**What we tried:**
```json
{
  "command": "/path/to/python",
  "args": ["-m", "src.server"]  // WRONG! Can't find src module
}
```

**Why it failed:**
- When running from a different directory (e.g., `~/Desktop`)
- Python can't find the `src` module
- Needed to be in the project directory

### ✅ The Solution

**1. Created a wrapper script** (`run-server.sh`):
```bash
#!/bin/bash
cd "/path/to/johnverter-mcp-server"  # Change to project dir
exec "./venv/bin/python" -m src.server  # Run from there
```

**2. Registered via CLI**:
```bash
claude mcp add --scope user --transport stdio johnverter -- /path/to/run-server.sh
```

**3. Result:**
- ✅ Server starts in correct directory
- ✅ Python can find `src` module
- ✅ Works from any directory
- ✅ Available in all projects (user scope)

---

## 🎯 Installation for Teammates

### For Your Teammates

They just need to run:

```bash
git clone <repo-url>
cd johnverter-mcp-server
python3 install.py
```

The `install.py` script will:
1. ✅ Check Python 3.10+
2. ✅ Check Claude Code CLI
3. ✅ Create virtual environment
4. ✅ Install dependencies
5. ✅ Create `run-server.sh`
6. ✅ Register with Claude Code
7. ✅ Verify installation

**Time:** 3-5 minutes
**Difficulty:** Easy
**Required:** Python 3.10+, Claude Code CLI

### What Gets Installed

```
johnverter-mcp-server/
├── venv/                    # Python virtual environment
│   └── bin/python           # Python with all dependencies
├── src/
│   ├── server.py            # MCP server entry point
│   ├── tools/
│   │   ├── tool_definitions.py  # 14 tool schemas
│   │   └── tool_handlers.py     # Tool implementations
│   └── generators/          # Code generation logic
├── run-server.sh            # Wrapper script (auto-created)
└── install.py               # Installation script
```

### Where It's Registered

```bash
# User scope (all projects)
~/.claude.json
{
  "mcpServers": {
    "johnverter": {
      "type": "stdio",
      "command": "/path/to/run-server.sh",
      ...
    }
  }
}
```

---

## 🔧 How It Works at Runtime

### When you start Claude Code:

1. **Claude Code starts**
   ```bash
   $ claude
   ```

2. **Reads config**
   - Reads `~/.claude.json`
   - Finds `johnverter` MCP server

3. **Starts the server**
   - Runs `run-server.sh`
   - Server changes to project directory
   - Runs `python -m src.server`

4. **Server initializes**
   ```python
   # In src/server.py
   @app.list_tools()
   async def list_tools() -> list[Tool]:
       return ALL_TOOLS  # Returns 14 tools
   ```

5. **Claude sees tools**
   - 14 Johnverter tools become available
   - You can now use them in conversation

6. **You ask Claude**
   ```
   Generate a User DTO with id, name, email
   ```

7. **Claude calls tool**
   ```json
   {
     "tool": "johnverter_generate_dto",
     "arguments": {
       "class_name": "User",
       "json_data": "{\"id\": 1, \"name\": \"John\", \"email\": \"john@example.com\"}",
       ...
     }
   }
   ```

8. **Server generates code**
   ```python
   # In tool_handlers.py
   def handle_generate_dto(arguments):
       # Call response_generator.py
       return generated_dart_code
   ```

9. **Claude receives code**
   - Gets the generated Dart code
   - Shows it to you

### Communication Flow

```
Claude Code ←→ [stdin/stdout] ←→ MCP Server
   (CLI)                         (Python)
```

All communication happens via:
- **stdin**: Claude sends requests
- **stdout**: Server sends responses

No network, no HTTP, just pipes! 🚀

---

## 📊 Verification Commands

### Check server is registered:
```bash
claude mcp list
# Should show: johnverter: /path/to/run-server.sh - ✓ Connected
```

### Get server details:
```bash
claude mcp get johnverter
# Shows: Scope, Status, Command, Environment
```

### Test manually (from project dir):
```bash
cd /path/to/johnverter-mcp-server
./run-server.sh
# Should start and show: "Starting Johnverter MCP Server..."
# Press Ctrl+C to stop
```

### Test from any directory:
```bash
cd ~
./run-server.sh  # Should still work!
```

---

## 🎓 Key Learnings

### ✅ Do's

1. **Use the CLI command** to register MCP servers
   ```bash
   claude mcp add --scope user --transport stdio <name> -- <command>
   ```

2. **Use wrapper scripts** when you need to set working directory
   ```bash
   #!/bin/bash
   cd /project/dir
   exec python -m my.module
   ```

3. **Use user scope** for global availability
   ```bash
   --scope user  # Works everywhere
   ```

4. **Test from different directories** to ensure it works everywhere

### ❌ Don'ts

1. **Don't manually edit** `~/.claude.json` (use CLI)

2. **Don't use** `~/.claude/config.json` (wrong file!)

3. **Don't use** relative paths or `cwd` parameter (unreliable)

4. **Don't assume** Python module imports work from any directory

---

## 📚 Files Created

### For You (Development)
- `run-server.sh` - Wrapper script
- `~/.claude.json` - Server registration (via CLI)

### For Teammates (Distribution)
- `install.py` - Automated installation script
- `INSTALL_GUIDE.md` - Step-by-step guide for teammates
- `SETUP_SUMMARY.md` - This file (technical overview)

---

## 🚀 Next Steps

### For You
- ✅ Server is working
- ✅ Available from any directory
- ✅ Ready to use in Claude Code

### For Your Team
1. Share the repository
2. Point them to `INSTALL_GUIDE.md`
3. They run: `python3 install.py`
4. Done! 🎉

---

## 🆘 Troubleshooting Reference

| Problem | Solution |
|---------|----------|
| Server not found | Run `claude mcp list` to check |
| Not connected | Check `claude mcp get johnverter` |
| Module not found | Ensure `run-server.sh` changes to project dir |
| Python not found | Use full path in `run-server.sh` |
| Works in project, not elsewhere | Missing wrapper script or wrong scope |
| Tools don't appear | Start a NEW conversation |

---

**Created:** 2026-01-05
**Version:** 1.0
**Status:** ✅ Working
