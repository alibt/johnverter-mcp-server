# Phase 2 Implementation Plan: Response Generator

## Summary
Implement three functions that generate Dart code from JSON:
1. `generate_dto_class()` - DTO with fromJson/toJson
2. `generate_entity_class()` - Pure domain entity
3. `generate_mapper_extensions()` - DTO → Entity mappers

## Key Implementation Details

### Function 1: generate_dto_class()
**Parameters:**
- `class_name`: str - Base class name (e.g., "User")
- `json_data`: Any - JSON as dict/list/primitive
- `consider_final_fields`: bool - Add `final` keyword
- `consider_nullable`: bool - Add `?` for nullable
- `include_from_json`: bool - Generate fromJson factory
- `include_to_json`: bool - Generate toJson method
- `res_prefix`: bool - Add "Res" suffix to name

**Logic:**
1. Check if `json_data` is primitive → generate wrapper class
2. If dict:
   - Build constructor with named parameters
   - Build field declarations (handle List/Map/primitive)
   - Build fromJson factory (if enabled)
   - Build toJson method (if enabled)
3. Recursively generate nested classes
4. Return concatenated string

**Example:**
```python
generate_dto_class(
    "User",
    {"id": 1, "name": "John"},
    True, True, True, False, True
)
# Returns:
# class UserResDto {
#   UserResDto({this.id, this.name,});
#   factory UserResDto.fromJson(final Map<String, dynamic> json) => UserResDto(id: json['id'], name: json['name'],);
#   final int? id;
#   final String? name;
# }
```

### Function 2: generate_entity_class()
**Same parameters as generate_dto_class()**

**Logic:**
- Identical to DTO generation BUT:
  - Never generate fromJson/toJson (ignore flags)
  - Use "Entity" suffix instead of "Dto"

### Function 3: generate_mapper_extensions()
**Parameters:**
- `class_name`: str
- `json_data`: Any
- `res_prefix`: bool

**Logic:**
1. Generate extension on DTO class
2. Create `mapToEntity()` method
3. For each field:
   - List → map with `?.map((e) => e?.mapToEntity()).toList()`
   - Map → call `?.mapToEntity()`
   - Primitive → direct assignment
4. Recursively generate mappers for nested types

**Example:**
```python
generate_mapper_extensions("User", {"id": 1}, True)
# Returns:
# extension UserResDtoMapper on UserResDto {
#   UserResEntity mapToEntity() {
#     return UserResEntity(id: id,);
#   }
# }
```

## Critical Patterns

### Type Inference
```python
if isinstance(value, list):
    type_str = f'List<{capitalize_first_letter(field_name)}{"Res" if res_prefix else ""}Dto?>?'
elif isinstance(value, dict):
    type_str = f'{capitalize_first_letter(field_name)}{"Res" if res_prefix else ""}Dto?'
else:
    dart_type = get_dart_type(value)
    type_str = f'{dart_type}{"?" if consider_nullable else ""}'
```

### fromJson for Lists
```python
# For list field
f"{field_name}: json['{json_key}'] != null ? (json['{json_key}'] as List<dynamic>).map((final dynamic value) => {NestedClass}Dto.fromJson(value as Map<String, dynamic>)).toList() : null,"
```

### fromJson for Nested Objects
```python
# For nested object
f"{field_name}: json['{json_key}'] != null ? {NestedClass}Dto.fromJson(json['{json_key}'] as Map<String, dynamic>) : null,"
```

### Mapper for Lists
```python
# In mapper
f"{field_name}: {field_name}?.map((final {ItemClass}Dto? e) => e?.mapToEntity()).toList(),"
```

## Testing Strategy
Create tests for:
1. Simple JSON → DTO/Entity/Mapper
2. Nested objects → Recursive class generation
3. Arrays → List handling with correct types
4. Mixed structures → Complex scenarios
5. Edge cases → Empty objects, primitives, null values
6. Configuration flags → All combinations

## Next Steps
1. Implement all three functions in `response_generator.py`
2. Create comprehensive tests in `test_response_generator.py`
3. Run tests and fix all issues together
4. Validate against documentation examples
