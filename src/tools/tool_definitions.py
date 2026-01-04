"""
Tool definitions for Johnverter MCP Server.

This module defines all MCP tools exposed to Claude Code:
- 3 Response generation tools
- 3 Request generation tools
- 7 Service generation tools
- 1 Complete stack generation tool
"""

from typing import Dict, Any, List


# Response Generation Tools
GENERATE_DTO_TOOL = {
    "name": "johnverter_generate_dto",
    "description": """Generate a Dart DTO (Data Transfer Object) class from JSON.

DTOs are used for API communication and include:
- fromJson factory constructor for deserialization
- toJson method for serialization (optional)
- Nested class generation for complex JSON structures
- Support for lists and primitive types

Example usage:
Input JSON: {"id": 1, "name": "John", "email": "john@example.com"}
Output: Dart DTO class with fromJson/toJson methods""",
    "inputSchema": {
        "type": "object",
        "properties": {
            "class_name": {
                "type": "string",
                "description": "Base name for the DTO class (e.g., 'User'). Will generate 'UserResDto' or 'UserDto'"
            },
            "json_data": {
                "type": "string",
                "description": "JSON string or object to generate DTO from. Can be an object, array, or primitive value"
            },
            "consider_final_fields": {
                "type": "boolean",
                "description": "Add 'final' keyword to all fields (recommended for immutability)",
                "default": True
            },
            "consider_nullable": {
                "type": "boolean",
                "description": "Make all primitive fields nullable with '?' suffix",
                "default": True
            },
            "include_from_json": {
                "type": "boolean",
                "description": "Generate fromJson factory constructor for deserialization",
                "default": True
            },
            "include_to_json": {
                "type": "boolean",
                "description": "Generate toJson method for serialization",
                "default": False
            },
            "res_prefix": {
                "type": "boolean",
                "description": "Add 'Res' suffix to class name (UserResDto vs UserDto)",
                "default": True
            }
        },
        "required": ["class_name", "json_data"]
    }
}

GENERATE_ENTITY_TOOL = {
    "name": "johnverter_generate_entity",
    "description": """Generate a Dart Entity class for the domain layer from JSON structure.

Entities are pure domain objects with no serialization logic:
- No fromJson/toJson methods
- Clean domain representation
- Same structure as DTO but without JSON logic
- Used in business logic and use cases

Example usage:
Input JSON: {"id": 1, "name": "John"}
Output: Pure Dart entity class with just fields and constructor""",
    "inputSchema": {
        "type": "object",
        "properties": {
            "class_name": {
                "type": "string",
                "description": "Base name for the Entity class (e.g., 'User'). Will generate 'UserResEntity' or 'UserEntity'"
            },
            "json_data": {
                "type": "string",
                "description": "JSON string or object representing the entity structure"
            },
            "consider_final_fields": {
                "type": "boolean",
                "description": "Add 'final' keyword to all fields",
                "default": True
            },
            "consider_nullable": {
                "type": "boolean",
                "description": "Make all primitive fields nullable",
                "default": True
            },
            "res_prefix": {
                "type": "boolean",
                "description": "Add 'Res' suffix to class name",
                "default": True
            }
        },
        "required": ["class_name", "json_data"]
    }
}

GENERATE_MAPPER_TOOL = {
    "name": "johnverter_generate_mapper",
    "description": """Generate Dart mapper extension to convert DTO to Entity.

Creates an extension method on DTO class that maps all fields to the Entity:
- Handles nested objects recursively
- Maps lists of objects
- Preserves null safety
- Clean separation between data and domain layers

Example usage:
For UserResDto -> UserResEntity
Generates: extension UserResDtoX on UserResDto { UserResEntity mapToEntity() {...} }""",
    "inputSchema": {
        "type": "object",
        "properties": {
            "class_name": {
                "type": "string",
                "description": "Base name for the classes (e.g., 'User')"
            },
            "json_data": {
                "type": "string",
                "description": "JSON string or object to analyze structure for mapping"
            },
            "res_prefix": {
                "type": "boolean",
                "description": "Whether 'Res' suffix is used in class names",
                "default": True
            }
        },
        "required": ["class_name", "json_data"]
    }
}

