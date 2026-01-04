"""
Comprehensive tests for string_utils module.

Tests cover all edge cases mentioned in the documentation including:
- Leading underscores
- Multiple delimiters
- Empty strings
- Numbers in names
- Already camelCase strings
- Single character words
"""

import pytest
from src.utils.string_utils import (
    capitalize_first_letter,
    first_letter_to_lower_case,
    to_camel_case,
)


class TestCapitalizeFirstLetter:
    """Tests for capitalize_first_letter function."""

    def test_simple_lowercase_to_pascal_case(self) -> None:
        """Test converting simple lowercase to PascalCase."""
        assert capitalize_first_letter("user") == "User"

    def test_snake_case_to_pascal_case(self) -> None:
        """Test converting snake_case to PascalCase."""
        assert capitalize_first_letter("user_name") == "UserName"
        assert capitalize_first_letter("user_profile") == "UserProfile"

    def test_kebab_case_to_pascal_case(self) -> None:
        """Test converting kebab-case to PascalCase."""
        assert capitalize_first_letter("first-name") == "FirstName"
        assert capitalize_first_letter("user-profile") == "UserProfile"

    def test_leading_underscore_removal(self) -> None:
        """Test that leading underscores are removed."""
        assert capitalize_first_letter("_user_name") == "UserName"
        assert capitalize_first_letter("_user_id") == "UserId"

    def test_multiple_underscores(self) -> None:
        """Test handling of multiple consecutive underscores."""
        assert capitalize_first_letter("user__name") == "UserName"
        assert capitalize_first_letter("user___id") == "UserId"

    def test_mixed_delimiters(self) -> None:
        """Test handling of mixed delimiters."""
        assert capitalize_first_letter("user-_-name") == "UserName"

    def test_preserve_internal_capitalization(self) -> None:
        """Test that internal capitalization is preserved."""
        assert capitalize_first_letter("userId") == "UserId"

    def test_numbers_in_names(self) -> None:
        """Test handling of numbers in field names."""
        assert capitalize_first_letter("user2_id") == "User2Id"
        assert capitalize_first_letter("user_2_profile") == "User2Profile"

    def test_single_character(self) -> None:
        """Test single character input."""
        assert capitalize_first_letter("a") == "A"

    def test_single_character_words(self) -> None:
        """Test words that are single characters."""
        assert capitalize_first_letter("a_b_c") == "ABC"

    def test_empty_string(self) -> None:
        """Test empty string returns empty string."""
        assert capitalize_first_letter("") == ""

    def test_only_underscore(self) -> None:
        """Test string with only underscore."""
        assert capitalize_first_letter("_") == ""

    def test_long_snake_case(self) -> None:
        """Test long snake_case conversion."""
        assert capitalize_first_letter("user_profile_settings_data") == "UserProfileSettingsData"


class TestFirstLetterToLowerCase:
    """Tests for first_letter_to_lower_case function."""

    def test_simple_uppercase_to_lowercase(self) -> None:
        """Test converting simple uppercase to lowercase."""
        assert first_letter_to_lower_case("User") == "user"

    def test_pascal_case_to_camel_case(self) -> None:
        """Test converting PascalCase to camelCase."""
        assert first_letter_to_lower_case("UserName") == "userName"
        assert first_letter_to_lower_case("UserProfile") == "userProfile"

    def test_leading_underscore_removal(self) -> None:
        """Test that leading underscores are removed."""
        assert first_letter_to_lower_case("_UserId") == "userId"
        assert first_letter_to_lower_case("_UserName") == "userName"

    def test_snake_case_conversion(self) -> None:
        """Test converting snake_case."""
        # When split by delimiter, each word's first letter is lowercased
        assert first_letter_to_lower_case("User_Name") == "username"

    def test_preserve_internal_case(self) -> None:
        """Test that internal case is preserved."""
        # This is tricky - the function lowercases first letter of each word
        # but preserves the rest
        result = first_letter_to_lower_case("UserProfile")
        assert result == "userProfile"

    def test_single_character(self) -> None:
        """Test single character input."""
        assert first_letter_to_lower_case("A") == "a"

    def test_empty_string(self) -> None:
        """Test empty string returns empty string."""
        assert first_letter_to_lower_case("") == ""

    def test_only_underscore(self) -> None:
        """Test string with only underscore."""
        assert first_letter_to_lower_case("_") == ""


