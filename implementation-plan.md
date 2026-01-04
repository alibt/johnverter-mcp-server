# Johnverter MCP Server - Python Implementation Plan

**Version**: 1.0
**Target**: Python MCP Server for Claude Code
**Source**: IntelliJ Plugin (Kotlin) ← Flutter App (Dart)

---

## Overview

Port Johnverter's code generation logic from Kotlin to Python as an MCP server, enabling Claude Code to generate Clean Architecture boilerplate for Flutter/Dart projects.

**Flow**: `User → Claude Agent → MCP Tools → Generated Dart Code → Claude creates files`

---

## Required Documentation

**Essential Reading** (in order):
1. `docs/PROJECT_SUMMARY.md` - Architecture & use cases
2. `docs/core/utils.md` - String utilities & type inference
3. `docs/core/response_generators.md` - DTO/Entity/Mapper generation for responses
4. `docs/core/request_generators.md` - DTO/Entity/Mapper generation for requests
5. `docs/core/service_generators.md` - Complete service layer generation
6. `README.md` - Quick start & overview

**Reference**:
- `docs/DEVELOPMENT_PLAN.md` - Original plugin development phases
- `docs/PLUGIN_REQUIREMENTS.md` - Feature specifications

---

## Implementation Phases

### Phase 1: Core Utilities (Week 1)
**Goal**: Port foundational string/type utilities

**Files to create**:
- `src/utils/string_utils.py`
- `src/utils/type_utils.py`

**Functions** (from `docs/core/utils.md`):
1. `capitalize_first_letter(text: str) -> str` - snake_case → PascalCase
2. `first_letter_to_lower_case(text: str) -> str` - PascalCase → camelCase
3. `to_camel_case(text: str) -> str` - Smart snake_case → camelCase
4. `get_dart_type(value: Any) -> str` - Python type → Dart type string
5. `is_primitive(value: Any) -> bool` - Check if primitive vs complex

**Tests**: 15+ unit tests covering edge cases (leading underscores, numbers, etc.)

---

### Phase 2: Response Generators (Week 2)
**Goal**: Generate DTOs, Entities, and Mappers from JSON

**Files to create**:
- `src/generators/response_generator.py`

**Functions** (from `docs/core/response_generators.md`):
1. `generate_dto_class()` - DTO with fromJson/toJson
2. `generate_entity_class()` - Pure domain entity
3. `generate_mapper_extensions()` - DTO → Entity mappers

**Key Logic**:
- Recursive nested object handling
- List/array type detection
- Configuration flags (final, nullable, prefix)

**Tests**: JSON samples → expected Dart code

---

### Phase 3: Request Generators (Week 2-3)
**Goal**: Generate request DTOs extending BaseReqDto

**Files to create**:
- `src/generators/request_generator.py`

**Functions** (from `docs/core/request_generators.md`):
1. `generate_request_dto_class()` - DTO extending BaseReqDto
2. `generate_request_entity_class()` - Domain entity
3. `generate_bidirectional_mappers()` - DTO ↔ Entity

**Special Features**:
- Parameter categorization (query/path/body)
- Override methods for rawQueryParams, rawPathParams, rawBodyParams
- Bidirectional mapping

---

### Phase 4: Service Generators (Week 3-4)
**Goal**: Generate complete 7-layer architecture

**Files to create**:
- `src/generators/service_generator.py`

**Functions** (from `docs/core/service_generators.md`):
1. `generate_service_class()` - Abstract service
2. `generate_service_impl_class()` - Service implementation
3. `generate_remote_data_source_class()` - Abstract data source
4. `generate_remote_data_source_impl_class()` - Data source impl
5. `generate_repository_class()` - Abstract repository
6. `generate_repository_impl_class()` - Repository impl
7. `generate_use_case_class()` - Business logic

**Complex Logic**:
- Dependency injection annotations
- Request type handling (single/list/paginated)
- Error handling patterns

---

### Phase 5: MCP Server Setup (Week 4)
**Goal**: Create MCP server with tools

