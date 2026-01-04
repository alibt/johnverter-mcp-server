# MCP (Model Context Protocol) Overview

## What is MCP?

**Model Context Protocol (MCP)** is an open protocol that standardizes how AI applications (like Claude) interact with external tools and data sources. Think of it as a "USB port for AI" - a universal way to plug different capabilities into AI assistants.

## Key Concepts

### 1. **Server** (What We're Building)
- A program that **provides tools** to AI assistants
- Runs as a separate process
- Communicates with Claude Code via JSON-RPC over stdio (standard input/output)
- Our server will provide code generation tools (DTOs, Entities, Services, etc.)

### 2. **Client** (Claude Code)
- The AI assistant that **uses** the tools
- Sends requests to the server
- Receives responses and uses them to help users

### 3. **Tools** (Our Generator Functions)
- Individual capabilities the server exposes
- Each tool has:
  - **Name**: `johnverter_generate_dto`
  - **Description**: "Generate Dart DTO class from JSON"
  - **Input Schema**: JSON schema defining what parameters the tool accepts
  - **Handler**: Python function that executes when the tool is called

## How Communication Works

```
┌─────────────────┐                    ┌──────────────────────┐
│   Claude Code   │                    │   Johnverter MCP     │
│    (Client)     │                    │      Server          │
└────────┬────────┘                    └──────────┬───────────┘
         │                                        │
         │  1. "Generate DTO from JSON"           │
         ├────────────────────────────────────────>│
         │     (JSON-RPC Request)                 │
         │                                        │
         │                    2. Call Python      │
         │                       Generator        │
         │                       Function         │
         │                                        │
         │  3. Return Generated Dart Code         │
         │<────────────────────────────────────────┤
         │     (JSON-RPC Response)                │
         │                                        │
```

## Message Format

### Tool Call Request (from Claude)
```json
{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "params": {
    "name": "johnverter_generate_dto",
    "arguments": {
      "class_name": "User",
      "json_data": "{\"id\": 1, \"name\": \"John\"}",
      "consider_final_fields": true
    }
  },
  "id": 1
}
```

### Tool Call Response (from Server)
```json
{
  "jsonrpc": "2.0",
  "result": {
    "content": [
      {
        "type": "text",
        "text": "class UserResDto {\n  UserResDto({...});\n  ...\n}"
      }
    ]
  },
  "id": 1
}
```

## Our MCP Server Architecture

```
mcp-server/
├── src/
│   ├── server.py              # Main MCP server entry point
│   ├── tools/
│   │   ├── tool_definitions.py   # Tool schemas and metadata
│   │   └── tool_handlers.py      # Tool implementation logic
│   ├── generators/              # Our existing generators
│   │   ├── response_generator.py
│   │   ├── request_generator.py
│   │   └── service_generator.py
│   └── utils/                   # Our existing utilities
```

## Tools We'll Expose

### Response Generation Tools
1. **`johnverter_generate_dto`** - Generate DTO from JSON
2. **`johnverter_generate_entity`** - Generate Entity from JSON
3. **`johnverter_generate_mapper`** - Generate DTO→Entity mapper

### Request Generation Tools
4. **`johnverter_generate_request_dto`** - Generate Request DTO
5. **`johnverter_generate_request_entity`** - Generate Request Entity
6. **`johnverter_generate_request_mapper`** - Generate bidirectional mapper

### Service Generation Tools (7 tools, one for each layer)
7. **`johnverter_generate_service`** - Generate abstract service
8. **`johnverter_generate_service_impl`** - Generate service implementation
9. **`johnverter_generate_remote_data_source`** - Generate abstract remote data source
10. **`johnverter_generate_remote_data_source_impl`** - Generate data source implementation
11. **`johnverter_generate_repository`** - Generate abstract repository
12. **`johnverter_generate_repository_impl`** - Generate repository implementation
13. **`johnverter_generate_use_case`** - Generate use case

### Complete Stack Tool
14. **`johnverter_generate_complete_stack`** - Generate all 7 service layers at once

## How Claude Uses Our Tools

When a user asks Claude Code:
> "Generate a complete service for getting user data from /api/users/{id}"

Claude will:
1. **Understand** the request
2. **Choose** the appropriate tool: `johnverter_generate_complete_stack`
3. **Prepare** the tool call with correct parameters
4. **Send** JSON-RPC request to our MCP server
5. **Receive** generated Dart code
6. **Show** the code to the user or write it to files

## Benefits of MCP

1. **Standardized**: Works with any MCP-compatible AI (not just Claude)
2. **Isolated**: Server runs separately, can be restarted without affecting Claude
3. **Discoverable**: Claude can see all available tools and their schemas
4. **Type-Safe**: JSON schemas validate inputs before execution
5. **Extensible**: Easy to add new tools without changing Claude Code

## Starting the Server

```bash
# Claude Code automatically starts the server when configured
# The server communicates via stdio (standard input/output)

# Configuration in Claude Code settings:
{
  "mcpServers": {
    "johnverter": {
      "command": "python",
      "args": ["-m", "src.server"],
      "cwd": "/path/to/mcp-server"
    }
  }
}
```

## Key Takeaways

- **MCP = Standard protocol** for AI tools
- **Server = Our Python code** that exposes generators as tools
- **Tools = Individual functions** Claude can call
- **Communication = JSON-RPC** over stdio
- **Purpose = Let Claude** generate Dart code by calling our functions

---

**Next Steps**: Implement the MCP server that wraps our existing generators and exposes them as MCP tools.
