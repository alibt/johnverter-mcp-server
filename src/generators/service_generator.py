"""
Service generator for creating complete Clean Architecture service layers.

This module generates 7 layers of Clean Architecture for API integration:
1. Service (Abstract) - Defines API methods
2. Service Implementation - Implements API calls using Dio
3. Remote Data Source (Abstract) - Defines data fetching interface
4. Remote Data Source Implementation - Implements data fetching with error handling
5. Repository (Abstract) - Defines domain data interface
6. Repository Implementation - Implements domain data access
7. Use Case - Implements business logic operations
"""

from typing import Optional
from src.utils.string_utils import capitalize_first_letter, first_letter_to_lower_case, to_camel_case
from src.utils.request_type import RequestType


def generate_service_class(
    request_name: str,
    service_class_name: str,
    generate_classes: bool,
    has_request_dto: bool,
    request_dto_class: Optional[str] = None,
) -> str:
    """
    Generate abstract Service class that defines the API method signature.

    Args:
        request_name: Name of the request method (e.g., "getUser", "createPost")
        service_class_name: Name of the service (e.g., "User", "Product")
        generate_classes: If True, generates full class; if False, generates only method
        has_request_dto: Whether request has a DTO parameter
        request_dto_class: Name of request DTO class (required if has_request_dto is True)

    Returns:
        Generated Dart code as string

    Examples:
        >>> generate_service_class("getUser", "User", True, True, "GetUserReqDto")
        'abstract class UserService extends ApiService {...}'
    """
    # Build method name (camelCase)
    method_name = to_camel_case(request_name)

    # Build parameter string
    param_string = ""
    if has_request_dto and request_dto_class:
        param_name = first_letter_to_lower_case(request_dto_class.replace("Dto", ""))
        param_string = f"\n    final {request_dto_class} {param_name},"

    # Build method signature
    method = f"""  Future<Response<dynamic>> {method_name}({param_string}
  );"""

    # Return method only if not generating full class
    if not generate_classes:
        return method

    # Generate full class
    class_name = f"{capitalize_first_letter(service_class_name)}Service"

    return f"""abstract class {class_name} extends ApiService {{
  {class_name}(super.dio);

{method}
}}"""


def generate_service_impl_class(
    has_named_dio: bool,
    dio_name_tag: Optional[str],
    service_class_name: str,
    generate_classes: bool,
    method_name: str,
    url: str,
    http_method: str,
    has_request_dto: bool,
    request_dto_class: Optional[str] = None,
) -> str:
    """
    Generate Service implementation that makes actual HTTP requests.

    Args:
        has_named_dio: Whether to use named Dio instance
        dio_name_tag: Name tag for Dio (e.g., "authenticated")
        service_class_name: Name of the service
        generate_classes: If True, generates full class; if False, generates only method
        method_name: Name of the method (e.g., "getUser")
        url: API endpoint URL (e.g., "/api/users/{id}")
        http_method: HTTP method (e.g., "get", "post")
        has_request_dto: Whether request has a DTO
        request_dto_class: Name of request DTO class

    Returns:
        Generated Dart code as string

    Examples:
        >>> generate_service_impl_class(False, None, "User", True, "getUser",
        ...                             "/api/users", "get", True, "GetUserReqDto")
        '@LazySingleton(as: UserService)\\nclass UserServiceImpl extends UserService {...}'
    """
    # Build method name (camelCase)
    method = to_camel_case(method_name)

    # Build parameter string
    param_string = ""
    param_name = ""
    if has_request_dto and request_dto_class:
        param_name = first_letter_to_lower_case(request_dto_class.replace("Dto", ""))
        param_string = f"\n    final {request_dto_class} {param_name},"

    # Build request method call
    req_dto_param = ""
    if has_request_dto:
        req_dto_param = f"\n      reqDto: {param_name},"

    # Build method implementation
    method_impl = f"""  @override
  Future<Response<dynamic>> {method}({param_string}
  ) {{
    return request(
      url: '{url}',
      method: HttpMethodType.{http_method},{req_dto_param}
    );
  }}"""

    # Return method only if not generating full class
    if not generate_classes:
        return method_impl

    # Build constructor parameter
    dio_param = "@Named('{}') super.dio".format(dio_name_tag) if has_named_dio and dio_name_tag else "super.dio"

    # Generate full class
    class_name = f"{capitalize_first_letter(service_class_name)}Service"
    impl_class_name = f"{class_name}Impl"

    return f"""@LazySingleton(as: {class_name})
class {impl_class_name} extends {class_name} {{
  {impl_class_name}({dio_param});

{method_impl}
}}"""


