"""
Request generator for creating Dart Request DTOs, Entities, and Bidirectional Mappers.

This module generates Clean Architecture boilerplate for API requests:
- Request DTOs extending BaseReqDto with parameter override methods
- Request Domain Entities
- Bidirectional mapper extensions (DTO↔Entity)
"""

from typing import Any, Dict, Optional
from src.utils.string_utils import capitalize_first_letter, to_camel_case
from src.utils.type_utils import get_dart_type, is_primitive


def req_dto_class_name(class_name: str, req_prefix: bool) -> str:
    """
    Generate consistent Request DTO class name.

    Args:
        class_name: Base class name (e.g., "Login")
        req_prefix: If True, adds "Req" suffix

    Returns:
        Class name with appropriate suffix (e.g., "LoginReqDto" or "LoginDto")

    Examples:
        >>> req_dto_class_name("Login", True)
        'LoginReqDto'
        >>> req_dto_class_name("Login", False)
        'LoginDto'
    """
    suffix = "Req" if req_prefix else ""
    return f"{class_name}{suffix}Dto"


def generate_request_dto_class(
    class_name: str,
    json_map: Optional[Dict[str, Any]],
    consider_final_fields: bool,
    consider_nullable: bool,
    req_prefix: bool,
    query_params_map: Optional[Dict[str, Any]] = None,
    path_params_map: Optional[Dict[str, Any]] = None,
    body_params_map: Optional[Dict[str, Any]] = None,
) -> str:
    """
    Generate Request DTO class extending BaseReqDto with parameter override methods.

    Args:
        class_name: Base class name
        json_map: JSON structure for body (can be None)
        consider_final_fields: Add `final` keyword
        consider_nullable: Make fields nullable
        req_prefix: Add "Req" suffix to class name
        query_params_map: Query string parameters
        path_params_map: Path variable parameters
        body_params_map: Request body parameters (alternative to json_map)

    Returns:
        Generated Dart code including nested classes
    """
    # Build full class name
    suffix = "Req" if req_prefix else ""
    full_class_name = f"{class_name}{suffix}Dto"

    # Determine which override methods are needed
    has_query_params = query_params_map is not None and len(query_params_map) > 0
    has_path_params = path_params_map is not None and len(path_params_map) > 0
    has_body_params = (
        (body_params_map is not None and len(body_params_map) > 0) or
        (isinstance(json_map, dict) and len(json_map) > 0)
    )

    # Collect all fields from all parameter sources
    all_fields: Dict[str, Any] = {}

    # Add query params as fields
    if query_params_map:
        all_fields.update(query_params_map)

    # Add path params as fields
    if path_params_map:
        all_fields.update(path_params_map)

    # Add body params as fields (prioritize body_params_map over json_map)
    if body_params_map:
        all_fields.update(body_params_map)
    elif json_map and isinstance(json_map, dict):
        all_fields.update(json_map)

    # Handle primitive JSON (wrapper class)
    if is_primitive(json_map) and not query_params_map and not path_params_map and not body_params_map:
        return _generate_primitive_request_dto_class(
            full_class_name,
            json_map,
            consider_final_fields,
            consider_nullable,
        )

    code_string = ""

    # Start class declaration
    code_string += f"class {full_class_name} extends BaseReqDto {{\n"

    # Build constructor and fields
    constructor_fields = []
    field_declarations = []
    nested_classes = ""

    # Determine body source for field generation
    body_source = body_params_map if body_params_map else (json_map if isinstance(json_map, dict) else {})

    for json_key, value in all_fields.items():
        field_name = to_camel_case(json_key)
        constructor_fields.append(f"this.{field_name}")

        # Determine field type (only from body source for nested objects)
        is_from_body = json_key in body_source

        if is_from_body and isinstance(value, list) and value:
            # List field from body
            nested_item_class = capitalize_first_letter(json_key)
            nested_code = generate_request_dto_class(
                nested_item_class,
                value[0] if value else None,
                consider_final_fields,
                consider_nullable,
                req_prefix,
                None, None, None,  # Nested classes don't have separate param types
            )
            nested_classes += nested_code
            field_type = f"List<{nested_item_class}{suffix}Dto?>?"

        elif is_from_body and isinstance(value, dict):
            # Nested object field from body
            nested_class = capitalize_first_letter(json_key)
            nested_code = generate_request_dto_class(
                nested_class,
                value,
                consider_final_fields,
                consider_nullable,
                req_prefix,
                None, None, None,
            )
            nested_classes += nested_code
            field_type = f"{nested_class}{suffix}Dto?"
        else:
            # Primitive field
            dart_type = get_dart_type(value)
            nullable_suffix = "?" if consider_nullable else ""
            field_type = f"{dart_type}{nullable_suffix}"

        # Field declaration
        final_keyword = "final " if consider_final_fields else ""
        field_declarations.append(f"{final_keyword}{field_type} {field_name};")

    # Add constructor
    code_string += f"  {full_class_name}({{\n"
    for field in constructor_fields:
        code_string += f"    {field},\n"
    code_string += "  });\n\n"

    # Add rawQueryParams override if needed
    if has_query_params:
        code_string += "  @override\n"
        code_string += "  Map<String, dynamic> rawQueryParams() {\n"
        code_string += "    return <String, dynamic>{\n"
        for json_key in query_params_map.keys():
            field_name = to_camel_case(json_key)
            code_string += f"      '{json_key}': {field_name},\n"
        code_string += "    };\n"
        code_string += "  }\n\n"

    # Add rawPathParams override if needed
    if has_path_params:
        code_string += "  @override\n"
        code_string += "  Map<String, dynamic> rawPathParams() {\n"
        code_string += "    return <String, dynamic>{\n"
        for json_key in path_params_map.keys():
            field_name = to_camel_case(json_key)
            code_string += f"      '{json_key}': {field_name},\n"
        code_string += "    };\n"
        code_string += "  }\n\n"

    # Add rawBodyParams override if needed
    if has_body_params:
        code_string += "  @override\n"
        code_string += "  Map<String, dynamic> rawBodyParams() {\n"
        code_string += "    return <String, dynamic>{\n"

        # Use body_params_map if available, otherwise json_map
        body_keys = body_params_map.keys() if body_params_map else (json_map.keys() if isinstance(json_map, dict) else [])
        for json_key in body_keys:
            field_name = to_camel_case(json_key)
            code_string += f"      '{json_key}': {field_name},\n"
        code_string += "    };\n"
        code_string += "  }\n\n"

    # Add field declarations
    for field_decl in field_declarations:
        code_string += f"  {field_decl}\n"

    # Close class
    code_string += "}\n\n"

    # Append nested classes
    code_string += nested_classes

    return code_string


