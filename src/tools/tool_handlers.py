"""
Tool handlers for Johnverter MCP Server.

This module implements the handler functions for each MCP tool.
Each handler receives arguments from Claude and calls the appropriate generator.
"""

import json
from typing import Any, Dict, List

from src.generators.response_generator import (
    generate_dto_class,
    generate_entity_class,
    generate_mapper_extensions,
)
from src.generators.request_generator import (
    generate_request_dto_class,
    generate_request_entity_class,
    generate_request_mapper_extensions,
)
from src.generators.service_generator import (
    generate_service_class,
    generate_service_impl_class,
    generate_remote_data_source_class,
    generate_remote_data_source_impl_class,
    generate_repository_class,
    generate_repository_impl_class,
    generate_use_case_class,
)
from src.utils.request_type import RequestType


def _parse_json_arg(value: Any) -> Any:
    """Helper to parse JSON string arguments."""
    if value is None:
        return None
    if isinstance(value, str):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return value
    return value


def _get_request_type(request_type_str: str) -> RequestType:
    """Convert string to RequestType enum."""
    mapping = {
        "emptyRequest": RequestType.EMPTY_REQUEST,
        "request": RequestType.REQUEST,
        "listRequest": RequestType.LIST_REQUEST,
        "listWithPagesRequest": RequestType.LIST_WITH_PAGES_REQUEST,
    }
    return mapping.get(request_type_str, RequestType.REQUEST)


# Response Generation Handlers

def handle_generate_dto(arguments: Dict[str, Any]) -> str:
    """Handle johnverter_generate_dto tool call."""
    class_name = arguments["class_name"]
    json_data = _parse_json_arg(arguments["json_data"])
    consider_final_fields = arguments.get("consider_final_fields", True)
    consider_nullable = arguments.get("consider_nullable", True)
    include_from_json = arguments.get("include_from_json", True)
    include_to_json = arguments.get("include_to_json", False)
    res_prefix = arguments.get("res_prefix", True)

    result = generate_dto_class(
        class_name=class_name,
        json_data=json_data,
        consider_final_fields=consider_final_fields,
        consider_nullable=consider_nullable,
        include_from_json=include_from_json,
        include_to_json=include_to_json,
        res_prefix=res_prefix,
    )

    return result


def handle_generate_entity(arguments: Dict[str, Any]) -> str:
    """Handle johnverter_generate_entity tool call."""
    class_name = arguments["class_name"]
    json_data = _parse_json_arg(arguments["json_data"])
    consider_final_fields = arguments.get("consider_final_fields", True)
    consider_nullable = arguments.get("consider_nullable", True)
    res_prefix = arguments.get("res_prefix", True)

    result = generate_entity_class(
        class_name=class_name,
        json_data=json_data,
        consider_final_fields=consider_final_fields,
        consider_nullable=consider_nullable,
        res_prefix=res_prefix,
    )

    return result


def handle_generate_mapper(arguments: Dict[str, Any]) -> str:
    """Handle johnverter_generate_mapper tool call."""
    class_name = arguments["class_name"]
    json_data = _parse_json_arg(arguments["json_data"])
    res_prefix = arguments.get("res_prefix", True)

    result = generate_mapper_extensions(
        class_name=class_name,
        json_data=json_data,
        res_prefix=res_prefix,
    )

    return result


# Request Generation Handlers

def handle_generate_request_dto(arguments: Dict[str, Any]) -> str:
    """Handle johnverter_generate_request_dto tool call."""
    class_name = arguments["class_name"]
    json_map = _parse_json_arg(arguments.get("json_map"))
    consider_final_fields = arguments.get("consider_final_fields", True)
    consider_nullable = arguments.get("consider_nullable", True)
    req_prefix = arguments.get("req_prefix", True)
    query_params_map = _parse_json_arg(arguments.get("query_params_map"))
    path_params_map = _parse_json_arg(arguments.get("path_params_map"))
    body_params_map = _parse_json_arg(arguments.get("body_params_map"))

    result = generate_request_dto_class(
        class_name=class_name,
        json_map=json_map,
        consider_final_fields=consider_final_fields,
        consider_nullable=consider_nullable,
        req_prefix=req_prefix,
        query_params_map=query_params_map,
        path_params_map=path_params_map,
        body_params_map=body_params_map,
    )

    return result