def generate_remote_data_source_class(
    service_class_name: str,
    generate_classes: bool,
    has_entity_wrapper: bool,
    entity_wrapper: str,
    request_name: str,
    response_class_name: str,
    request_body: str,
    request_type: RequestType,
) -> str:
    """
    Generate abstract RemoteDataSource that defines the data fetching interface.

    Args:
        service_class_name: Name of the service
        generate_classes: If True, generates full class; if False, generates only method
        has_entity_wrapper: Whether to wrap response in result type
        entity_wrapper: Name of wrapper (e.g., "AppResult")
        request_name: Name of the request method
        response_class_name: Name of response class (without Entity suffix)
        request_body: Request body JSON string (used to determine if params exist)
        request_type: Type of request (empty, single, list, list with pages)

    Returns:
        Generated Dart code as string

    Examples:
        >>> generate_remote_data_source_class("User", True, True, "AppResult",
        ...                                   "getUser", "GetUser", "{}", RequestType.REQUEST)
        'abstract class UserRemoteDataSource {...}'
    """
    # Build method name
    method_name = to_camel_case(request_name)

    # Determine if has parameters
    has_params = request_body and request_body.strip() and request_body.strip() != "{}"

    # Build parameter string
    param_string = ""
    if has_params:
        req_dto_name = f"{capitalize_first_letter(request_name)}ReqDto"
        param_name = first_letter_to_lower_case(req_dto_name.replace("Dto", ""))
        param_string = f"\n    final {req_dto_name} {param_name},"

    # Build return type based on request_type
    entity_name = f"{capitalize_first_letter(response_class_name)}ResEntity"

    if request_type == RequestType.EMPTY_REQUEST:
        return_type = "Future<dynamic>"
    elif request_type == RequestType.LIST_REQUEST or request_type == RequestType.LIST_WITH_PAGES_REQUEST:
        if has_entity_wrapper:
            return_type = f"Future<{entity_wrapper}<List<{entity_name}?>>>"
        else:
            return_type = f"Future<List<{entity_name}?>>"
    else:  # REQUEST
        if has_entity_wrapper:
            return_type = f"Future<{entity_wrapper}<{entity_name}?>>"
        else:
            return_type = f"Future<{entity_name}?>"

    # Build method signature
    method = f"""  {return_type} {method_name}({param_string}
  );"""

    # Return method only if not generating full class
    if not generate_classes:
        return method

    # Generate full class
    class_name = f"{capitalize_first_letter(service_class_name)}RemoteDataSource"

    return f"""abstract class {class_name} {{
{method}
}}"""