# Request Generation Tools
GENERATE_REQUEST_DTO_TOOL = {
    "name": "johnverter_generate_request_dto",
    "description": """Generate a Dart Request DTO class extending BaseReqDto.

Request DTOs handle API request parameters:
- Extends BaseReqDto base class
- Overrides methods for query/path/body parameters
- Supports multiple parameter types in one request
- Used for POST, PUT, DELETE requests

Example: CreateUserReqDto with body params, query flags, and path variables""",
    "inputSchema": {
        "type": "object",
        "properties": {
            "class_name": {
                "type": "string",
                "description": "Base name for the Request DTO (e.g., 'CreateUser')"
            },
            "json_map": {
                "type": "string",
                "description": "JSON string for request body structure (optional)",
                "default": None
            },
            "consider_final_fields": {
                "type": "boolean",
                "default": True
            },
            "consider_nullable": {
                "type": "boolean",
                "default": True
            },
            "req_prefix": {
                "type": "boolean",
                "description": "Add 'Req' suffix to class name",
                "default": True
            },
            "query_params_map": {
                "type": "string",
                "description": "JSON string for query string parameters (optional)",
                "default": None
            },
            "path_params_map": {
                "type": "string",
                "description": "JSON string for path variable parameters (optional)",
                "default": None
            },
            "body_params_map": {
                "type": "string",
                "description": "JSON string for request body parameters (alternative to json_map)",
                "default": None
            }
        },
        "required": ["class_name"]
    }
}

GENERATE_REQUEST_ENTITY_TOOL = {
    "name": "johnverter_generate_request_entity",
    "description": """Generate a Dart Request Entity class for domain layer.

Pure domain representation of request data:
- No BaseReqDto extension
- Clean domain object
- Used in repositories and use cases
- Separates domain from data layer

Example: CreateUserReqEntity with domain fields only""",
    "inputSchema": {
        "type": "object",
        "properties": {
            "class_name": {
                "type": "string",
                "description": "Base name for the Request Entity"
            },
            "json_map": {
                "type": "string",
                "description": "JSON string for entity structure (optional)",
                "default": None
            },
            "consider_final_fields": {
                "type": "boolean",
                "default": True
            },
            "consider_nullable": {
                "type": "boolean",
                "default": True
            },
            "req_prefix": {
                "type": "boolean",
                "default": True
            },
            "query_params_map": {
                "type": "string",
                "default": None
            },
            "path_params_map": {
                "type": "string",
                "default": None
            },
            "body_params_map": {
                "type": "string",
                "default": None
            }
        },
        "required": ["class_name"]
    }
}

GENERATE_REQUEST_MAPPER_TOOL = {
    "name": "johnverter_generate_request_mapper",
    "description": """Generate bidirectional mappers for Request DTO ↔ Entity.

Creates both conversion directions:
- Entity.mapToDto() - For sending requests (domain → data)
- Dto.mapToEntity() - For use cases (data → domain)

Handles all parameter types (query, path, body)""",
    "inputSchema": {
        "type": "object",
        "properties": {
            "class_name": {
                "type": "string",
                "description": "Base name for the classes"
            },
            "json_map": {
                "type": "string",
                "default": None
            },
            "req_prefix": {
                "type": "boolean",
                "default": True
            },
            "query_params_map": {
                "type": "string",
                "default": None
            },
            "path_params_map": {
                "type": "string",
                "default": None
            },
            "body_params_map": {
                "type": "string",
                "default": None
            }
        },
        "required": ["class_name"]
    }
}

