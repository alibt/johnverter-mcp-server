# Johnverter MCP Server Configuration Guide

## Quick Start

### 1. Install Dependencies

```bash
cd /Users/alibakhtiyari/IdeaProjects/johnverter_plugin/mcp-server

# Create virtual environment (if not already created)
python -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install the package
pip install -e ".[dev]"
```

### 2. Configure Claude Code

Add this to your Claude Code MCP settings:

**Location**: `~/.claude/config.json` or Claude Code settings

```json
{
  "mcpServers": {
    "johnverter": {
      "command": "python",
      "args": [
        "-m",
        "src.server"
      ],
      "cwd": "/Users/alibakhtiyari/IdeaProjects/johnverter_plugin/mcp-server",
      "env": {
        "PYTHONPATH": "/Users/alibakhtiyari/IdeaProjects/johnverter_plugin/mcp-server"
      }
    }
  }
}
```

### 3. Restart Claude Code

After adding the configuration, restart Claude Code to load the Johnverter MCP server.

### 4. Verify Installation

Ask Claude:
> "List available Johnverter tools"

Claude should see 14 tools:
- `johnverter_generate_dto`
- `johnverter_generate_entity`
- `johnverter_generate_mapper`
- `johnverter_generate_request_dto`
- `johnverter_generate_request_entity`
- `johnverter_generate_request_mapper`
- `johnverter_generate_service`
- `johnverter_generate_service_impl`
- `johnverter_generate_remote_data_source`
- `johnverter_generate_remote_data_source_impl`
- `johnverter_generate_repository`
- `johnverter_generate_repository_impl`
- `johnverter_generate_use_case`
- `johnverter_generate_complete_stack`

---

## Usage Examples

### Example 1: Generate DTO from JSON

**Prompt to Claude**:
> "Generate a Dart DTO for a User with fields: id (int), name (string), email (string)"

**Claude will call**:
```json
{
  "tool": "johnverter_generate_dto",
  "arguments": {
    "class_name": "User",
    "json_data": "{\"id\": 1, \"name\": \"John\", \"email\": \"john@example.com\"}",
    "consider_final_fields": true,
    "consider_nullable": true,
    "include_from_json": true,
    "res_prefix": true
  }
}
```

**Result**: UserResDto class with fromJson method

---

### Example 2: Generate Complete Service Stack

**Prompt to Claude**:
> "Generate a complete service for getting user data from GET /api/users/{id}. The response has id, name, email, and profile (which contains bio and avatar fields)"

**Claude will call**:
```json
{
  "tool": "johnverter_generate_complete_stack",
  "arguments": {
    "service_class_name": "User",
    "request_name": "getUser",
    "url": "/api/users/{id}",
    "http_method": "get",
    "request_body": "{\"id\": 1}",
    "response_json": "{\"id\": 1, \"name\": \"John\", \"email\": \"john@example.com\", \"profile\": {\"bio\": \"Developer\", \"avatar\": \"https://example.com/avatar.jpg\"}}",
    "request_type": "request",
    "path_params": "{\"id\": 1}"
  }
}
```

**Result**: Complete 7-layer architecture with:
- Response DTO, Entity, Mapper
- Request DTO, Entity, Mapper
- Service abstract and implementation
- RemoteDataSource abstract and implementation
- Repository abstract and implementation
- UseCase

---

### Example 3: Generate Request DTO with Multiple Parameter Types

**Prompt to Claude**:
> "Create a request DTO for creating a user with name and email in the body, a 'notify' query parameter, and a 'teamId' path parameter"

**Claude will call**:
```json
{
  "tool": "johnverter_generate_request_dto",
  "arguments": {
    "class_name": "CreateUser",
    "body_params_map": "{\"name\": \"John\", \"email\": \"john@example.com\"}",
    "query_params_map": "{\"notify\": true}",
    "path_params_map": "{\"teamId\": 1}",
    "req_prefix": true
  }
}
```

**Result**: CreateUserReqDto extending BaseReqDto with override methods for all parameter types

