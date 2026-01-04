"""
Request type enumeration for determining response handling patterns.

This module defines the RequestType enum which determines:
- Return types across service layers
- Base method calls in RemoteDataSource implementation
- Response wrapper types (single, list, paginated)
"""

from enum import Enum
from typing import Optional


class RequestType(Enum):
    """
    Enum defining the type of API request and expected response structure.

    Values:
        EMPTY_REQUEST: No response body (e.g., DELETE operations)
        REQUEST: Single object response
        LIST_REQUEST: Array/list response
        LIST_WITH_PAGES_REQUEST: Paginated array response
    """
    EMPTY_REQUEST = "emptyRequest"
    REQUEST = "request"
    LIST_REQUEST = "listRequest"
    LIST_WITH_PAGES_REQUEST = "listWithPagesRequest"

    def get_dto_wrapper_name(self) -> Optional[str]:
        """
        Get the wrapper class name for DTO responses.

        Returns:
            Wrapper class name or None for EMPTY_REQUEST

        Examples:
            >>> RequestType.REQUEST.get_dto_wrapper_name()
            'BaseSingleResponse'
            >>> RequestType.LIST_REQUEST.get_dto_wrapper_name()
            'BaseListResponse'
            >>> RequestType.EMPTY_REQUEST.get_dto_wrapper_name()
            None
        """
        if self == RequestType.EMPTY_REQUEST:
            return None
        elif self == RequestType.REQUEST:
            return "BaseSingleResponse"
        elif self == RequestType.LIST_REQUEST:
            return "BaseListResponse"
        elif self == RequestType.LIST_WITH_PAGES_REQUEST:
            return "BaseListResponseWithPages"
        return None

    def should_wrap_dto_in_service(self) -> bool:
        """
        Determine if DTO should be wrapped in a response wrapper in service layer.

        Returns:
            False for EMPTY_REQUEST, True for all others

        Examples:
            >>> RequestType.EMPTY_REQUEST.should_wrap_dto_in_service()
            False
            >>> RequestType.REQUEST.should_wrap_dto_in_service()
            True
        """
        return self != RequestType.EMPTY_REQUEST