def generate_remote_data_source_impl_class(
    request_name: str,
    request_type: RequestType,
    request_body: str,
    has_entity_wrapper: bool,
    entity_wrapper: str,
    response_class_name: str,
    service_class_name: str,
    generate_classes: bool,
    has_request_dto: bool,
    request_dto_class_name: Optional[str] = None,
    response_dto_class_name: Optional[str] = None,
) -> str:
    """
    Generate RemoteDataSource implementation that handles HTTP responses and transforms DTOs to Entities.

    Args:
        request_name: Name of the request method
        request_type: Type of request (empty, single, list, list with pages)
        request_body: Request body JSON string
        has_entity_wrapper: Whether to wrap response in result type
        entity_wrapper: Name of wrapper (e.g., "AppResult")
        response_class_name: Name of response class (without Dto/Entity suffix)
        service_class_name: Name of the service
        generate_classes: If True, generates full class; if False, generates only method
        has_request_dto: Whether request has a DTO
        request_dto_class_name: Name of request DTO class
        response_dto_class_name: Name of response DTO class

    Returns:
        Generated Dart code as string

    Examples:
        >>> generate_remote_data_source_impl_class("getUser", RequestType.REQUEST, "{}",
        ...                                        True, "AppResult", "GetUser", "User", True, True,
        ...                                        "GetUserReqDto", "GetUserResDto")
        '@LazySingleton(as: UserRemoteDataSource)\\nclass UserRemoteDataSourceImpl ...'
    """
    # Build method name
    method_name = to_camel_case(request_name)

    # Determine if has parameters
    has_params = request_body and request_body.strip() and request_body.strip() != "{}"

    # Build parameter string
    param_string = ""
    param_name = ""
    if has_params and has_request_dto and request_dto_class_name:
        param_name = first_letter_to_lower_case(request_dto_class_name.replace("Dto", ""))
        param_string = f"\n    final {request_dto_class_name} {param_name},"

    # Build entity and DTO names
    entity_name = f"{capitalize_first_letter(response_class_name)}ResEntity"
    dto_name = response_dto_class_name or f"{capitalize_first_letter(response_class_name)}ResDto"

    # Build return type based on request_type
    if request_type == RequestType.EMPTY_REQUEST:
        return_type = "Future<dynamic>"
    elif request_type == RequestType.LIST_REQUEST or request_type == RequestType.LIST_WITH_PAGES_REQUEST:
        if has_entity_wrapper:
            return_type = f"Future<{entity_wrapper}<List<{entity_name}?>>>"
        else:
            return_type = f"Future<List<{entity_name}?>>"
    else:  # REQUEST
        if has_entity_wrapper:
            return_type = f"Future<{entity_wrapper}<{entity_name}?>>"
        else:
            return_type = f"Future<{entity_name}?>"

    # Build service call
    service_call_param = f"({param_name})" if has_params else "()"
    service_field = f"_{first_letter_to_lower_case(service_class_name)}Service"

    # Build method body based on request_type
    if request_type == RequestType.EMPTY_REQUEST:
        method_body = f"""    return emptyRequest(
      request: () async => await {service_field}.{method_name}{service_call_param},
    );"""
    elif request_type == RequestType.LIST_REQUEST:
        method_body = f"""    return listRequest<{entity_name}, {dto_name}>(
      fromJson: (final Map<String, dynamic>? map) => {dto_name}.fromJson(map),
      request: () async => await {service_field}.{method_name}{service_call_param},
      mapper: (final {dto_name}? response) => response?.mapToEntity(),
    );"""
    elif request_type == RequestType.LIST_WITH_PAGES_REQUEST:
        method_body = f"""    return listRequestWithPages<{entity_name}, {dto_name}>(
      fromJson: (final Map<String, dynamic>? map) => {dto_name}.fromJson(map),
      request: () async => await {service_field}.{method_name}{service_call_param},
      mapper: (final {dto_name}? response) => response?.mapToEntity(),
    );"""
    else:  # REQUEST
        method_body = f"""    return request<{entity_name}, {dto_name}>(
      fromJson: (final Map<String, dynamic>? map) => {dto_name}.fromJson(map),
      request: () async => await {service_field}.{method_name}{service_call_param},
      mapper: (final {dto_name}? response) => response?.mapToEntity(),
    );"""

    # Build method implementation
    method_impl = f"""  @override
  {return_type} {method_name}({param_string}
  ) async {{
{method_body}
  }}"""

    # Return method only if not generating full class
    if not generate_classes:
        return method_impl

    # Generate full class
    abstract_class = f"{capitalize_first_letter(service_class_name)}RemoteDataSource"
    impl_class_name = f"{abstract_class}Impl"
    service_class = f"{capitalize_first_letter(service_class_name)}Service"

    return f"""@LazySingleton(as: {abstract_class})
class {impl_class_name} extends BaseRemoteDataSource
    implements {abstract_class} {{
  {impl_class_name}(this.{service_field});

  final {service_class} {service_field};

{method_impl}
}}"""


def generate_repository_class(
    service_class_name: str,
    generate_classes: bool,
    has_entity_wrapper: bool,
    entity_wrapper: str,
    request_name: str,
    response_class_name: str,
    request_body: str,
    request_type: RequestType,
) -> str:
    """
    Generate abstract Repository that defines the domain data interface.

    Args:
        service_class_name: Name of the service
        generate_classes: If True, generates full class; if False, generates only method
        has_entity_wrapper: Whether to wrap response in result type
        entity_wrapper: Name of wrapper (e.g., "AppResult")
        request_name: Name of the request method
        response_class_name: Name of response class (without Entity suffix)
        request_body: Request body JSON string (used to determine if params exist)
        request_type: Type of request (empty, single, list, list with pages)

    Returns:
        Generated Dart code as string

    Examples:
        >>> generate_repository_class("User", True, True, "AppResult",
        ...                           "getUser", "GetUser", "{\"id\": 1}", RequestType.REQUEST)
        'abstract class UserRepository {...}'
    """
    # Build method name
    method_name = to_camel_case(request_name)

    # Determine if has parameters
    has_params = request_body and request_body.strip() and request_body.strip() != "{}"

    # Build parameter string (Repository uses named parameters with Entities)
    param_string = ""
    if has_params:
        req_entity_name = f"{capitalize_first_letter(request_name)}ReqEntity"
        param_name = first_letter_to_lower_case(req_entity_name.replace("Entity", ""))
        param_string = f"({{\n    required final {req_entity_name} {param_name},\n  }})"
    else:
        param_string = "()"

    # Build return type based on request_type
    entity_name = f"{capitalize_first_letter(response_class_name)}ResEntity"

    if request_type == RequestType.EMPTY_REQUEST:
        return_type = "Future<dynamic>"
    elif request_type == RequestType.LIST_REQUEST or request_type == RequestType.LIST_WITH_PAGES_REQUEST:
        if has_entity_wrapper:
            return_type = f"Future<{entity_wrapper}<List<{entity_name}?>>>"
        else:
            return_type = f"Future<List<{entity_name}?>>"
    else:  # REQUEST
        if has_entity_wrapper:
            return_type = f"Future<{entity_wrapper}<{entity_name}?>>"
        else:
            return_type = f"Future<{entity_name}?>"

    # Build method signature
    method = f"""  {return_type} {method_name}{param_string};"""

    # Return method only if not generating full class
    if not generate_classes:
        return method

    # Generate full class
    class_name = f"{capitalize_first_letter(service_class_name)}Repository"

    return f"""abstract class {class_name} {{
{method}
}}"""