def generate_request_entity_class(
    class_name: str,
    json_map: Optional[Dict[str, Any]],
    consider_final_fields: bool,
    consider_nullable: bool,
    req_prefix: bool,
) -> str:
    """
    Generate Request Entity class (pure domain object, no BaseReqDto).

    Args:
        class_name: Base class name
        json_map: JSON structure
        consider_final_fields: Add `final` keyword
        consider_nullable: Make fields nullable
        req_prefix: Add "Req" suffix

    Returns:
        Generated Dart code
    """
    # Build full class name
    suffix = "Req" if req_prefix else ""
    full_class_name = f"{class_name}{suffix}Entity"

    # Handle primitive JSON
    if is_primitive(json_map):
        dart_type = get_dart_type(json_map)
        nullable_suffix = "?" if consider_nullable else ""
        final_keyword = "final " if consider_final_fields else ""

        code = f"class {full_class_name} {{\n"
        code += f"  {full_class_name}({{\n"
        code += "    this.value,\n"
        code += "  });\n\n"
        code += f"  {final_keyword}{dart_type}{nullable_suffix} value;\n"
        code += "}\n\n"
        return code

    # Handle dict JSON
    if not isinstance(json_map, dict):
        return ""

    code_string = ""
    code_string += f"class {full_class_name} {{\n"

    constructor_fields = []
    field_declarations = []
    nested_classes = ""

    for json_key, value in json_map.items():
        field_name = to_camel_case(json_key)
        constructor_fields.append(f"this.{field_name}")

        if isinstance(value, list) and value:
            nested_item_class = capitalize_first_letter(json_key)
            nested_code = generate_request_entity_class(
                nested_item_class,
                value[0],
                consider_final_fields,
                consider_nullable,
                req_prefix,
            )
            nested_classes += nested_code
            field_type = f"List<{nested_item_class}{suffix}Entity?>?"

        elif isinstance(value, dict):
            nested_class = capitalize_first_letter(json_key)
            nested_code = generate_request_entity_class(
                nested_class,
                value,
                consider_final_fields,
                consider_nullable,
                req_prefix,
            )
            nested_classes += nested_code
            field_type = f"{nested_class}{suffix}Entity?"
        else:
            dart_type = get_dart_type(value)
            nullable_suffix = "?" if consider_nullable else ""
            field_type = f"{dart_type}{nullable_suffix}"

        final_keyword = "final " if consider_final_fields else ""
        field_declarations.append(f"{final_keyword}{field_type} {field_name};")

    # Add constructor
    code_string += f"  {full_class_name}({{\n"
    for field in constructor_fields:
        code_string += f"    {field},\n"
    code_string += "  });\n\n"

    # Add field declarations
    for field_decl in field_declarations:
        code_string += f"  {field_decl}\n"

    # Close class
    code_string += "}\n\n"
    code_string += nested_classes

    return code_string


