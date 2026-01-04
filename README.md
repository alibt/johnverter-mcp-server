# Johnverter MCP Server

**Model Context Protocol (MCP) server** for generating **Flutter Clean Architecture boilerplate code** from JSON.

Exposes 14 code generation tools to Claude Code for creating DTOs, Entities, Mappers, Services, Repositories, and Use Cases.

## 🚀 Quick Start

### 1. Install

```bash
cd mcp-server
python -m venv venv
source venv/bin/activate
pip install -e ".[dev]"
```

### 2. Configure Claude Code

Add to `~/.claude/config.json`:

```json
{
  "mcpServers": {
    "johnverter": {
      "command": "python",
      "args": ["-m", "src.server"],
      "cwd": "/path/to/johnverter_plugin/mcp-server",
      "env": {
        "PYTHONPATH": "/path/to/johnverter_plugin/mcp-server"
      }
    }
  }
}
```

### 3. Use with Claude

Ask Claude:
> "Generate a complete service for GET /api/users with id, name, email fields"

Claude will use the Johnverter tools to generate all necessary code!

## 📚 Documentation

- **[MCP_OVERVIEW.md](./MCP_OVERVIEW.md)** - How MCP works (5 min read)
- **[CONFIGURATION.md](./CONFIGURATION.md)** - Setup and usage guide
- **[DOCS_REFERENCE.md](./DOCS_REFERENCE.md)** - Implementation reference

## 🛠️ Available Tools

### Response Generation (3 tools)
- `johnverter_generate_dto` - DTO with fromJson/toJson
- `johnverter_generate_entity` - Pure domain entity
- `johnverter_generate_mapper` - DTO → Entity mapper

### Request Generation (3 tools)
- `johnverter_generate_request_dto` - Request DTO with BaseReqDto
- `johnverter_generate_request_entity` - Request entity
- `johnverter_generate_request_mapper` - Bidirectional DTO ↔ Entity

### Service Generation (7 tools)
- `johnverter_generate_service` - Abstract service
- `johnverter_generate_service_impl` - Service implementation
- `johnverter_generate_remote_data_source` - Abstract data source
- `johnverter_generate_remote_data_source_impl` - Data source implementation
- `johnverter_generate_repository` - Abstract repository
- `johnverter_generate_repository_impl` - Repository implementation
- `johnverter_generate_use_case` - Use case

### Complete Stack (1 tool)
- `johnverter_generate_complete_stack` - **All 7 layers + DTOs/Entities/Mappers**

## ✅ Implementation Status

```
✅ Phase 1: Core Utilities (string_utils, type_utils)
✅ Phase 2: Response Generators (DTO, Entity, Mapper)
✅ Phase 3: Request Generators (Request DTO, Entity, Bidirectional Mapper)
✅ Phase 4: Service Generators (7-layer Clean Architecture)
✅ Phase 5: MCP Server (14 tools exposed via MCP)

145 tests passing | 95% code coverage
```

## 🔧 Development

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_service_generator.py -v

# Run with coverage
pytest --cov=src --cov-report=term-missing

# Format code
black src tests

