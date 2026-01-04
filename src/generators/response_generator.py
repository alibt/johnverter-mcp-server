"""
Response generator for creating Dart DTOs, Entities, and Mappers from JSON.

This module generates Clean Architecture boilerplate for API responses:
- DTOs with fromJson/toJson methods
- Domain Entities
- Mapper extensions for DTO → Entity conversion
"""

from typing import Any, Dict, List, Optional
from src.utils.string_utils import capitalize_first_letter, to_camel_case
from src.utils.type_utils import get_dart_type, is_primitive


def generate_dto_class(
    class_name: str,
    json_data: Any,
    consider_final_fields: bool,
    consider_nullable: bool,
    include_from_json: bool,
    include_to_json: bool,
    res_prefix: bool,
) -> str:
    """
    Generate DTO class with optional fromJson/toJson methods.

    Args:
        class_name: Base class name (e.g., "User")
        json_data: JSON data as dict, list, or primitive
        consider_final_fields: Add `final` keyword to fields
        consider_nullable: Make primitive fields nullable
        include_from_json: Generate fromJson factory constructor
        include_to_json: Generate toJson method
        res_prefix: Add "Res" suffix to class name

    Returns:
        Generated Dart code as string, including nested classes

    Examples:
        >>> generate_dto_class("User", {"id": 1}, True, True, True, False, True)
        'class UserResDto {...}'
    """
    # Build full class name with suffix
    suffix = "Res" if res_prefix else ""
    full_class_name = f"{class_name}{suffix}Dto"

    # Handle primitive JSON (wrapper class)
    if is_primitive(json_data):
        return _generate_primitive_dto_class(
            full_class_name,
            json_data,
            consider_final_fields,
            consider_nullable,
            include_from_json,
            include_to_json,
        )

    # Handle dict JSON
    if not isinstance(json_data, dict):
        return ""

    code_string = ""

    # Start class declaration
    code_string += f"class {full_class_name} {{\n"

    # Build constructor
    constructor_fields = []
    field_declarations = []
    from_json_fields = []
    to_json_fields = []
    nested_classes = ""

    for json_key, value in json_data.items():
        field_name = to_camel_case(json_key)

        # Constructor parameter
        constructor_fields.append(f"this.{field_name}")

        # Determine field type and generate nested classes
        if isinstance(value, list):
            # List field
            if value:  # Non-empty list
                nested_item_class = capitalize_first_letter(json_key)
                nested_code = generate_dto_class(
                    nested_item_class,
                    value[0] if value else None,
                    consider_final_fields,
                    consider_nullable,
                    include_from_json,
                    include_to_json,
                    res_prefix,
                )
                nested_classes += nested_code
                field_type = f"List<{nested_item_class}{suffix}Dto?>?"

                # fromJson for list
                if include_from_json:
                    escaped_key = json_key.replace('$', '\\$')
                    from_json_fields.append(
                        f"{field_name}: json['{escaped_key}'] != null ? "
                        f"(json['{escaped_key}'] as List<dynamic>).map((final dynamic value) => "
                        f"{nested_item_class}{suffix}Dto.fromJson(value as Map<String, dynamic>)).toList() : null"
                    )
            else:
                # Empty list - use dynamic
                field_type = "List<dynamic>?"
                if include_from_json:
                    escaped_key = json_key.replace('$', '\\$')
                    from_json_fields.append(f"{field_name}: json['{escaped_key}']")

        elif isinstance(value, dict):
            # Nested object field
            nested_class = capitalize_first_letter(json_key)
            nested_code = generate_dto_class(
                nested_class,
                value,
                consider_final_fields,
                consider_nullable,
                include_from_json,
                include_to_json,
                res_prefix,
            )
            nested_classes += nested_code
            field_type = f"{nested_class}{suffix}Dto?"

            # fromJson for nested object
            if include_from_json:
                escaped_key = json_key.replace('$', '\\$')
                from_json_fields.append(
                    f"{field_name}: json['{escaped_key}'] != null ? "
                    f"{nested_class}{suffix}Dto.fromJson(json['{escaped_key}'] as Map<String, dynamic>) : null"
                )
        else:
            # Primitive field
            dart_type = get_dart_type(value)
            nullable_suffix = "?" if consider_nullable else ""
            field_type = f"{dart_type}{nullable_suffix}"

            # fromJson for primitive
            if include_from_json:
                escaped_key = json_key.replace('$', '\\$')
                from_json_fields.append(f"{field_name}: json['{escaped_key}']")

        # Field declaration
        final_keyword = "final " if consider_final_fields else ""
        field_declarations.append(f"{final_keyword}{field_type} {field_name};")

        # toJson field
        if include_to_json:
            to_json_fields.append(f"'{json_key}': {field_name}")

    # Add constructor
    code_string += f"  {full_class_name}({{\n"
    for field in constructor_fields:
        code_string += f"    {field},\n"
    code_string += "  });\n\n"

    # Add fromJson factory
    if include_from_json:
        code_string += f"  factory {full_class_name}.fromJson(final Map<String, dynamic> json) => {full_class_name}(\n"
        for from_json_field in from_json_fields:
            code_string += f"    {from_json_field},\n"
        code_string += "  );\n\n"

    # Add toJson method
    if include_to_json:
        code_string += "  Map<String, dynamic> toJson() {\n"
        code_string += "    return <String, dynamic>{\n"
        for to_json_field in to_json_fields:
            code_string += f"      {to_json_field},\n"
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