def generate_request_mapper_extensions(
    class_name: str,
    json_map: Optional[Dict[str, Any]],
    req_prefix: bool,
) -> str:
    """
    Generate BIDIRECTIONAL mapper extensions (DTO↔Entity).

    Creates two extensions:
    1. DTO → Entity: mapToEntity() on DTO class
    2. Entity → DTO: mapToDto() on Entity class

    Args:
        class_name: Base class name
        json_map: JSON structure to infer mapping
        req_prefix: Add "Req" suffix

    Returns:
        Generated Dart extension code (both directions)
    """
    suffix = "Req" if req_prefix else ""
    dto_class = f"{class_name}{suffix}Dto"
    entity_class = f"{class_name}{suffix}Entity"

    # Handle primitive JSON
    if is_primitive(json_map):
        code = ""

        # DTO → Entity
        code += f"extension {dto_class}Mapper on {dto_class} {{\n"
        code += f"  {entity_class} mapToEntity() {{\n"
        code += f"    return {entity_class}(\n"
        code += "      value: value,\n"
        code += "    );\n"
        code += "  }\n"
        code += "}\n\n"

        # Entity → DTO
        code += f"extension {entity_class}Mapper on {entity_class} {{\n"
        code += f"  {dto_class} mapToDto() {{\n"
        code += f"    return {dto_class}(\n"
        code += "      value: value,\n"
        code += "    );\n"
        code += "  }\n"
        code += "}\n\n"

        return code

    # Handle dict JSON
    if not isinstance(json_map, dict):
        return ""

    code_string = ""
    mapping_fields_to_entity = []
    mapping_fields_to_dto = []
    nested_mappers = ""

    for json_key, value in json_map.items():
        field_name = to_camel_case(json_key)

        if isinstance(value, list) and value:
            nested_item_class = capitalize_first_letter(json_key)
            nested_mapper = generate_request_mapper_extensions(
                nested_item_class,
                value[0],
                req_prefix,
            )
            nested_mappers += nested_mapper

            # DTO → Entity mapping
            mapping_fields_to_entity.append(
                f"{field_name}: {field_name}?.map((final {nested_item_class}{suffix}Dto? e) => e?.mapToEntity()).toList()"
            )

            # Entity → DTO mapping
            mapping_fields_to_dto.append(
                f"{field_name}: {field_name}?.map((final {nested_item_class}{suffix}Entity? e) => e?.mapToDto()).toList()"
            )

        elif isinstance(value, dict):
            nested_class = capitalize_first_letter(json_key)
            nested_mapper = generate_request_mapper_extensions(
                nested_class,
                value,
                req_prefix,
            )
            nested_mappers += nested_mapper

            # DTO → Entity mapping
            mapping_fields_to_entity.append(f"{field_name}: {field_name}?.mapToEntity()")

            # Entity → DTO mapping
            mapping_fields_to_dto.append(f"{field_name}: {field_name}?.mapToDto()")
        else:
            # Primitive - same in both directions
            mapping_fields_to_entity.append(f"{field_name}: {field_name}")
            mapping_fields_to_dto.append(f"{field_name}: {field_name}")

    # Build DTO → Entity extension
    code_string += f"extension {dto_class}Mapper on {dto_class} {{\n"
    code_string += f"  {entity_class} mapToEntity() {{\n"
    code_string += f"    return {entity_class}(\n"
    for mapping_field in mapping_fields_to_entity:
        code_string += f"      {mapping_field},\n"
    code_string += "    );\n"
    code_string += "  }\n"
    code_string += "}\n\n"

    # Build Entity → DTO extension
    code_string += f"extension {entity_class}Mapper on {entity_class} {{\n"
    code_string += f"  {dto_class} mapToDto() {{\n"
    code_string += f"    return {dto_class}(\n"
    for mapping_field in mapping_fields_to_dto:
        code_string += f"      {mapping_field},\n"
    code_string += "    );\n"
    code_string += "  }\n"
    code_string += "}\n\n"

    # Append nested mappers
    code_string += nested_mappers

    return code_string


def _generate_primitive_request_dto_class(
    full_class_name: str,
    json_data: Any,
    consider_final_fields: bool,
    consider_nullable: bool,
) -> str:
    """Generate wrapper Request DTO class for primitive values."""
    dart_type = get_dart_type(json_data)
    nullable_suffix = "?" if consider_nullable else ""
    final_keyword = "final " if consider_final_fields else ""

    code = f"class {full_class_name} extends BaseReqDto {{\n"
    code += f"  {full_class_name}({{\n"
    code += "    this.value,\n"
    code += "  });\n\n"
    code += "  @override\n"
    code += "  Map<String, dynamic> rawBodyParams() {\n"
    code += "    return <String, dynamic>{\n"
    code += "      'value': value,\n"
    code += "    };\n"
    code += "  }\n\n"
    code += f"  {final_keyword}{dart_type}{nullable_suffix} value;\n"
    code += "}\n\n"

    return code
