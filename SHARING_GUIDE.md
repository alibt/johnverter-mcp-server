# Sharing Johnverter MCP Server with Your Team

## 📦 Option 1: Git Repository (Recommended)

### For You (Maintainer)

1. **Initialize Git Repository**
   ```bash
   cd /Users/alibakhtiyari/IdeaProjects/johnverter_plugin/mcp-server

   # Create .gitignore
   cat > .gitignore << 'EOF'
   # Python
   __pycache__/
   *.py[cod]
   *$py.class
   *.so
   .Python

   # Virtual Environment
   venv/
   env/
   ENV/

   # Testing
   .pytest_cache/
   .coverage
   htmlcov/
   *.egg-info/

   # IDE
   .idea/
   .vscode/
   *.swp
   *.swo
   .DS_Store

   # Build
   dist/
   build/

   # Test outputs
   test_*.txt
   diagnose.sh
   verify_mcp.sh
   create_config.sh
   EOF

   # Initialize git
   git init
   git add .
   git commit -m "Initial commit: Johnverter MCP Server"

   # Push to GitHub/GitLab
   git remote add origin https://github.com/yourusername/johnverter-mcp.git
   git push -u origin main
   ```

2. **Share the Repository URL with your team**

### For Teammates (Users)

1. **Clone the Repository**
   ```bash
   git clone https://github.com/yourusername/johnverter-mcp.git
   cd johnverter-mcp
   ```

2. **Install**
   ```bash
   # Create virtual environment
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate

   # Install dependencies
   pip install -e ".[dev]"
   ```

3. **Configure Claude Code**

   **macOS/Linux:**
   ```bash
   # Auto-configure (recommended)
   cat > ~/.claude/config.json << 'EOF'
   {
     "mcpServers": {
       "johnverter": {
         "command": "python",
         "args": ["-m", "src.server"],
         "cwd": "/absolute/path/to/johnverter-mcp",
         "env": {
           "PYTHONPATH": "/absolute/path/to/johnverter-mcp"
         }
       }
     }
   }
   EOF
   ```

   **Replace `/absolute/path/to/johnverter-mcp` with actual path!**

   To get the path:
   ```bash
   pwd  # Copy this output
   ```

4. **Verify Installation**
   ```bash
   python -c "from src.server import main; print('✅ Server works!')"
   ```

5. **Restart Claude Code** (Cmd+Q, then reopen)

---

## 📦 Option 2: Python Package (PyPI)

Make it installable via `pip install johnverter-mcp`

### Setup PyPI Package

1. **Update `pyproject.toml`**
   ```bash
   cd /Users/alibakhtiyari/IdeaProjects/johnverter_plugin/mcp-server

   # Already configured, just add these fields if missing:
   cat >> pyproject.toml << 'EOF'

   [project]
   name = "johnverter-mcp-server"
   version = "0.1.0"
   description = "MCP server for generating Flutter Clean Architecture code"
   readme = "README.md"
   requires-python = ">=3.10"
   authors = [
       {name = "Your Name", email = "your.email@example.com"}
   ]
   keywords = ["mcp", "flutter", "dart", "clean-architecture", "code-generation"]
   classifiers = [
       "Development Status :: 4 - Beta",
       "Programming Language :: Python :: 3",
       "License :: OSI Approved :: MIT License",
   ]

   [project.urls]
   Homepage = "https://github.com/yourusername/johnverter-mcp"
   Repository = "https://github.com/yourusername/johnverter-mcp"

   [project.scripts]
   johnverter-mcp = "src.server:run"
   EOF
   ```

2. **Build and Publish**
   ```bash
   # Install build tools
   pip install build twine

   # Build package
   python -m build

   # Upload to PyPI (need PyPI account)
   python -m twine upload dist/*
   ```

### For Teammates

1. **Install from PyPI**
   ```bash
   pip install johnverter-mcp-server
   ```

