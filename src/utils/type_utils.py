"""
Type inference utilities for mapping Python types to Dart types.

This module provides functions to determine Dart type strings from Python values
and to check if values are primitive types.
"""

from typing import Any


def get_dart_type(value: Any) -> str:
    """
    Map Python runtime type to Dart type string for code generation.

    Args:
        value: Any Python value

    Returns:
        Dart type as string:
        - str → "String"
        - int → "int"
        - float → "double"
        - bool → "bool"
        - list → "List"
        - anything else → "dynamic"

    Examples:
        >>> get_dart_type("hello")
        'String'
        >>> get_dart_type(42)
        'int'
        >>> get_dart_type(3.14)
        'double'
        >>> get_dart_type(True)
        'bool'
        >>> get_dart_type([1, 2, 3])
        'List'
        >>> get_dart_type({"key": "value"})
        'dynamic'
        >>> get_dart_type(None)
        'dynamic'
    """
    value_type = type(value)

    if value_type == str:
        return "String"
    elif value_type == int:
        return "int"
    elif value_type == float:
        return "double"
    elif value_type == bool:
        # Note: bool check must come before int check since bool is a subclass of int in Python
        return "bool"
    elif value_type == list:
        return "List"
    else:
        return "dynamic"


def is_primitive(data: Any) -> bool:
    """
    Determine if data is a primitive type (not a complex object or array).

    Primitive types are: str, int, float, bool
    Non-primitive types include: list, dict, objects, None

    This is used by generators to decide whether to recurse into nested structures.

    Args:
        data: Any Python value

    Returns:
        True if data is a primitive type (str, int, float, bool)
        False otherwise (list, dict, None, objects)

    Examples:
        >>> is_primitive("hello")
        True
        >>> is_primitive(42)
        True
        >>> is_primitive(3.14)
        True
        >>> is_primitive(True)
        True
        >>> is_primitive([1, 2, 3])
        False
        >>> is_primitive({"key": "value"})
        False
        >>> is_primitive(None)
        False
    """
    data_type = type(data)

    # Check for primitive types
    # Note: bool must be checked first since it's a subclass of int
    if data_type in (str, int, float, bool):
        return True

    return False
