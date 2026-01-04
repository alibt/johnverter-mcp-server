#!/bin/bash
echo "============================================"
echo "  Johnverter MCP Server Verification"
echo "============================================"
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Test counter
PASS=0
FAIL=0

# Test 1: Python version
echo "1. Checking Python version..."
PYTHON_VERSION=$(python --version 2>&1)
if [[ $PYTHON_VERSION == *"3.1"* ]] || [[ $PYTHON_VERSION == *"3.13"* ]]; then
    echo -e "${GREEN}✅ PASS${NC}: $PYTHON_VERSION"
    ((PASS++))
else
    echo -e "${RED}❌ FAIL${NC}: $PYTHON_VERSION (need Python 3.10+)"
    ((FAIL++))
fi
echo ""

# Test 2: Python from venv
echo "2. Checking Python is from virtual environment..."
PYTHON_PATH=$(which python)
if [[ $PYTHON_PATH == *"venv/bin/python"* ]]; then
    echo -e "${GREEN}✅ PASS${NC}: Using venv Python"
    echo "   Path: $PYTHON_PATH"
    ((PASS++))
else
    echo -e "${RED}❌ FAIL${NC}: Not using venv Python"
    echo "   Path: $PYTHON_PATH"
    ((FAIL++))
fi
echo ""

# Test 3: MCP package installed
echo "3. Checking MCP package..."
if pip show mcp > /dev/null 2>&1; then
    MCP_VERSION=$(pip show mcp | grep Version | cut -d' ' -f2)
    echo -e "${GREEN}✅ PASS${NC}: MCP $MCP_VERSION installed"
    ((PASS++))
else
    echo -e "${RED}❌ FAIL${NC}: MCP package not installed"
    ((FAIL++))
fi
echo ""

# Test 4: Pydantic package installed
echo "4. Checking Pydantic package..."
if pip show pydantic > /dev/null 2>&1; then
    PYDANTIC_VERSION=$(pip show pydantic | grep Version | cut -d' ' -f2)
    echo -e "${GREEN}✅ PASS${NC}: Pydantic $PYDANTIC_VERSION installed"
    ((PASS++))
else
    echo -e "${RED}❌ FAIL${NC}: Pydantic package not installed"
    ((FAIL++))
fi
echo ""

# Test 5: Server module imports
echo "5. Checking server module imports..."
if python -c "from src.server import main" 2>/dev/null; then
    echo -e "${GREEN}✅ PASS${NC}: Server module imports successfully"
    ((PASS++))
else
    echo -e "${RED}❌ FAIL${NC}: Server module has import errors"
    python -c "from src.server import main" 2>&1 | head -5
    ((FAIL++))
fi
echo ""

# Test 6: Tool definitions load
echo "6. Checking tool definitions..."
if python -c "from src.tools.tool_definitions import ALL_TOOLS; print(f'{len(ALL_TOOLS)} tools defined')" 2>/dev/null; then
    TOOL_COUNT=$(python -c "from src.tools.tool_definitions import ALL_TOOLS; print(len(ALL_TOOLS))")
    echo -e "${GREEN}✅ PASS${NC}: $TOOL_COUNT tools defined"
    ((PASS++))
else
    echo -e "${RED}❌ FAIL${NC}: Tool definitions have errors"
    ((FAIL++))
fi
echo ""

# Test 7: Tool handlers load
echo "7. Checking tool handlers..."
if python -c "from src.tools.tool_handlers import TOOL_HANDLERS; print(f'{len(TOOL_HANDLERS)} handlers defined')" 2>/dev/null; then
    HANDLER_COUNT=$(python -c "from src.tools.tool_handlers import TOOL_HANDLERS; print(len(TOOL_HANDLERS))")
    echo -e "${GREEN}✅ PASS${NC}: $HANDLER_COUNT handlers defined"
    ((PASS++))
else
    echo -e "${RED}❌ FAIL${NC}: Tool handlers have errors"
    ((FAIL++))
fi
echo ""

# Test 8: Config file exists
echo "8. Checking Claude Code config file..."
if [ -f ~/.claude/config.json ]; then
    echo -e "${GREEN}✅ PASS${NC}: Config file exists"
    ((PASS++))
else
    echo -e "${RED}❌ FAIL${NC}: Config file not found at ~/.claude/config.json"
    ((FAIL++))
fi
echo ""

# Test 9: Config file is valid JSON
echo "9. Checking config file JSON validity..."
if [ -f ~/.claude/config.json ]; then
    if python -c "import json; json.load(open('/Users/alibakhtiyari/.claude/config.json'))" 2>/dev/null; then
        echo -e "${GREEN}✅ PASS${NC}: Config file is valid JSON"
        ((PASS++))
    else
        echo -e "${RED}❌ FAIL${NC}: Config file has invalid JSON"
        ((FAIL++))
    fi
else
    echo -e "${RED}❌ SKIP${NC}: Config file doesn't exist"
    ((FAIL++))
fi
echo ""

# Test 10: Config has johnverter entry
echo "10. Checking config has johnverter server..."
if [ -f ~/.claude/config.json ]; then
    if grep -q "johnverter" ~/.claude/config.json; then
        echo -e "${GREEN}✅ PASS${NC}: Johnverter server configured"
        ((PASS++))
    else
        echo -e "${RED}❌ FAIL${NC}: Johnverter not found in config"
        ((FAIL++))
    fi
else
    echo -e "${RED}❌ SKIP${NC}: Config file doesn't exist"
    ((FAIL++))
fi
echo ""

# Summary
echo "============================================"
echo "  SUMMARY"
echo "============================================"
echo -e "Passed: ${GREEN}$PASS${NC}/10"
echo -e "Failed: ${RED}$FAIL${NC}/10"
echo ""

if [ $FAIL -eq 0 ]; then
    echo -e "${GREEN}🎉 ALL CHECKS PASSED!${NC}"
    echo ""
    echo "Next steps:"
    echo "1. Restart Claude Code completely (Cmd+Q, then reopen)"
    echo "2. Ask Claude: 'List all available Johnverter tools'"
    echo "3. You should see 14 tools starting with 'johnverter_generate_*'"
else
    echo -e "${RED}❌ SOME CHECKS FAILED${NC}"
    echo ""
    echo "Please fix the failed checks above before proceeding."
    if [ ! -f ~/.claude/config.json ]; then
        echo ""
        echo "To create the config file, run:"
        echo "  ./create_config.sh"
    fi
fi
echo ""