def generate_repository_impl_class(
    service_class_name: str,
    generate_classes: bool,
    has_entity_wrapper: bool,
    entity_wrapper: str,
    request_name: str,
    response_class_name: str,
    request_body: str,
    request_query_params: str,
    request_type: RequestType,
) -> str:
    """
    Generate Repository implementation that bridges domain and data layers.

    Args:
        service_class_name: Name of the service
        generate_classes: If True, generates full class; if False, generates only method
        has_entity_wrapper: Whether to wrap response in result type
        entity_wrapper: Name of wrapper (e.g., "AppResult")
        request_name: Name of the request method
        response_class_name: Name of response class (without Entity suffix)
        request_body: Request body JSON string (used to determine if params exist)
        request_query_params: Query parameters (used to determine if params exist)
        request_type: Type of request (empty, single, list, list with pages)

    Returns:
        Generated Dart code as string

    Examples:
        >>> generate_repository_impl_class("User", True, True, "AppResult",
        ...                                "getUser", "GetUser", "{\"id\": 1}", "", RequestType.REQUEST)
        '@LazySingleton(as: UserRepository)\\nclass UserRepositoryImpl ...'
    """
    # Build method name
    method_name = to_camel_case(request_name)

    # Determine if has parameters (check both body and query params)
    has_body_params = request_body and request_body.strip() and request_body.strip() != "{}"
    has_query = request_query_params and request_query_params.strip() and request_query_params.strip() != "{}"
    has_params = has_body_params or has_query

    # Build parameter string (Repository uses named parameters with Entities)
    param_string = ""
    param_name = ""
    data_source_call_param = "()"

    if has_params:
        req_entity_name = f"{capitalize_first_letter(request_name)}ReqEntity"
        param_name = first_letter_to_lower_case(req_entity_name.replace("Entity", ""))
        param_string = f"({{\n    required final {req_entity_name} {param_name},\n  }})"
        data_source_call_param = f"(\n      {param_name}.mapToDto(),\n    )"

    # Build return type based on request_type
    entity_name = f"{capitalize_first_letter(response_class_name)}ResEntity"

    if request_type == RequestType.EMPTY_REQUEST:
        return_type = "Future<dynamic>"
    elif request_type == RequestType.LIST_REQUEST or request_type == RequestType.LIST_WITH_PAGES_REQUEST:
        if has_entity_wrapper:
            return_type = f"Future<{entity_wrapper}<List<{entity_name}?>>>"
        else:
            return_type = f"Future<List<{entity_name}?>>"
    else:  # REQUEST
        if has_entity_wrapper:
            return_type = f"Future<{entity_wrapper}<{entity_name}?>>"
        else:
            return_type = f"Future<{entity_name}?>"

    # Build remote data source field and call
    data_source_field = f"_{first_letter_to_lower_case(service_class_name)}RemoteDataSource"

    # Build method implementation
    method_impl = f"""  @override
  {return_type} {method_name}{param_string} async {{
    final result = await {data_source_field}.{method_name}{data_source_call_param};
    return result;
  }}"""

    # Return method only if not generating full class
    if not generate_classes:
        return method_impl

    # Generate full class
    abstract_class = f"{capitalize_first_letter(service_class_name)}Repository"
    impl_class_name = f"{abstract_class}Impl"
    data_source_class = f"{capitalize_first_letter(service_class_name)}RemoteDataSource"

    return f"""@LazySingleton(as: {abstract_class})
class {impl_class_name} implements {abstract_class} {{
  {impl_class_name}(
    this.{data_source_field},
  );
  final {data_source_class} {data_source_field};

{method_impl}
}}"""