# Service Generation Tools
GENERATE_SERVICE_TOOL = {
    "name": "johnverter_generate_service",
    "description": """Generate abstract Service class (HTTP layer).

Defines API method signatures:
- Extends ApiService base class
- Accepts Dio for HTTP client injection
- Returns Response<dynamic>
- Abstract methods for implementation

Example: abstract class UserService with getUser() method""",
    "inputSchema": {
        "type": "object",
        "properties": {
            "request_name": {
                "type": "string",
                "description": "Method name (e.g., 'getUser', 'createPost')"
            },
            "service_class_name": {
                "type": "string",
                "description": "Service name (e.g., 'User', 'Product')"
            },
            "generate_classes": {
                "type": "boolean",
                "description": "Generate full class (true) or just method signature (false)",
                "default": True
            },
            "has_request_dto": {
                "type": "boolean",
                "description": "Whether the request has parameters",
                "default": False
            },
            "request_dto_class": {
                "type": "string",
                "description": "Name of request DTO class (if has_request_dto is true)",
                "default": None
            }
        },
        "required": ["request_name", "service_class_name"]
    }
}

GENERATE_SERVICE_IMPL_TOOL = {
    "name": "johnverter_generate_service_impl",
    "description": """Generate Service implementation class.

Implements HTTP requests using Dio:
- @LazySingleton dependency injection
- Calls base request() method
- Supports named Dio instances
- Handles all HTTP methods (GET, POST, PUT, DELETE)

Example: UserServiceImpl extends UserService""",
    "inputSchema": {
        "type": "object",
        "properties": {
            "has_named_dio": {
                "type": "boolean",
                "description": "Use named Dio instance (e.g., @Named('authenticated'))",
                "default": False
            },
            "dio_name_tag": {
                "type": "string",
                "description": "Name tag for Dio (if has_named_dio is true)",
                "default": None
            },
            "service_class_name": {
                "type": "string",
                "description": "Service name"
            },
            "generate_classes": {
                "type": "boolean",
                "default": True
            },
            "method_name": {
                "type": "string",
                "description": "Method name to implement"
            },
            "url": {
                "type": "string",
                "description": "API endpoint URL (e.g., '/api/users/{id}')"
            },
            "http_method": {
                "type": "string",
                "description": "HTTP method (get, post, put, delete)",
                "enum": ["get", "post", "put", "delete", "patch"]
            },
            "has_request_dto": {
                "type": "boolean",
                "default": False
            },
            "request_dto_class": {
                "type": "string",
                "default": None
            }
        },
        "required": ["service_class_name", "method_name", "url", "http_method"]
    }
}

GENERATE_REMOTE_DATA_SOURCE_TOOL = {
    "name": "johnverter_generate_remote_data_source",
    "description": """Generate abstract RemoteDataSource (data layer).

Defines data fetching interface:
- Returns entities wrapped in result type (e.g., AppResult<Entity>)
- Accepts DTO parameters
- Different return types based on request type
- Used by repository implementation

Example: abstract class UserRemoteDataSource""",
    "inputSchema": {
        "type": "object",
        "properties": {
            "service_class_name": {
                "type": "string"
            },
            "generate_classes": {
                "type": "boolean",
                "default": True
            },
            "has_entity_wrapper": {
                "type": "boolean",
                "description": "Wrap response in result type (AppResult)",
                "default": True
            },
            "entity_wrapper": {
                "type": "string",
                "description": "Name of wrapper class",
                "default": "AppResult"
            },
            "request_name": {
                "type": "string"
            },
            "response_class_name": {
                "type": "string",
                "description": "Response class name (without Dto/Entity suffix)"
            },
            "request_body": {
                "type": "string",
                "description": "Request body JSON (to determine if params exist)",
                "default": ""
            },
            "request_type": {
                "type": "string",
                "description": "Type of request",
                "enum": ["emptyRequest", "request", "listRequest", "listWithPagesRequest"],
                "default": "request"
            }
        },
        "required": ["service_class_name", "request_name", "response_class_name"]
    }
}