**Files to create**:
- `src/server.py` - Main MCP server
- `src/tools/` - Tool definitions
- `pyproject.toml` - Dependencies

**MCP Tools to Expose**:

#### 1. `generate_clean_architecture_from_json`
**Input**:
- `json_string`: str - JSON sample
- `class_name`: str - Base class name
- `options`: dict - Config flags (final, nullable, prefix, fromJson, toJson)

**Output**:
```python
{
  "dto": "class UserResDto { ... }",
  "entity": "class UserResEntity { ... }",
  "mapper": "extension UserResDtoX on UserResDto { ... }"
}
```

#### 2. `generate_request_dto`
**Input**:
- `class_name`: str
- `query_params`: dict | None
- `path_params`: dict | None
- `body_params`: dict | None
- `options`: dict

**Output**:
```python
{
  "dto": "class LoginReqDto extends BaseReqDto { ... }",
  "entity": "class LoginReqEntity { ... }",
  "mapper": "extension LoginReqDtoX on LoginReqDto { ... }"
}
```

#### 3. `generate_service_layer`
**Input**:
- `service_name`: str - e.g., "User"
- `method_name`: str - e.g., "getUser"
- `url`: str - API endpoint
- `http_method`: str - GET/POST/PUT/DELETE/PATCH
- `request_dto_class`: str | None
- `response_class_name`: str
- `response_json`: str - Sample response
- `request_type`: str - "single" | "list" | "list_with_pages"
- `options`: dict

**Output**:
```python
{
  "service_abstract": "abstract class UserService extends ApiService { ... }",
  "service_impl": "@LazySingleton(as: UserService) class UserServiceImpl { ... }",
  "remote_data_source_abstract": "abstract class UserRemoteDataSource { ... }",
  "remote_data_source_impl": "@LazySingleton(...) class UserRemoteDataSourceImpl { ... }",
  "repository_abstract": "abstract class UserRepository { ... }",
  "repository_impl": "@LazySingleton(...) class UserRepositoryImpl { ... }",
  "use_case": "class GetUserUseCase { ... }",
  "response_dto": "class UserResDto { ... }",
  "response_entity": "class UserResEntity { ... }",
  "response_mapper": "extension UserResDtoX { ... }",
  "request_dto": "class GetUserReqDto { ... }",  # if applicable
  "request_entity": "class GetUserReqEntity { ... }",
  "request_mapper": "extension GetUserReqDtoX { ... }"
}
```

#### 4. `detect_flutter_project_structure`
**Input**:
- `project_path`: str

**Output**:
```python
{
  "type": "melos" | "feature_first" | "layer_first",
  "packages": ["auth", "user"],  # if melos
  "base_path": "/path/to/lib"
}
```

#### 5. `validate_json`
**Input**:
- `json_string`: str

**Output**:
```python
{
  "valid": bool,
  "error": str | None,
  "structure": dict  # parsed JSON if valid
}
```

---

## Project Structure

```
mcp-server/
├── pyproject.toml              # Dependencies (mcp, pytest)
├── README.md                   # Setup & usage
├── src/
│   ├── __init__.py
│   ├── server.py              # Main MCP server
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── string_utils.py    # String transformations
│   │   └── type_utils.py      # Type inference
│   ├── generators/
│   │   ├── __init__.py
│   │   ├── response_generator.py
│   │   ├── request_generator.py
│   │   └── service_generator.py
│   └── tools/
│       ├── __init__.py
│       ├── clean_arch_tool.py
│       ├── request_dto_tool.py
│       ├── service_layer_tool.py
│       └── project_detector_tool.py
├── tests/
│   ├── test_string_utils.py
│   ├── test_response_generator.py
│   ├── test_request_generator.py
│   └── test_service_generator.py
└── fixtures/                   # Sample JSON for tests
    ├── user_response.json
    ├── login_request.json
    └── complex_nested.json
```

---

## Dependencies

**Python**: 3.10+

**Core**:
- `mcp` - MCP SDK
- `pydantic` - Data validation