def generate_use_case_class(
    service_class_name: str,
    generate_classes: bool,
    has_entity_wrapper: bool,
    entity_wrapper: str,
    request_name: str,
    response_class_name: str,
    request_body: str,
    request_query_params: str,
    path_variable: str,
    request_type: RequestType,
) -> str:
    """
    Generate Use Case that implements business logic and orchestrates repository calls.

    Args:
        service_class_name: Name of the service
        generate_classes: If True, generates full class; if False, generates only method (not used for UseCase)
        has_entity_wrapper: Whether to wrap response in result type
        entity_wrapper: Name of wrapper (e.g., "AppResult")
        request_name: Name of the request method
        response_class_name: Name of response class (without Entity suffix)
        request_body: Request body JSON string (used to determine if params exist)
        request_query_params: Query parameters (used to determine if params exist)
        path_variable: Path variables (used to determine if params exist)
        request_type: Type of request (empty, single, list, list with pages)

    Returns:
        Generated Dart code as string

    Examples:
        >>> generate_use_case_class("User", True, True, "AppResult",
        ...                         "getUser", "GetUser", "{\"id\": 1}", "", "", RequestType.REQUEST)
        '@lazySingleton\\nclass GetUserUseCase implements BaseUseCase<...> {...}'
    """
    # Build use case class name
    use_case_class_name = f"{capitalize_first_letter(request_name)}UseCase"
    method_name = to_camel_case(request_name)

    # Determine if has parameters (check body, query, and path params)
    has_body_params = request_body and request_body.strip() and request_body.strip() != "{}"
    has_query = request_query_params and request_query_params.strip() and request_query_params.strip() != "{}"
    has_path = path_variable and path_variable.strip() and path_variable.strip() != "{}"
    has_params = has_body_params or has_query or has_path

    # Build entity names
    entity_name = f"{capitalize_first_letter(response_class_name)}ResEntity"
    req_entity_name = f"{capitalize_first_letter(request_name)}ReqEntity"

    # Determine base use case type and build return type
    has_response = request_type != RequestType.EMPTY_REQUEST

    if request_type == RequestType.LIST_REQUEST or request_type == RequestType.LIST_WITH_PAGES_REQUEST:
        if has_entity_wrapper:
            response_type = f"{entity_wrapper}<List<{entity_name}?>>"
        else:
            response_type = f"List<{entity_name}?>"
    elif request_type == RequestType.EMPTY_REQUEST:
        response_type = "dynamic"
    else:  # REQUEST
        if has_entity_wrapper:
            response_type = f"{entity_wrapper}<{entity_name}?>"
        else:
            response_type = f"{entity_name}?"

    # Determine base class
    if has_response:
        if has_params:
            base_class = f"BaseUseCase<{response_type}, {req_entity_name}>"
        else:
            base_class = f"BaseUseCaseNoParams<{response_type}>"
    else:  # No response
        if has_params:
            base_class = f"BaseUseCaseNoResponse<dynamic, {req_entity_name}>"
        else:
            base_class = "BaseUseCaseNoResponseNoParams"

    # Build execute method parameters
    execute_param_string = ""
    repository_call_param = ""

    if has_params:
        param_name = first_letter_to_lower_case(req_entity_name.replace("Entity", ""))
        execute_param_string = f"\n    final {req_entity_name} {param_name},"
        repository_call_param = f"\n      {param_name}: {param_name},"

    # Build repository field and call
    repository_field = f"_{first_letter_to_lower_case(service_class_name)}Repository"

    # Build repository method call
    if has_params:
        repository_call = f"""{repository_field}.{method_name}({{{repository_call_param}
    }}"""
    else:
        repository_call = f"{repository_field}.{method_name}()"

    # Build return type for execute method
    execute_return_type = f"Future<{entity_wrapper}<{response_type}>>" if has_entity_wrapper and request_type != RequestType.EMPTY_REQUEST else f"Future<{response_type}>"

    # Adjust return type for empty request
    if request_type == RequestType.EMPTY_REQUEST:
        if has_entity_wrapper:
            execute_return_type = f"Future<{entity_wrapper}<dynamic>>"
        else:
            execute_return_type = "Future<dynamic>"

    # Generate full class
    repository_class = f"{capitalize_first_letter(service_class_name)}Repository"

    return f"""@lazySingleton
class {use_case_class_name} implements {base_class} {{
  {use_case_class_name}(this.{repository_field});
  final {repository_class} {repository_field};

  @override
  {execute_return_type} execute({execute_param_string}
  ) {{
    return {repository_call});
  }}
}}"""
