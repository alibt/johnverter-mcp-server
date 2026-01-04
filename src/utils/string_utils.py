"""
String transformation utilities for converting between naming conventions.

This module provides functions to convert between different naming conventions
used in JSON keys, Dart field names, and Dart class names.
"""

import re
from typing import Optional


def capitalize_first_letter(text: str) -> str:
    """
    Convert string to PascalCase for Dart class names.

    Removes leading underscores and capitalizes the first letter of each word
    separated by hyphens or underscores. Preserves the case of remaining characters.

    Args:
        text: Input string (e.g., "user_name", "_user_id", "first-name")

    Returns:
        PascalCase string (e.g., "UserName", "UserId", "FirstName")

    Examples:
        >>> capitalize_first_letter("user")
        'User'
        >>> capitalize_first_letter("user_name")
        'UserName'
        >>> capitalize_first_letter("_user_id")
        'UserId'
        >>> capitalize_first_letter("first-name")
        'FirstName'
    """
    if not text:
        return ""

    # Remove leading underscore if present
    if text.startswith('_'):
        text = text[1:]

    if not text:
        return ""

    # Split by delimiters (- or _) and capitalize first letter of each word
    words = re.split(r'[-_]+', text)
    result_words = []

    for word in words:
        if not word:  # Skip empty strings from split
            continue
        if len(word) == 1:
            result_words.append(word.upper())
        else:
            result_words.append(word[0].upper() + word[1:])

    return ''.join(result_words)


def first_letter_to_lower_case(text: str) -> str:
    """
    Convert string to camelCase starting with lowercase for variable names.

    Removes leading underscores and lowercases the first letter of each word
    separated by hyphens or underscores. Preserves the case of remaining characters.

    Args:
        text: Input string (e.g., "User", "UserName", "_UserId")

    Returns:
        camelCase string starting with lowercase (e.g., "user", "userName", "userId")

    Examples:
        >>> first_letter_to_lower_case("User")
        'user'
        >>> first_letter_to_lower_case("UserName")
        'userName'
        >>> first_letter_to_lower_case("UserProfile")
        'userProfile'
        >>> first_letter_to_lower_case("_UserId")
        'userId'
    """
    if not text:
        return ""

    # Remove leading underscore if present
    if text.startswith('_'):
        text = text[1:]

    if not text:
        return ""

    # Split by delimiters (- or _) and lowercase first letter of each word
    words = re.split(r'[-_]+', text)
    result_words = []

    for word in words:
        if not word:  # Skip empty strings from split
            continue
        if len(word) == 1:
            result_words.append(word.lower())
        else:
            result_words.append(word[0].lower() + word[1:])

    return ''.join(result_words)


def to_camel_case(text: str) -> str:
    """
    Convert string to camelCase for Dart field names with intelligent handling.

    This function intelligently converts strings to camelCase:
    - Detects if string is already in camelCase and returns it unchanged
    - Removes leading underscores (if next char is lowercase)
    - Converts snake_case and kebab-case to camelCase
    - Preserves numbers in the string

    Args:
        text: Input string (e.g., "user_name", "first-name", "userId")

    Returns:
        camelCase string (e.g., "userName", "firstName", "userId")

    Examples:
        >>> to_camel_case("user_name")
        'userName'
        >>> to_camel_case("first-name")
        'firstName'
        >>> to_camel_case("userId")
        'userId'
        >>> to_camel_case("_user_name")
        'userName'
        >>> to_camel_case("user2_profile")
        'user2Profile'
    """
    if not text:
        return ""

    # Handle leading underscore: remove if next char is lowercase, keep if uppercase
    if text.startswith('_') and len(text) > 1 and text[1].islower():
        text = text[1:]

    if not text:
        return ""

    # Check if already camelCase using regex: ^[a-z]+([A-Z0-9][a-z0-9]*)*$
    camel_case_regex = re.compile(r'^[a-z]+([A-Z0-9][a-z0-9]*)*$')
    if camel_case_regex.match(text):
        return text  # Already camelCase, return unchanged

    # Split by delimiters and transform
    words = re.split(r'[-_]+', text)
    if not words:
        return ""

    result_words = []
    for word in words:
        if not word:  # Skip empty strings
            continue
        if len(word) == 1:
            result_words.append(word.upper())
        else:
            # Capitalize first letter, lowercase the rest
            result_words.append(word[0].upper() + word[1:].lower())

    if not result_words:
        return ""

    # Join words and lowercase the first character
    camel_case = ''.join(result_words)

    if len(camel_case) == 1:
        return camel_case.lower()

    return camel_case[0].lower() + camel_case[1:]