class TestToCamelCase:
    """Tests for to_camel_case function."""

    def test_snake_case_to_camel_case(self) -> None:
        """Test converting snake_case to camelCase."""
        assert to_camel_case("user_name") == "userName"
        assert to_camel_case("first_name") == "firstName"
        assert to_camel_case("user_id") == "userId"

    def test_kebab_case_to_camel_case(self) -> None:
        """Test converting kebab-case to camelCase."""
        assert to_camel_case("first-name") == "firstName"
        assert to_camel_case("user-profile") == "userProfile"

    def test_preserve_existing_camel_case(self) -> None:
        """Test that existing camelCase is preserved."""
        assert to_camel_case("userId") == "userId"
        assert to_camel_case("firstName") == "firstName"
        assert to_camel_case("userProfile") == "userProfile"

    def test_leading_underscore_with_lowercase(self) -> None:
        """Test leading underscore removal when next char is lowercase."""
        assert to_camel_case("_user_name") == "userName"
        assert to_camel_case("_user_id") == "userId"

    def test_leading_underscore_with_uppercase(self) -> None:
        """Test leading underscore with uppercase - still processes the string."""
        # Leading underscore with uppercase next char: underscore is kept during check,
        # but then split by delimiter produces result similar to removing it
        assert to_camel_case("_UserName") == "username"

    def test_numbers_in_names(self) -> None:
        """Test handling of numbers in names."""
        assert to_camel_case("user2Profile") == "user2Profile"
        assert to_camel_case("user2_profile") == "user2Profile"

    def test_multiple_underscores(self) -> None:
        """Test handling of multiple consecutive underscores."""
        assert to_camel_case("user__name") == "userName"
        assert to_camel_case("user___id") == "userId"

    def test_mixed_delimiters(self) -> None:
        """Test handling of mixed delimiters."""
        assert to_camel_case("user-_name") == "userName"

    def test_long_snake_case(self) -> None:
        """Test long snake_case conversion."""
        assert to_camel_case("user_profile_settings_data") == "userProfileSettingsData"

    def test_single_character(self) -> None:
        """Test single character input."""
        assert to_camel_case("a") == "a"

    def test_empty_string(self) -> None:
        """Test empty string returns empty string."""
        assert to_camel_case("") == ""

    def test_only_underscore(self) -> None:
        """Test string with only underscore."""
        assert to_camel_case("_") == ""

    def test_complex_camel_case_detection(self) -> None:
        """Test that complex camelCase patterns are detected correctly."""
        # These should be recognized as already camelCase
        assert to_camel_case("userId") == "userId"
        assert to_camel_case("getUser") == "getUser"
        assert to_camel_case("createUserProfile") == "createUserProfile"

    def test_uppercase_not_camel_case(self) -> None:
        """Test that strings starting with uppercase are transformed."""
        # Starts with uppercase, not camelCase
        assert to_camel_case("UserName") == "username"


class TestEdgeCases:
    """Test edge cases and integration scenarios."""

    def test_round_trip_transformations(self) -> None:
        """Test that transformations can be reversed."""
        # snake_case -> PascalCase -> variable name -> camelCase
        original = "user_profile"
        pascal = capitalize_first_letter(original)
        assert pascal == "UserProfile"

        var_name = first_letter_to_lower_case(pascal)
        assert var_name == "userProfile"

        camel = to_camel_case(original)
        assert camel == "userProfile"
        assert var_name == camel

    def test_json_key_transformations(self) -> None:
        """Test typical JSON key to Dart transformations."""
        # Typical JSON keys
        json_keys = [
            ("id", "Id", "id"),
            ("user_name", "UserName", "userName"),
            ("first_name", "FirstName", "firstName"),
            ("is_active", "IsActive", "isActive"),
            ("created_at", "CreatedAt", "createdAt"),
        ]

        for snake, pascal, camel in json_keys:
            assert capitalize_first_letter(snake) == pascal
            assert to_camel_case(snake) == camel

    def test_special_characters_stripped(self) -> None:
        """Test that delimiters are properly removed."""
        # Multiple delimiters should be collapsed
        assert capitalize_first_letter("user___name") == "UserName"
        assert to_camel_case("user---name") == "userName"