---

## Troubleshooting

### Server Not Starting

**Check Python Path**:
```bash
which python
# Should point to venv/bin/python
```

**Check Dependencies**:
```bash
pip list | grep mcp
# Should show: mcp>=0.1.0
```

**Check Module Import**:
```bash
python -c "from src.server import main; print('OK')"
# Should print: OK
```

### Tools Not Appearing

**Check Server Logs**:
Look for errors in Claude Code's MCP server logs

**Verify Configuration**:
```bash
cat ~/.claude/config.json | grep johnverter
# Should show your configuration
```

**Test Tool Listing**:
```bash
# Run server in test mode
python -m src.server
# Server should start without errors
```

### Generated Code Has Errors

**Check Input JSON**:
- Ensure JSON is valid (use `jq` or online validator)
- Wrap JSON strings in double quotes
- Escape special characters

**Check Parameters**:
- Required fields must be provided
- Enum values must match exactly
- Boolean flags should be true/false (not strings)

### Import Errors

**If you see `ModuleNotFoundError`**:
```bash
# Ensure you're in the virtual environment
source venv/bin/activate

# Reinstall package
pip install -e ".[dev]"

# Verify installation
pip show johnverter-mcp-server
```

---

## Advanced Configuration

### Custom Python Path

If you're using a different Python installation:

```json
{
  "mcpServers": {
    "johnverter": {
      "command": "/path/to/your/python",
      "args": ["-m", "src.server"],
      "cwd": "/Users/alibakhtiyari/IdeaProjects/johnverter_plugin/mcp-server"
    }
  }
}
```

### Enable Debug Logging

Set environment variable in configuration:

```json
{
  "mcpServers": {
    "johnverter": {
      "command": "python",
      "args": ["-m", "src.server"],
      "cwd": "/Users/alibakhtiyari/IdeaProjects/johnverter_plugin/mcp-server",
      "env": {
        "PYTHONPATH": "/Users/alibakhtiyari/IdeaProjects/johnverter_plugin/mcp-server",
        "LOG_LEVEL": "DEBUG"
      }
    }
  }
}
```

### Multiple MCP Servers

You can run Johnverter alongside other MCP servers:

```json
{
  "mcpServers": {
    "johnverter": {
      "command": "python",
      "args": ["-m", "src.server"],
      "cwd": "/Users/alibakhtiyari/IdeaProjects/johnverter_plugin/mcp-server"
    },
    "other-server": {
      "command": "node",
      "args": ["index.js"],
      "cwd": "/path/to/other-server"
    }
  }
}
```

---

## Testing the Server

### Manual Test (Without Claude)

```bash
# Activate virtual environment
source venv/bin/activate

# Run test script
python -c "
from src.tools.tool_handlers import handle_generate_dto
import json

result = handle_generate_dto({
    'class_name': 'User',
    'json_data': json.dumps({'id': 1, 'name': 'John'}),
    'consider_final_fields': True,
    'consider_nullable': True,
    'include_from_json': True,
    'res_prefix': True
})

print(result)
"
```

### Run All Tests

```bash
# Run pytest
pytest tests/ -v

# With coverage
pytest --cov=src --cov-report=term-missing
```

---

## Performance Notes

- **Cold Start**: First tool call may take ~1-2 seconds (Python startup)
- **Subsequent Calls**: ~100-500ms per generation
- **Complete Stack**: ~1-2 seconds (generates 11+ classes)
- **Memory Usage**: ~50MB typical, ~100MB for complex nested JSON

---

## Support

For issues or questions:
1. Check test files in `tests/` for usage examples
2. Read `MCP_OVERVIEW.md` for protocol details
3. Check documentation in `docs/core/` for generator details
4. Review test outputs in `test_output.txt`

---

## Next Steps

After configuration:
1. Ask Claude to generate a simple DTO to test
2. Try generating a complete service stack
3. Use generated code in your Flutter project
4. Customize parameters (final fields, nullable, etc.)
5. Integrate with your existing architecture