def generate_entity_class(
    class_name: str,
    json_data: Any,
    consider_final_fields: bool,
    consider_nullable: bool,
    include_from_json: bool,  # Ignored for entities
    include_to_json: bool,  # Ignored for entities
    res_prefix: bool,
) -> str:
    """
    Generate Entity class (pure domain object, no JSON methods).

    Entities are domain layer classes that should not know about JSON.
    This function generates the same structure as DTOs but without
    fromJson/toJson methods.

    Args:
        class_name: Base class name (e.g., "User")
        json_data: JSON data as dict, list, or primitive
        consider_final_fields: Add `final` keyword to fields
        consider_nullable: Make primitive fields nullable
        include_from_json: Ignored (entities don't have fromJson)
        include_to_json: Ignored (entities don't have toJson)
        res_prefix: Add "Res" suffix to class name

    Returns:
        Generated Dart code as string, including nested classes
    """
    # Build full class name with suffix
    suffix = "Res" if res_prefix else ""
    full_class_name = f"{class_name}{suffix}Entity"

    # Handle primitive JSON (wrapper class)
    if is_primitive(json_data):
        dart_type = get_dart_type(json_data)
        nullable_suffix = "?" if consider_nullable else ""
        final_keyword = "final " if consider_final_fields else ""

        code = f"class {full_class_name} {{\n"
        code += f"  {full_class_name}({{\n"
        code += f"    this.value,\n"
        code += "  });\n\n"
        code += f"  {final_keyword}{dart_type}{nullable_suffix} value;\n"
        code += "}\n\n"
        return code

    # Handle dict JSON
    if not isinstance(json_data, dict):
        return ""

    code_string = ""

    # Start class declaration
    code_string += f"class {full_class_name} {{\n"

    # Build constructor
    constructor_fields = []
    field_declarations = []
    nested_classes = ""

    for json_key, value in json_data.items():
        field_name = to_camel_case(json_key)

        # Constructor parameter
        constructor_fields.append(f"this.{field_name}")

        # Determine field type and generate nested classes
        if isinstance(value, list):
            # List field
            if value:  # Non-empty list
                nested_item_class = capitalize_first_letter(json_key)
                nested_code = generate_entity_class(
                    nested_item_class,
                    value[0] if value else None,
                    consider_final_fields,
                    consider_nullable,
                    False,  # Entities never have fromJson
                    False,  # Entities never have toJson
                    res_prefix,
                )
                nested_classes += nested_code
                field_type = f"List<{nested_item_class}{suffix}Entity?>?"
            else:
                # Empty list - use dynamic
                field_type = "List<dynamic>?"

        elif isinstance(value, dict):
            # Nested object field
            nested_class = capitalize_first_letter(json_key)
            nested_code = generate_entity_class(
                nested_class,
                value,
                consider_final_fields,
                consider_nullable,
                False,  # Entities never have fromJson
                False,  # Entities never have toJson
                res_prefix,
            )
            nested_classes += nested_code
            field_type = f"{nested_class}{suffix}Entity?"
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

    # Add field declarations
    for field_decl in field_declarations:
        code_string += f"  {field_decl}\n"

    # Close class
    code_string += "}\n\n"

    # Append nested classes
    code_string += nested_classes

    return code_string