def handle_generate_request_entity(arguments: Dict[str, Any]) -> str:
    """Handle johnverter_generate_request_entity tool call."""
    class_name = arguments["class_name"]
    json_map = _parse_json_arg(arguments.get("json_map"))
    consider_final_fields = arguments.get("consider_final_fields", True)
    consider_nullable = arguments.get("consider_nullable", True)
    req_prefix = arguments.get("req_prefix", True)
    query_params_map = _parse_json_arg(arguments.get("query_params_map"))
    path_params_map = _parse_json_arg(arguments.get("path_params_map"))
    body_params_map = _parse_json_arg(arguments.get("body_params_map"))

    result = generate_request_entity_class(
        class_name=class_name,
        json_map=json_map,
        consider_final_fields=consider_final_fields,
        consider_nullable=consider_nullable,
        req_prefix=req_prefix,
        query_params_map=query_params_map,
        path_params_map=path_params_map,
        body_params_map=body_params_map,
    )

    return result


def handle_generate_request_mapper(arguments: Dict[str, Any]) -> str:
    """Handle johnverter_generate_request_mapper tool call."""
    class_name = arguments["class_name"]
    json_map = _parse_json_arg(arguments.get("json_map"))
    req_prefix = arguments.get("req_prefix", True)
    query_params_map = _parse_json_arg(arguments.get("query_params_map"))
    path_params_map = _parse_json_arg(arguments.get("path_params_map"))
    body_params_map = _parse_json_arg(arguments.get("body_params_map"))

    result = generate_request_mapper_extensions(
        class_name=class_name,
        json_map=json_map,
        req_prefix=req_prefix,
        query_params_map=query_params_map,
        path_params_map=path_params_map,
        body_params_map=body_params_map,
    )

    return result


# Service Generation Handlers

def handle_generate_service(arguments: Dict[str, Any]) -> str:
    """Handle johnverter_generate_service tool call."""
    request_name = arguments["request_name"]
    service_class_name = arguments["service_class_name"]
    generate_classes = arguments.get("generate_classes", True)
    has_request_dto = arguments.get("has_request_dto", False)
    request_dto_class = arguments.get("request_dto_class")

    result = generate_service_class(
        request_name=request_name,
        service_class_name=service_class_name,
        generate_classes=generate_classes,
        has_request_dto=has_request_dto,
        request_dto_class=request_dto_class,
    )

    return result


def handle_generate_service_impl(arguments: Dict[str, Any]) -> str:
    """Handle johnverter_generate_service_impl tool call."""
    has_named_dio = arguments.get("has_named_dio", False)
    dio_name_tag = arguments.get("dio_name_tag")
    service_class_name = arguments["service_class_name"]
    generate_classes = arguments.get("generate_classes", True)
    method_name = arguments["method_name"]
    url = arguments["url"]
    http_method = arguments["http_method"]
    has_request_dto = arguments.get("has_request_dto", False)
    request_dto_class = arguments.get("request_dto_class")

    result = generate_service_impl_class(
        has_named_dio=has_named_dio,
        dio_name_tag=dio_name_tag,
        service_class_name=service_class_name,
        generate_classes=generate_classes,
        method_name=method_name,
        url=url,
        http_method=http_method,
        has_request_dto=has_request_dto,
        request_dto_class=request_dto_class,
    )

    return result


def handle_generate_remote_data_source(arguments: Dict[str, Any]) -> str:
    """Handle johnverter_generate_remote_data_source tool call."""
    service_class_name = arguments["service_class_name"]
    generate_classes = arguments.get("generate_classes", True)
    has_entity_wrapper = arguments.get("has_entity_wrapper", True)
    entity_wrapper = arguments.get("entity_wrapper", "AppResult")
    request_name = arguments["request_name"]
    response_class_name = arguments["response_class_name"]
    request_body = arguments.get("request_body", "")
    request_type = _get_request_type(arguments.get("request_type", "request"))

    result = generate_remote_data_source_class(
        service_class_name=service_class_name,
        generate_classes=generate_classes,
        has_entity_wrapper=has_entity_wrapper,
        entity_wrapper=entity_wrapper,
        request_name=request_name,
        response_class_name=response_class_name,
        request_body=request_body,
        request_type=request_type,
    )

    return result