# Type check
mypy src
```

## 📁 Project Structure

```
mcp-server/
├── src/
│   ├── server.py                   # MCP server entry point ⭐
│   ├── tools/
│   │   ├── tool_definitions.py     # 14 tool schemas ⭐
│   │   └── tool_handlers.py        # Tool implementations ⭐
│   ├── generators/
│   │   ├── response_generator.py   # DTO, Entity, Mapper
│   │   ├── request_generator.py    # Request DTO, Entity, Mapper
│   │   └── service_generator.py    # 7-layer service stack
│   └── utils/
│       ├── string_utils.py         # Naming conversions
│       ├── type_utils.py           # Type inference
│       └── request_type.py         # Request type enum
├── tests/                          # 145 tests (all passing)
├── docs/                           # Kotlin plugin docs (reference)
├── MCP_OVERVIEW.md                 # MCP protocol overview ⭐
├── CONFIGURATION.md                # Setup guide ⭐
└── README.md                       # This file
```

⭐ = New files added in Phase 5

## 🎯 Usage Examples

### Example 1: Simple DTO

**Prompt to Claude**:
> "Generate a User DTO with id (int), name (string), email (string)"

**Claude calls**: `johnverter_generate_dto`

**Output**: Complete Dart DTO class with fromJson method

### Example 2: Complete Service Stack

**Prompt to Claude**:
> "Generate complete service for POST /api/users with name and email in body, returning user id, name, email, createdAt"

**Claude calls**: `johnverter_generate_complete_stack`

**Output**: All 7 layers + request/response classes (11 Dart classes total!)

### Example 3: Request with Multiple Parameter Types

**Prompt to Claude**:
> "Create request DTO for searching users with 'query' in query params, 'teamId' in path, and 'filters' object in body"

**Claude calls**: `johnverter_generate_request_dto`

**Output**: Request DTO extending BaseReqDto with override methods for all param types

## 🏗️ Architecture Generated

The `johnverter_generate_complete_stack` tool generates a complete vertical slice:

```
UI/Controller
    ↓
Use Case (Business Logic)
    ↓
Repository (Domain Interface)
    ↓
Repository Impl (Entity → DTO)
    ↓
Remote Data Source (Data Interface)
    ↓
Remote Data Source Impl (DTO → Entity)
    ↓
Service (HTTP Layer)
    ↓
API Server
```

Each layer is properly separated with:
- **Dependency Injection** (`@LazySingleton`, `@lazySingleton`)
- **Error Handling** (via base classes)
- **Type Safety** (Entity vs DTO separation)
- **Clean Interfaces** (abstract classes with implementations)

## 📖 Learn More

See [MCP_OVERVIEW.md](./MCP_OVERVIEW.md) for:
- What is MCP and how does it work?
- Message format examples
- Communication protocol
- Benefits of using MCP

See [CONFIGURATION.md](./CONFIGURATION.md) for:
- Detailed setup instructions
- Usage examples with Claude
- Troubleshooting guide
- Advanced configuration

## 🐛 Troubleshooting

**Server not starting?**
- Check Python path: `which python`
- Activate venv: `source venv/bin/activate`
- Install deps: `pip install -e ".[dev]"`

**Tools not appearing in Claude?**
- Check config location: `~/.claude/config.json`
- Restart Claude Code after config changes
- Check server logs for errors

**Generated code has errors?**
- Validate JSON input (use `jq` or online validator)
- Check all required parameters are provided
- Review tool documentation in `tool_definitions.py`

See [CONFIGURATION.md](./CONFIGURATION.md#troubleshooting) for detailed troubleshooting.

## 🧪 Testing

```bash
# Run all 145 tests
pytest -v

# Run with coverage report
pytest --cov=src --cov-report=html

# Test specific generator
pytest tests/test_service_generator.py -v

# Test MCP server handlers
pytest tests/ -k "tool_handler" -v
```

## 📊 Test Coverage

```
Name                                   Coverage
----------------------------------------------------
src/generators/response_generator.py   98%
src/generators/request_generator.py    99%
src/generators/service_generator.py    94%
src/utils/string_utils.py              90%
src/utils/type_utils.py                100%
src/utils/request_type.py              47%
----------------------------------------------------
TOTAL                                  95%
```

## 🤝 Contributing

This is a port of the Johnverter IntelliJ Plugin to Python + MCP.

Original plugin:
- Location: `../` (parent directory)
- Language: Kotlin/Dart
- Platform: IntelliJ IDEA

Python MCP Server:
- Location: `./` (this directory)
- Language: Python
- Platform: Claude Code (via MCP)

## 📜 License

Part of the Johnverter IntelliJ Plugin project.