def generate_mapper_extensions(
    class_name: str,
    json_data: Any,
    res_prefix: bool,
) -> str:
    """
    Generate mapper extensions for DTO → Entity conversion.

    Creates extension methods on DTO classes that convert them to Entity classes.
    Handles nested objects and lists recursively.

    Args:
        class_name: Base class name (e.g., "User")
        json_data: JSON data to infer structure
        res_prefix: Add "Res" suffix to class names

    Returns:
        Generated Dart extension code as string
    """
    # Build full class names
    suffix = "Res" if res_prefix else ""
    dto_class = f"{class_name}{suffix}Dto"
    entity_class = f"{class_name}{suffix}Entity"
    extension_name = f"{dto_class}Mapper"

    # Handle primitive JSON
    if is_primitive(json_data):
        code = f"extension {extension_name} on {dto_class} {{\n"
        code += f"  {entity_class} mapToEntity() {{\n"
        code += f"    return {entity_class}(\n"
        code += "      value: value,\n"
        code += "    );\n"
        code += "  }\n"
        code += "}\n\n"
        return code

    # Handle dict JSON
    if not isinstance(json_data, dict):
        return ""

    code_string = ""
    mapping_fields = []
    nested_mappers = ""

    for json_key, value in json_data.items():
        field_name = to_camel_case(json_key)

        if isinstance(value, list):
            # List field - map each item
            if value:
                nested_item_class = capitalize_first_letter(json_key)
                nested_mapper = generate_mapper_extensions(
                    nested_item_class,
                    value[0],
                    res_prefix,
                )
                nested_mappers += nested_mapper

                # Generate mapping with null-safe list mapping
                mapping_fields.append(
                    f"{field_name}: {field_name}?.map((final {nested_item_class}{suffix}Dto? e) => e?.mapToEntity()).toList()"
                )
            else:
                # Empty list - direct assignment
                mapping_fields.append(f"{field_name}: {field_name}")

        elif isinstance(value, dict):
            # Nested object - call mapToEntity()
            nested_class = capitalize_first_letter(json_key)
            nested_mapper = generate_mapper_extensions(
                nested_class,
                value,
                res_prefix,
            )
            nested_mappers += nested_mapper
            mapping_fields.append(f"{field_name}: {field_name}?.mapToEntity()")
        else:
            # Primitive - direct assignment
            mapping_fields.append(f"{field_name}: {field_name}")

    # Build extension
    code_string += f"extension {extension_name} on {dto_class} {{\n"
    code_string += f"  {entity_class} mapToEntity() {{\n"
    code_string += f"    return {entity_class}(\n"
    for mapping_field in mapping_fields:
        code_string += f"      {mapping_field},\n"
    code_string += "    );\n"
    code_string += "  }\n"
    code_string += "}\n\n"

    # Append nested mappers
    code_string += nested_mappers

    return code_string


def _generate_primitive_dto_class(
    full_class_name: str,
    json_data: Any,
    consider_final_fields: bool,
    consider_nullable: bool,
    include_from_json: bool,
    include_to_json: bool,
) -> str:
    """Generate wrapper DTO class for primitive JSON values."""
    dart_type = get_dart_type(json_data)
    nullable_suffix = "?" if consider_nullable else ""
    final_keyword = "final " if consider_final_fields else ""

    code = f"class {full_class_name} {{\n"
    code += f"  {full_class_name}({{\n"
    code += "    this.value,\n"
    code += "  });\n\n"

    if include_from_json:
        code += f"  factory {full_class_name}.fromJson(final Map<String, dynamic> json) => {full_class_name}(\n"
        code += "    value: json['value'],\n"
        code += "  );\n\n"

    if include_to_json:
        code += "  Map<String, dynamic> toJson() {\n"
        code += "    return <String, dynamic>{\n"
        code += "      'value': value,\n"
        code += "    };\n"
        code += "  }\n\n"

    code += f"  {final_keyword}{dart_type}{nullable_suffix} value;\n"
    code += "}\n\n"

    return code