def handle_generate_remote_data_source_impl(arguments: Dict[str, Any]) -> str:
    """Handle johnverter_generate_remote_data_source_impl tool call."""
    request_name = arguments["request_name"]
    request_type = _get_request_type(arguments.get("request_type", "request"))
    request_body = arguments.get("request_body", "")
    has_entity_wrapper = arguments.get("has_entity_wrapper", True)
    entity_wrapper = arguments.get("entity_wrapper", "AppResult")
    response_class_name = arguments["response_class_name"]
    service_class_name = arguments["service_class_name"]
    generate_classes = arguments.get("generate_classes", True)
    has_request_dto = arguments.get("has_request_dto", False)
    request_dto_class_name = arguments.get("request_dto_class_name")
    response_dto_class_name = arguments.get("response_dto_class_name")

    result = generate_remote_data_source_impl_class(
        request_name=request_name,
        request_type=request_type,
        request_body=request_body,
        has_entity_wrapper=has_entity_wrapper,
        entity_wrapper=entity_wrapper,
        response_class_name=response_class_name,
        service_class_name=service_class_name,
        generate_classes=generate_classes,
        has_request_dto=has_request_dto,
        request_dto_class_name=request_dto_class_name,
        response_dto_class_name=response_dto_class_name,
    )

    return result


def handle_generate_repository(arguments: Dict[str, Any]) -> str:
    """Handle johnverter_generate_repository tool call."""
    service_class_name = arguments["service_class_name"]
    generate_classes = arguments.get("generate_classes", True)
    has_entity_wrapper = arguments.get("has_entity_wrapper", True)
    entity_wrapper = arguments.get("entity_wrapper", "AppResult")
    request_name = arguments["request_name"]
    response_class_name = arguments["response_class_name"]
    request_body = arguments.get("request_body", "")
    request_type = _get_request_type(arguments.get("request_type", "request"))

    result = generate_repository_class(
        service_class_name=service_class_name,
        generate_classes=generate_classes,
        has_entity_wrapper=has_entity_wrapper,
        entity_wrapper=entity_wrapper,
        request_name=request_name,
        response_class_name=response_class_name,
        request_body=request_body,
        request_type=request_type,
    )

    return result


def handle_generate_repository_impl(arguments: Dict[str, Any]) -> str:
    """Handle johnverter_generate_repository_impl tool call."""
    service_class_name = arguments["service_class_name"]
    generate_classes = arguments.get("generate_classes", True)
    has_entity_wrapper = arguments.get("has_entity_wrapper", True)
    entity_wrapper = arguments.get("entity_wrapper", "AppResult")
    request_name = arguments["request_name"]
    response_class_name = arguments["response_class_name"]
    request_body = arguments.get("request_body", "")
    request_query_params = arguments.get("request_query_params", "")
    request_type = _get_request_type(arguments.get("request_type", "request"))

    result = generate_repository_impl_class(
        service_class_name=service_class_name,
        generate_classes=generate_classes,
        has_entity_wrapper=has_entity_wrapper,
        entity_wrapper=entity_wrapper,
        request_name=request_name,
        response_class_name=response_class_name,
        request_body=request_body,
        request_query_params=request_query_params,
        request_type=request_type,
    )

    return result


def handle_generate_use_case(arguments: Dict[str, Any]) -> str:
    """Handle johnverter_generate_use_case tool call."""
    service_class_name = arguments["service_class_name"]
    generate_classes = arguments.get("generate_classes", True)
    has_entity_wrapper = arguments.get("has_entity_wrapper", True)
    entity_wrapper = arguments.get("entity_wrapper", "AppResult")
    request_name = arguments["request_name"]
    response_class_name = arguments["response_class_name"]
    request_body = arguments.get("request_body", "")
    request_query_params = arguments.get("request_query_params", "")
    path_variable = arguments.get("path_variable", "")
    request_type = _get_request_type(arguments.get("request_type", "request"))

    result = generate_use_case_class(
        service_class_name=service_class_name,
        generate_classes=generate_classes,
        has_entity_wrapper=has_entity_wrapper,
        entity_wrapper=entity_wrapper,
        request_name=request_name,
        response_class_name=response_class_name,
        request_body=request_body,
        request_query_params=request_query_params,
        path_variable=path_variable,
        request_type=request_type,
    )

    return result