GENERATE_REMOTE_DATA_SOURCE_IMPL_TOOL = {
    "name": "johnverter_generate_remote_data_source_impl",
    "description": """Generate RemoteDataSource implementation.

Handles HTTP responses and DTO→Entity conversion:
- @LazySingleton dependency injection
- Extends BaseRemoteDataSource
- Calls appropriate base method (request, listRequest, etc.)
- Provides fromJson, request lambda, and mapper lambda

This is the most complex layer - handles all error cases and data transformation""",
    "inputSchema": {
        "type": "object",
        "properties": {
            "request_name": {
                "type": "string"
            },
            "request_type": {
                "type": "string",
                "enum": ["emptyRequest", "request", "listRequest", "listWithPagesRequest"],
                "default": "request"
            },
            "request_body": {
                "type": "string",
                "default": ""
            },
            "has_entity_wrapper": {
                "type": "boolean",
                "default": True
            },
            "entity_wrapper": {
                "type": "string",
                "default": "AppResult"
            },
            "response_class_name": {
                "type": "string"
            },
            "service_class_name": {
                "type": "string"
            },
            "generate_classes": {
                "type": "boolean",
                "default": True
            },
            "has_request_dto": {
                "type": "boolean",
                "default": False
            },
            "request_dto_class_name": {
                "type": "string",
                "default": None
            },
            "response_dto_class_name": {
                "type": "string",
                "default": None
            }
        },
        "required": ["request_name", "response_class_name", "service_class_name"]
    }
}

GENERATE_REPOSITORY_TOOL = {
    "name": "johnverter_generate_repository",
    "description": """Generate abstract Repository (domain layer).

Pure domain interface:
- Accepts and returns Entities (not DTOs)
- Uses named parameters
- Defines domain data access contract
- Implemented by RepositoryImpl

Example: abstract class UserRepository""",
    "inputSchema": {
        "type": "object",
        "properties": {
            "service_class_name": {
                "type": "string"
            },
            "generate_classes": {
                "type": "boolean",
                "default": True
            },
            "has_entity_wrapper": {
                "type": "boolean",
                "default": True
            },
            "entity_wrapper": {
                "type": "string",
                "default": "AppResult"
            },
            "request_name": {
                "type": "string"
            },
            "response_class_name": {
                "type": "string"
            },
            "request_body": {
                "type": "string",
                "default": ""
            },
            "request_type": {
                "type": "string",
                "enum": ["emptyRequest", "request", "listRequest", "listWithPagesRequest"],
                "default": "request"
            }
        },
        "required": ["service_class_name", "request_name", "response_class_name"]
    }
}

GENERATE_REPOSITORY_IMPL_TOOL = {
    "name": "johnverter_generate_repository_impl",
    "description": """Generate Repository implementation.

Bridges domain and data layers:
- @LazySingleton dependency injection
- Converts Entity → DTO using mapToDto()
- Calls RemoteDataSource
- Returns result as-is (already has Entity)

Example: UserRepositoryImpl implements UserRepository""",
    "inputSchema": {
        "type": "object",
        "properties": {
            "service_class_name": {
                "type": "string"
            },
            "generate_classes": {
                "type": "boolean",
                "default": True
            },
            "has_entity_wrapper": {
                "type": "boolean",
                "default": True
            },
            "entity_wrapper": {
                "type": "string",
                "default": "AppResult"
            },
            "request_name": {
                "type": "string"
            },
            "response_class_name": {
                "type": "string"
            },
            "request_body": {
                "type": "string",
                "default": ""
            },
            "request_query_params": {
                "type": "string",
                "description": "Query parameters JSON",
                "default": ""
            },
            "request_type": {
                "type": "string",
                "enum": ["emptyRequest", "request", "listRequest", "listWithPagesRequest"],
                "default": "request"
            }
        },
        "required": ["service_class_name", "request_name", "response_class_name"]
    }
}