**Dev**:
- `pytest` - Testing
- `black` - Formatting
- `mypy` - Type checking

---

## Testing Strategy

### Unit Tests (pytest)
- String utilities: 15+ tests
- Type utilities: 10+ tests
- Each generator: 20+ tests with varied JSON structures

### Integration Tests
- Full JSON → complete Dart code pipeline
- Edge cases: empty objects, deeply nested, arrays of primitives

### Manual Testing
- Test with Claude Code agent
- Verify generated code compiles in Dart/Flutter project

---

## Key Implementation Notes

### 1. String Transformations
- Preserve existing camelCase (regex check)
- Handle leading underscores intelligently
- Support multiple delimiters (-, _, mixed)

### 2. Type Inference
- Map Python types → Dart types
- Detect nested objects vs primitives
- Handle null values (default to `dynamic`)

### 3. Code Generation
- Use f-strings with proper indentation
- Recursive nested class generation
- Maintain consistent naming conventions

### 4. Configuration Flags
All generators accept:
- `consider_final_fields`: bool - Add `final` keyword
- `consider_nullable`: bool - Add `?` for nullable
- `include_from_json`: bool - Generate fromJson factory
- `include_to_json`: bool - Generate toJson method
- `res_prefix`/`req_prefix`: bool - Add Res/Req to class names

---

## Execution Plan for Agent

### Step 1: Setup
```bash
cd mcp-server
python -m venv venv
source venv/bin/activate
pip install mcp pytest pydantic black mypy
```

### Step 2: Phase 1 - Utilities
1. Read `docs/core/utils.md` lines 1-600
2. Create `src/utils/string_utils.py`
3. Implement 5 functions with docstrings
4. Create `tests/test_string_utils.py`
5. Run: `pytest tests/test_string_utils.py -v`

### Step 3: Phase 2 - Response Generator
1. Read `docs/core/response_generators.md` completely
2. Study examples in documentation
3. Create `src/generators/response_generator.py`
4. Implement 3 methods
5. Test with sample JSON from fixtures

### Step 4: Phase 3 - Request Generator
1. Read `docs/core/request_generators.md` completely
2. Create `src/generators/request_generator.py`
3. Handle parameter categorization logic
4. Test bidirectional mapping

### Step 5: Phase 4 - Service Generator
1. Read `docs/core/service_generators.md` completely
2. Create `src/generators/service_generator.py`
3. Implement all 7 layer generators
4. Test complete pipeline

### Step 6: Phase 5 - MCP Server
1. Create `src/server.py` with MCP SDK
2. Define 5 tools in `src/tools/`
3. Register tools with server
4. Test with Claude Code

---

## Success Criteria

- ✅ All utility functions pass 100% of tests
- ✅ Generated Dart code compiles without errors
- ✅ MCP tools respond within 2 seconds for simple JSON
- ✅ Handles nested objects 5+ levels deep
- ✅ Matches Kotlin plugin output exactly
- ✅ Claude Code can use tools to generate complete architecture

---

## Example Usage in Claude Code

**User**: "Generate Clean Architecture for this User API response"

**Agent**:
```python
# Calls MCP tool
generate_clean_architecture_from_json(
  json_string='{"id": 1, "name": "John", "email": "john@example.com"}',
  class_name="User",
  options={
    "consider_final_fields": True,
    "consider_nullable": True,
    "include_from_json": True,
    "include_to_json": True,
    "res_prefix": True
  }
)

# Gets response with DTO, Entity, Mapper
# Creates files using Write tool:
# - lib/data/models/user_res_dto.dart
# - lib/domain/entities/user_res_entity.dart
# - lib/data/mappers/user_res_mapper.dart
```

---

## Next Steps

1. **Agent starts with Phase 1** - Port utilities
2. **Iterate through phases** - Test each before moving on
3. **MCP server last** - After all generators work
4. **Integration test** - With real Claude Code session

---

**Ready to implement?** Agent should start by reading `docs/core/utils.md` and implementing `string_utils.py`.