def handle_generate_complete_stack(arguments: Dict[str, Any]) -> str:
    """Handle johnverter_generate_complete_stack tool call.

    Generates all 7 service layers plus DTOs, Entities, and Mappers.
    """
    service_class_name = arguments["service_class_name"]
    request_name = arguments["request_name"]
    url = arguments["url"]
    http_method = arguments["http_method"]
    request_body = arguments.get("request_body", "")
    response_json = _parse_json_arg(arguments["response_json"])
    request_type = _get_request_type(arguments.get("request_type", "request"))
    has_named_dio = arguments.get("has_named_dio", False)
    dio_name_tag = arguments.get("dio_name_tag")
    query_params = arguments.get("query_params", "")
    path_params = arguments.get("path_params", "")

    # Determine class names
    from src.utils.string_utils import capitalize_first_letter

    response_class_base = capitalize_first_letter(request_name)
    request_class_base = capitalize_first_letter(request_name)

    has_request_params = bool(request_body or query_params or path_params)

    output_parts = []

    # 1. Generate Response DTO
    output_parts.append("// ===== RESPONSE DTO =====")
    response_dto = generate_dto_class(
        class_name=response_class_base,
        json_data=response_json,
        consider_final_fields=True,
        consider_nullable=True,
        include_from_json=True,
        include_to_json=False,
        res_prefix=True,
    )
    output_parts.append(response_dto)
    output_parts.append("")

    # 2. Generate Response Entity
    output_parts.append("// ===== RESPONSE ENTITY =====")
    response_entity = generate_entity_class(
        class_name=response_class_base,
        json_data=response_json,
        consider_final_fields=True,
        consider_nullable=True,
        res_prefix=True,
    )
    output_parts.append(response_entity)
    output_parts.append("")

    # 3. Generate Response Mapper
    output_parts.append("// ===== RESPONSE MAPPER =====")
    response_mapper = generate_mapper_extensions(
        class_name=response_class_base,
        json_data=response_json,
        res_prefix=True,
    )
    output_parts.append(response_mapper)
    output_parts.append("")

    # 4. Generate Request DTO/Entity/Mapper if needed
    if has_request_params:
        output_parts.append("// ===== REQUEST DTO =====")
        request_dto = generate_request_dto_class(
            class_name=request_class_base,
            json_map=_parse_json_arg(request_body) if request_body else None,
            consider_final_fields=True,
            consider_nullable=True,
            req_prefix=True,
            query_params_map=_parse_json_arg(query_params) if query_params else None,
            path_params_map=_parse_json_arg(path_params) if path_params else None,
        )
        output_parts.append(request_dto)
        output_parts.append("")

        output_parts.append("// ===== REQUEST ENTITY =====")
        request_entity = generate_request_entity_class(
            class_name=request_class_base,
            json_map=_parse_json_arg(request_body) if request_body else None,
            consider_final_fields=True,
            consider_nullable=True,
            req_prefix=True,
            query_params_map=_parse_json_arg(query_params) if query_params else None,
            path_params_map=_parse_json_arg(path_params) if path_params else None,
        )
        output_parts.append(request_entity)
        output_parts.append("")

        output_parts.append("// ===== REQUEST MAPPER =====")
        request_mapper = generate_request_mapper_extensions(
            class_name=request_class_base,
            json_map=_parse_json_arg(request_body) if request_body else None,
            req_prefix=True,
            query_params_map=_parse_json_arg(query_params) if query_params else None,
            path_params_map=_parse_json_arg(path_params) if path_params else None,
        )
        output_parts.append(request_mapper)
        output_parts.append("")

    # 5. Generate Service (abstract)
    output_parts.append("// ===== SERVICE (ABSTRACT) =====")
    service = generate_service_class(
        request_name=request_name,
        service_class_name=service_class_name,
        generate_classes=True,
        has_request_dto=has_request_params,
        request_dto_class=f"{request_class_base}ReqDto" if has_request_params else None,
    )
    output_parts.append(service)
    output_parts.append("")

    # 6. Generate Service Implementation
    output_parts.append("// ===== SERVICE IMPLEMENTATION =====")
    service_impl = generate_service_impl_class(
        has_named_dio=has_named_dio,
        dio_name_tag=dio_name_tag,
        service_class_name=service_class_name,
        generate_classes=True,
        method_name=request_name,
        url=url,
        http_method=http_method,
        has_request_dto=has_request_params,
        request_dto_class=f"{request_class_base}ReqDto" if has_request_params else None,
    )
    output_parts.append(service_impl)
    output_parts.append("")

    # 7. Generate RemoteDataSource (abstract)
    output_parts.append("// ===== REMOTE DATA SOURCE (ABSTRACT) =====")
    data_source = generate_remote_data_source_class(
        service_class_name=service_class_name,
        generate_classes=True,
        has_entity_wrapper=True,
        entity_wrapper="AppResult",
        request_name=request_name,
        response_class_name=response_class_base,
        request_body=request_body,
        request_type=request_type,
    )
    output_parts.append(data_source)
    output_parts.append("")

    # 8. Generate RemoteDataSource Implementation
    output_parts.append("// ===== REMOTE DATA SOURCE IMPLEMENTATION =====")
    data_source_impl = generate_remote_data_source_impl_class(
        request_name=request_name,
        request_type=request_type,
        request_body=request_body,
        has_entity_wrapper=True,
        entity_wrapper="AppResult",
        response_class_name=response_class_base,
        service_class_name=service_class_name,
        generate_classes=True,
        has_request_dto=has_request_params,
        request_dto_class_name=f"{request_class_base}ReqDto" if has_request_params else None,
        response_dto_class_name=f"{response_class_base}ResDto",
    )
    output_parts.append(data_source_impl)
    output_parts.append("")

    # 9. Generate Repository (abstract)
    output_parts.append("// ===== REPOSITORY (ABSTRACT) =====")
    repository = generate_repository_class(
        service_class_name=service_class_name,
        generate_classes=True,
        has_entity_wrapper=True,
        entity_wrapper="AppResult",
        request_name=request_name,
        response_class_name=response_class_base,
        request_body=request_body,
        request_type=request_type,
    )
    output_parts.append(repository)
    output_parts.append("")

    # 10. Generate Repository Implementation
    output_parts.append("// ===== REPOSITORY IMPLEMENTATION =====")
    repository_impl = generate_repository_impl_class(
        service_class_name=service_class_name,
        generate_classes=True,
        has_entity_wrapper=True,
        entity_wrapper="AppResult",
        request_name=request_name,
        response_class_name=response_class_base,
        request_body=request_body,
        request_query_params=query_params,
        request_type=request_type,
    )
    output_parts.append(repository_impl)
    output_parts.append("")

    # 11. Generate UseCase
    output_parts.append("// ===== USE CASE =====")
    use_case = generate_use_case_class(
        service_class_name=service_class_name,
        generate_classes=True,
        has_entity_wrapper=True,
        entity_wrapper="AppResult",
        request_name=request_name,
        response_class_name=response_class_base,
        request_body=request_body,
        request_query_params=query_params,
        path_variable=path_params,
        request_type=request_type,
    )
    output_parts.append(use_case)

    return "\n".join(output_parts)


# Tool handler mapping
TOOL_HANDLERS = {
    "johnverter_generate_dto": handle_generate_dto,
    "johnverter_generate_entity": handle_generate_entity,
    "johnverter_generate_mapper": handle_generate_mapper,
    "johnverter_generate_request_dto": handle_generate_request_dto,
    "johnverter_generate_request_entity": handle_generate_request_entity,
    "johnverter_generate_request_mapper": handle_generate_request_mapper,
    "johnverter_generate_service": handle_generate_service,
    "johnverter_generate_service_impl": handle_generate_service_impl,
    "johnverter_generate_remote_data_source": handle_generate_remote_data_source,
    "johnverter_generate_remote_data_source_impl": handle_generate_remote_data_source_impl,
    "johnverter_generate_repository": handle_generate_repository,
    "johnverter_generate_repository_impl": handle_generate_repository_impl,
    "johnverter_generate_use_case": handle_generate_use_case,
    "johnverter_generate_complete_stack": handle_generate_complete_stack,
}
