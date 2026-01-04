#!/bin/bash
echo "Creating Claude Code configuration..."

# Create .claude directory if it doesn't exist
mkdir -p ~/.claude

# Get the absolute path to the MCP server
MCP_SERVER_PATH="/Users/alibakhtiyari/IdeaProjects/johnverter_plugin/mcp-server"
PYTHON_PATH="$MCP_SERVER_PATH/venv/bin/python"

# Create the config file
cat > ~/.claude/config.json << JSONEOF
{
  "mcpServers": {
    "johnverter": {
      "command": "$PYTHON_PATH",
      "args": ["-m", "src.server"],
      "cwd": "$MCP_SERVER_PATH",
      "env": {
        "PYTHONPATH": "$MCP_SERVER_PATH"
      }
    }
  }
}
JSONEOF

echo "✅ Config file created at ~/.claude/config.json"
echo ""
echo "Config contents:"
cat ~/.claude/config.json
echo ""
echo "Validating JSON..."
if python -c "import json; json.load(open('$HOME/.claude/config.json'))" 2>/dev/null; then
    echo "✅ JSON is valid"
else
    echo "❌ JSON validation failed"
    exit 1
fi

echo ""
echo "============================================"
echo "  NEXT STEPS"
echo "============================================"
echo ""
echo "1. Restart Claude Code:"
echo "   - Quit completely (Cmd+Q)"
echo "   - Wait 5 seconds"
echo "   - Reopen Claude Code"
echo ""
echo "2. Verify tools are available:"
echo "   Ask Claude: 'List all available Johnverter tools'"
echo ""
echo "3. Test with a simple generation:"
echo "   Ask Claude: 'Generate a User DTO with id, name, email fields'"
echo ""
echo "============================================"
