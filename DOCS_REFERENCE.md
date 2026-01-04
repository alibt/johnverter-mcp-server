# Documentation Reference for MCP Implementation

This guide lists all necessary documentation files in the order they should be read.

---

## Essential Documentation Files

### 1. Project Overview
**File**: `../README.md`
- **Lines to read**: 1-100 (until "Quick Start")
- **What you'll learn**: Plugin purpose, features, project structures
- **Why important**: Understand what we're building

---

### 2. Architecture Summary
**File**: `../docs/PROJECT_SUMMARY.md`
- **Lines to read**: 1-200
- **What you'll learn**:
  - Clean Architecture philosophy
  - User workflows (Scenarios 1-2)
  - Value proposition
- **Why important**: Understand the generated code's purpose

---

### 3. Core Utilities
**File**: `../docs/core/utils.md`
- **Lines to read**: ALL (1449 lines)
- **What you'll learn**:
  - `capitalizeFirstLetter()` - Implementation & edge cases
  - `firstLetterToLowerCase()` - Implementation & edge cases
  - `toCamelCase()` - Smart camelCase detection
  - `getDartType()` - Type mapping
  - `isPrimitive()` - Type checking
- **Implementation target**: `src/utils/string_utils.py` + `src/utils/type_utils.py`
- **Critical sections**:
  - Lines 41-329: Function implementations
  - Lines 753-896: Edge cases
  - Lines 1389-1449: Quick reference

---

### 4. Response Generators
**File**: `../docs/core/response_generators.md`
- **Lines to read**: ALL
- **What you'll learn**:
  - `generateDtoClass()` - DTO with fromJson/toJson
  - `generateEntityClass()` - Pure domain entity
  - `generateMapperExtensions()` - DTO → Entity conversion
  - Recursive nested object handling
  - Configuration flags usage
- **Implementation target**: `src/generators/response_generator.py`
- **Key concepts**:
  - Recursion for nested objects
  - List handling with generics
  - Wrapper class detection

---

### 5. Request Generators
**File**: `../docs/core/request_generators.md`
- **Lines to read**: ALL
- **What you'll learn**:
  - `generateRequestDtoClass()` - Extends BaseReqDto
  - `generateRequestEntityClass()` - Domain entity
  - `generateBidirectionalMappers()` - DTO ↔ Entity
  - Parameter categorization (query/path/body)
  - Override methods for different param types
- **Implementation target**: `src/generators/request_generator.py`
- **Key differences from responses**:
  - Extends base class (BaseReqDto)
  - Bidirectional mapping (not just DTO→Entity)
  - Three parameter types

---

### 6. Service Generators
**File**: `../docs/core/service_generators.md`
- **Lines to read**: ALL
- **What you'll learn**:
  - All 7 layer generators:
    1. Service (abstract)
    2. Service implementation
    3. Remote data source (abstract)
    4. Remote data source implementation
    5. Repository (abstract)
    6. Repository implementation
    7. Use case
  - Dependency injection patterns
  - Request type handling (single/list/paginated)
- **Implementation target**: `src/generators/service_generator.py`
- **Most complex**: This generates the complete vertical slice

---

## Implementation Order

### Phase 1: String Utilities (Start Here)
1. Read `../docs/core/utils.md` lines 41-329
2. Implement in `src/utils/string_utils.py`:
   - `capitalize_first_letter()`
   - `first_letter_to_lower_case()`
   - `to_camel_case()`
3. Read edge cases (lines 753-896)
4. Implement in `src/utils/type_utils.py`:
   - `get_dart_type()`
   - `is_primitive()`
5. Write tests in `tests/test_string_utils.py`
6. Write tests in `tests/test_type_utils.py`

### Phase 2: Response Generator
1. Read `../docs/core/response_generators.md` completely
2. Implement in `src/generators/response_generator.py`
3. Test with sample JSON in `fixtures/`

### Phase 3: Request Generator
1. Read `../docs/core/request_generators.md` completely
2. Implement in `src/generators/request_generator.py`
3. Test parameter categorization logic

### Phase 4: Service Generator
1. Read `../docs/core/service_generators.md` completely
2. Implement in `src/generators/service_generator.py`
3. Test complete architecture generation

### Phase 5: MCP Server
1. Create `src/server.py`
2. Define tools in `src/tools/`
3. Test with Claude Code

---

## Testing Strategy