2. **Configure Claude Code**
   ```json
   {
     "mcpServers": {
       "johnverter": {
         "command": "johnverter-mcp",
         "args": []
       }
     }
   }
   ```

3. **Restart Claude Code**

---

## 🐳 Option 3: Docker Container

Package as a Docker container for consistent environment.

### Create Dockerfile

```bash
cd /Users/alibakhtiyari/IdeaProjects/johnverter_plugin/mcp-server

cat > Dockerfile << 'EOF'
FROM python:3.11-slim

WORKDIR /app

# Copy project files
COPY pyproject.toml .
COPY src/ src/
COPY tests/ tests/

# Install dependencies
RUN pip install --no-cache-dir -e ".[dev]"

# Run server
CMD ["python", "-m", "src.server"]
EOF

# Build image
docker build -t johnverter-mcp:latest .

# Save image to file
docker save johnverter-mcp:latest | gzip > johnverter-mcp.tar.gz
```

### For Teammates

```bash
# Load image
docker load < johnverter-mcp.tar.gz

# Run container
docker run -i johnverter-mcp:latest
```

**Note:** MCP over stdio doesn't work well with Docker. Better to use Git or PyPI.

---

## 📁 Option 4: Zip Archive (Simple but Manual)

For teams without Git access.

### Create Distribution Package

```bash
cd /Users/alibakhtiyari/IdeaProjects/johnverter_plugin/mcp-server

# Create distribution directory
mkdir -p dist-package

# Copy necessary files
cp -r src dist-package/
cp -r tests dist-package/
cp pyproject.toml dist-package/
cp README.md dist-package/
cp MCP_OVERVIEW.md dist-package/
cp CONFIGURATION.md dist-package/

# Create setup script
cat > dist-package/setup.sh << 'EOF'
#!/bin/bash
echo "Setting up Johnverter MCP Server..."

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -e ".[dev]"

echo "✅ Installation complete!"
echo ""
echo "Next steps:"
echo "1. Update ~/.claude/config.json with this directory path"
echo "2. Restart Claude Code"
EOF

chmod +x dist-package/setup.sh

# Create zip
zip -r johnverter-mcp-v0.1.0.zip dist-package/

echo "✅ Package created: johnverter-mcp-v0.1.0.zip"
```

### For Teammates

```bash
# Extract
unzip johnverter-mcp-v0.1.0.zip
cd dist-package

# Run setup
./setup.sh

# Configure Claude Code (manual step)
# Edit ~/.claude/config.json
```

---

## 🌐 Option 5: Private Package Repository

For organizations with internal infrastructure.

### Using GitHub Packages

1. **Create GitHub Personal Access Token**
   - Go to GitHub → Settings → Developer settings → Personal access tokens
   - Create token with `write:packages` permission

2. **Configure `.pypirc`**
   ```bash
   cat > ~/.pypirc << 'EOF'
   [distutils]
   index-servers =
       github

   [github]
   repository: https://upload.github.com/<USERNAME>/<REPO>/
   username: <USERNAME>
   password: <GITHUB_TOKEN>
   EOF
   ```

3. **Publish**
   ```bash
   python -m build
   twine upload --repository github dist/*
   ```

### For Teammates

```bash
# Install from GitHub Packages
pip install --extra-index-url https://USERNAME:TOKEN@github.com/USERNAME/REPO johnverter-mcp-server
```

---

## 📋 Comparison: Which Option to Choose?

| Method | Ease of Setup | Ease of Updates | Team Size | Best For |
|--------|--------------|-----------------|-----------|----------|
| **Git Repository** | ⭐⭐⭐⭐⭐ Easy | ⭐⭐⭐⭐⭐ `git pull` | Any | **Most teams** |
| **PyPI Package** | ⭐⭐⭐ Moderate | ⭐⭐⭐⭐⭐ `pip install -U` | Large | Public sharing |
| **Docker** | ⭐⭐ Complex | ⭐⭐⭐ New image | Any | Complex deps |
| **Zip Archive** | ⭐⭐⭐⭐ Simple | ⭐ Manual download | Small | No Git access |
| **Private Repo** | ⭐⭐ Complex | ⭐⭐⭐⭐⭐ `pip install -U` | Enterprise | Organizations |

