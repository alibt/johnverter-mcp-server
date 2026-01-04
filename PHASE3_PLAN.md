# Phase 3 Implementation Plan: Request Generator

## Summary
Implement request generators that handle API request data (sending TO server).

## Key Differences from Response Generators
- **Base Class**: DTOs extend `BaseReqDto` (not standalone)
- **Parameter Types**: Query, Path, Body (3 categories)
- **Override Methods**: rawQueryParams(), rawPathParams(), rawBodyParams()
- **Bidirectional Mappers**: DTO↔Entity (not just DTO→Entity)

## Functions to Implement

### 1. req_dto_class_name()
Helper to generate consistent class names.
```python
req_dto_class_name("Login", True) → "LoginReqDto"
req_dto_class_name("Login", False) → "LoginDto"
```

### 2. generate_request_dto_class()
Generate Request DTO extending BaseReqDto.

**Parameters:**
- `class_name`: str
- `json_map`: Optional[Dict] - Body structure
- `consider_final_fields`: bool
- `consider_nullable`: bool
- `req_prefix`: bool
- `query_params_map`: Optional[Dict]
- `path_params_map`: Optional[Dict]
- `body_params_map`: Optional[Dict]

**Output:**
```dart
class LoginReqDto extends BaseReqDto {
  LoginReqDto({this.username, this.password, this.rememberMe,});

  @override
  Map<String, dynamic> rawQueryParams() {
    return <String, dynamic>{'remember_me': rememberMe,};
  }

  @override
  Map<String, dynamic> rawBodyParams() {
    return <String, dynamic>{'username': username, 'password': password,};
  }

  final String? username;
  final String? password;
  final bool? rememberMe;
}
```

### 3. generate_request_entity_class()
Generate Request Entity (pure domain, no BaseReqDto).
- Same structure as DTO but NO:
  - extends BaseReqDto
  - override methods
- Uses "Entity" suffix instead of "Dto"

### 4. generate_request_mapper_extensions()
Generate BIDIRECTIONAL mappers.

**Two Extensions:**
1. DTO→Entity: `extension XReqDtoMapper on XReqDto`
2. Entity→DTO: `extension XReqEntityMapper on XReqEntity`

**Example:**
```dart
extension LoginReqDtoMapper on LoginReqDto {
  LoginReqEntity mapToEntity() {
    return LoginReqEntity(username: username, password: password,);
  }
}

extension LoginReqEntityMapper on LoginReqEntity {
  LoginReqDto mapToDto() {
    return LoginReqDto(username: username, password: password,);
  }
}
```

## Critical Implementation Details

### Parameter Method Generation Logic
```python
has_query_params = query_params_map is not None and len(query_params_map) > 0
has_path_params = path_params_map is not None and len(path_params_map) > 0
has_body_params = (
    (body_params_map is not None and len(body_params_map) > 0) or
    (isinstance(json_map, dict) and len(json_map) > 0)
)

# Only generate methods for param types that exist
if has_query_params:
    # generate rawQueryParams()
if has_path_params:
    # generate rawPathParams()
if has_body_params:
    # generate rawBodyParams()
```

### Body Params Priority
1. If `body_params_map` provided → use it
2. Else if `json_map` is dict → use it
3. Else → no body params

### Nested Classes
- Nested request objects also extend BaseReqDto
- Each nested class gets its own rawBodyParams() if it has fields
- Recursive generation similar to response generators

## Testing Strategy
- Simple request DTO with query params
- Request DTO with path params
- Request DTO with body params (flat)
- Request DTO with nested body
- Request DTO with all three param types
- Bidirectional mapper testing
- Empty parameter maps
- Configuration flags