### Sample JSON Files to Create in `fixtures/`

**Simple object** (`fixtures/user_simple.json`):
```json
{
  "id": 1,
  "name": "John Doe",
  "email": "john@example.com"
}
```

**Nested object** (`fixtures/user_nested.json`):
```json
{
  "id": 1,
  "name": "John Doe",
  "profile": {
    "bio": "Developer",
    "avatar": "https://example.com/avatar.jpg"
  }
}
```

**Array field** (`fixtures/user_with_posts.json`):
```json
{
  "id": 1,
  "name": "John Doe",
  "posts": [
    {
      "id": 1,
      "title": "First Post"
    }
  ]
}
```

**Complex nested** (`fixtures/complex.json`):
```json
{
  "user": {
    "id": 1,
    "profile": {
      "settings": {
        "theme": "dark"
      }
    }
  },
  "posts": [
    {
      "id": 1,
      "comments": [
        {
          "id": 1,
          "text": "Great!"
        }
      ]
    }
  ]
}
```

---

## Expected Output Examples

### For `user_simple.json`

**DTO**:
```dart
class UserResDto {
  UserResDto({
    this.id,
    this.name,
    this.email,
  });

  factory UserResDto.fromJson(final Map<String, dynamic> json) => UserResDto(
    id: json['id'],
    name: json['name'],
    email: json['email'],
  );

  final int? id;
  final String? name;
  final String? email;
}
```

**Entity**:
```dart
class UserResEntity {
  UserResEntity({
    this.id,
    this.name,
    this.email,
  });

  final int? id;
  final String? name;
  final String? email;
}
```

**Mapper**:
```dart
extension UserResDtoX on UserResDto {
  UserResEntity mapToEntity() {
    return UserResEntity(
      id: id,
      name: name,
      email: email,
    );
  }
}
```

---

## Key Dart Syntax to Generate

### Class Declaration
```dart
class ClassName {
  // Constructor
  ClassName({
    this.field1,
    this.field2,
  });

  // Fields
  final Type? fieldName;
}
```

### Factory Constructor
```dart
factory ClassName.fromJson(final Map<String, dynamic> json) => ClassName(
  field: json['key'],
);
```

### Extension
```dart
extension ClassNameX on ClassName {
  TargetClass mapToEntity() {
    return TargetClass(
      field: field,
    );
  }
}
```

### List Mapping
```dart
// For List<NestedClass>
items?.map((final e) => e.mapToEntity()).toList()
```

---

## Common Patterns

### 1. Field Declaration
```python
# With final and nullable
f"final {dart_type}? {field_name};"

# With final, not nullable
f"final {dart_type} {field_name};"

# Without final, nullable
f"{dart_type}? {field_name};"
```

### 2. Constructor Parameter
```python
f"this.{field_name},"
```

### 3. FromJson Assignment
```python
# Primitive
f"{field_name}: json['{json_key}'],"

# Nested object
f"{field_name}: json['{json_key}'] != null ? {NestedClass}.fromJson(json['{json_key}']) : null,"

# List of objects
f"{field_name}: json['{json_key}'] != null ? List<{ItemClass}>.from(json['{json_key}'].map((x) => {ItemClass}.fromJson(x))) : null,"
```

### 4. Mapper Field Assignment
```python
# Primitive
f"{field_name}: {field_name},"

# Nested object
f"{field_name}: {field_name}?.mapToEntity(),"

# List of objects
f"{field_name}: {field_name}?.map((e) => e.mapToEntity()).toList(),"
```

---

## Validation Checklist

Before moving to next phase, verify:

- [ ] All functions implemented
- [ ] All tests passing
- [ ] Edge cases handled (empty strings, leading underscores, numbers)
- [ ] Type checking with mypy passes
- [ ] Code formatted with black
- [ ] Output matches expected Dart syntax
- [ ] Handles nested objects correctly
- [ ] Handles arrays correctly
- [ ] Configuration flags work

---

## Quick Reference Commands

```bash
# Setup
cd mcp-server
python -m venv venv
source venv/bin/activate
pip install -e ".[dev]"

# Test specific module
pytest tests/test_string_utils.py -v

# Test with coverage
pytest --cov=src --cov-report=term-missing

# Format code
black src tests

# Type check
mypy src

# Run all checks
black src tests && mypy src && pytest
```

---

**Start here**: Read `../docs/core/utils.md` and implement `src/utils/string_utils.py`