---

## 🎯 Recommended Approach for Most Teams

### Step-by-Step: Share via Git

1. **You (Maintainer)**
   ```bash
   cd /Users/alibakhtiyari/IdeaProjects/johnverter_plugin/mcp-server

   # Create .gitignore (see above)
   git init
   git add .
   git commit -m "feat: Initial Johnverter MCP Server"

   # Push to GitHub (or GitLab, Bitbucket)
   git remote add origin https://github.com/yourusername/johnverter-mcp.git
   git push -u origin main

   # Share URL with team
   echo "Share this: https://github.com/yourusername/johnverter-mcp"
   ```

2. **Teammates**
   ```bash
   # Clone
   git clone https://github.com/yourusername/johnverter-mcp.git
   cd johnverter-mcp

   # Install
   python -m venv venv
   source venv/bin/activate
   pip install -e ".[dev]"

   # Get absolute path
   pwd  # Copy this!

   # Configure Claude Code
   # Edit ~/.claude/config.json and add:
   {
     "mcpServers": {
       "johnverter": {
         "command": "python",
         "args": ["-m", "src.server"],
         "cwd": "PASTE_PATH_FROM_PWD_HERE"
       }
     }
   }

   # Restart Claude Code
   ```

3. **Future Updates**
   ```bash
   # You push updates
   git add .
   git commit -m "feat: Add new feature"
   git push

   # Teammates pull updates
   git pull
   pip install -e ".[dev]"  # Update dependencies if changed
   # Restart Claude Code
   ```

---

## 🔐 Security Considerations

### If Sharing Publicly (GitHub Public Repo, PyPI)

✅ **Safe to share:**
- Generator code (already open source from Kotlin plugin)
- Tool definitions and schemas
- Tests and documentation

❌ **Don't share:**
- API keys or secrets
- Company-specific configurations
- Proprietary business logic

### If Sharing Internally (Private Repo)

- Use private GitHub/GitLab repositories
- Set up access controls
- Use SSH keys for authentication

---

## 📚 Team Onboarding Checklist

Create this file for your teammates:

```markdown
# Johnverter MCP Setup - Quick Start

## Prerequisites
- Python 3.10 or higher
- Claude Code installed
- Git (for cloning)

## Installation (5 minutes)

1. Clone repository:
   \`\`\`bash
   git clone https://github.com/yourteam/johnverter-mcp.git
   cd johnverter-mcp
   \`\`\`

2. Install:
   \`\`\`bash
   python -m venv venv
   source venv/bin/activate
   pip install -e ".[dev]"
   \`\`\`

3. Get path:
   \`\`\`bash
   pwd  # Copy output
   \`\`\`

4. Configure Claude Code at `~/.claude/config.json`:
   \`\`\`json
   {
     "mcpServers": {
       "johnverter": {
         "command": "python",
         "args": ["-m", "src.server"],
         "cwd": "/paste/path/from/pwd/here"
       }
     }
   }
   \`\`\`

5. Restart Claude Code (Cmd+Q then reopen)

6. Test: Ask Claude "List Johnverter tools"

## Troubleshooting
- Run: `python -c "from src.server import main; print('OK')"`
- Check: `cat ~/.claude/config.json`
- Verify: Path in config matches `pwd` output
```

---

## 🚀 Next Steps

1. **Choose your sharing method** (Git recommended)
2. **Follow the setup steps** for that method
3. **Share documentation** (CONFIGURATION.md, this guide)
4. **Set up team onboarding** process
5. **Consider creating a Slack/Teams channel** for support

Would you like me to help you set up any specific sharing method?