GENERATE_USE_CASE_TOOL = {
    "name": "johnverter_generate_use_case",
    "description": """Generate Use Case (business logic layer).

Implements business logic:
- @lazySingleton dependency injection (lowercase!)
- Implements BaseUseCase (with/without params/response)
- Calls repository with named parameters
- Executes domain operations

Example: GetUserUseCase implements BaseUseCase<Entity, Request>""",
    "inputSchema": {
        "type": "object",
        "properties": {
            "service_class_name": {
                "type": "string"
            },
            "generate_classes": {
                "type": "boolean",
                "default": True
            },
            "has_entity_wrapper": {
                "type": "boolean",
                "default": True
            },
            "entity_wrapper": {
                "type": "string",
                "default": "AppResult"
            },
            "request_name": {
                "type": "string"
            },
            "response_class_name": {
                "type": "string"
            },
            "request_body": {
                "type": "string",
                "default": ""
            },
            "request_query_params": {
                "type": "string",
                "default": ""
            },
            "path_variable": {
                "type": "string",
                "description": "Path variables JSON",
                "default": ""
            },
            "request_type": {
                "type": "string",
                "enum": ["emptyRequest", "request", "listRequest", "listWithPagesRequest"],
                "default": "request"
            }
        },
        "required": ["service_class_name", "request_name", "response_class_name"]
    }
}

# Complete Stack Tool
GENERATE_COMPLETE_STACK_TOOL = {
    "name": "johnverter_generate_complete_stack",
    "description": """Generate complete Clean Architecture service stack (all 7 layers).

Creates entire vertical slice for one API endpoint:
1. Service (abstract)
2. ServiceImpl
3. RemoteDataSource (abstract)
4. RemoteDataSourceImpl
5. Repository (abstract)
6. RepositoryImpl
7. UseCase

Plus request/response DTOs, Entities, and Mappers as needed.

This is the ultimate tool - generates everything needed for one API integration!""",
    "inputSchema": {
        "type": "object",
        "properties": {
            "service_class_name": {
                "type": "string",
                "description": "Service name (e.g., 'User', 'Product')"
            },
            "request_name": {
                "type": "string",
                "description": "Method name (e.g., 'getUser', 'createPost')"
            },
            "url": {
                "type": "string",
                "description": "API endpoint URL"
            },
            "http_method": {
                "type": "string",
                "enum": ["get", "post", "put", "delete", "patch"]
            },
            "request_body": {
                "type": "string",
                "description": "Request body JSON (optional)",
                "default": ""
            },
            "response_json": {
                "type": "string",
                "description": "Expected response JSON"
            },
            "request_type": {
                "type": "string",
                "enum": ["emptyRequest", "request", "listRequest", "listWithPagesRequest"],
                "default": "request"
            },
            "has_named_dio": {
                "type": "boolean",
                "default": False
            },
            "dio_name_tag": {
                "type": "string",
                "default": None
            },
            "query_params": {
                "type": "string",
                "description": "Query parameters JSON (optional)",
                "default": ""
            },
            "path_params": {
                "type": "string",
                "description": "Path parameters JSON (optional)",
                "default": ""
            }
        },
        "required": ["service_class_name", "request_name", "url", "http_method", "response_json"]
    }
}


# Export all tool definitions
ALL_TOOLS: List[Dict[str, Any]] = [
    # Response tools
    GENERATE_DTO_TOOL,
    GENERATE_ENTITY_TOOL,
    GENERATE_MAPPER_TOOL,
    # Request tools
    GENERATE_REQUEST_DTO_TOOL,
    GENERATE_REQUEST_ENTITY_TOOL,
    GENERATE_REQUEST_MAPPER_TOOL,
    # Service tools
    GENERATE_SERVICE_TOOL,
    GENERATE_SERVICE_IMPL_TOOL,
    GENERATE_REMOTE_DATA_SOURCE_TOOL,
    GENERATE_REMOTE_DATA_SOURCE_IMPL_TOOL,
    GENERATE_REPOSITORY_TOOL,
    GENERATE_REPOSITORY_IMPL_TOOL,
    GENERATE_USE_CASE_TOOL,
    # Complete stack
    GENERATE_COMPLETE_STACK_TOOL,
]
