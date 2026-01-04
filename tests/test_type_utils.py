"""
Comprehensive tests for type_utils module.

Tests cover type mapping and primitive type detection for all Python types
that might appear in JSON data.
"""

import pytest
from src.utils.type_utils import get_dart_type, is_primitive


class TestGetDartType:
    """Tests for get_dart_type function."""

    def test_string_type(self) -> None:
        """Test that string values map to 'String'."""
        assert get_dart_type("hello") == "String"
        assert get_dart_type("") == "String"
        assert get_dart_type("test@example.com") == "String"

    def test_int_type(self) -> None:
        """Test that int values map to 'int'."""
        assert get_dart_type(42) == "int"
        assert get_dart_type(0) == "int"
        assert get_dart_type(-100) == "int"
        assert get_dart_type(999999) == "int"

    def test_float_type(self) -> None:
        """Test that float values map to 'double'."""
        assert get_dart_type(3.14) == "double"
        assert get_dart_type(0.0) == "double"
        assert get_dart_type(-2.5) == "double"
        assert get_dart_type(1.23456789) == "double"

    def test_bool_type(self) -> None:
        """Test that bool values map to 'bool'."""
        assert get_dart_type(True) == "bool"
        assert get_dart_type(False) == "bool"

    def test_list_type(self) -> None:
        """Test that list values map to 'List'."""
        assert get_dart_type([]) == "List"
        assert get_dart_type([1, 2, 3]) == "List"
        assert get_dart_type(["a", "b", "c"]) == "List"
        assert get_dart_type([{"key": "value"}]) == "List"

    def test_dict_type(self) -> None:
        """Test that dict values map to 'dynamic'."""
        assert get_dart_type({}) == "dynamic"
        assert get_dart_type({"key": "value"}) == "dynamic"
        assert get_dart_type({"nested": {"key": "value"}}) == "dynamic"

    def test_none_type(self) -> None:
        """Test that None maps to 'dynamic'."""
        assert get_dart_type(None) == "dynamic"

    def test_custom_object_type(self) -> None:
        """Test that custom objects map to 'dynamic'."""
        class CustomClass:
            pass

        obj = CustomClass()
        assert get_dart_type(obj) == "dynamic"

    def test_tuple_type(self) -> None:
        """Test that tuples map to 'dynamic'."""
        assert get_dart_type((1, 2, 3)) == "dynamic"

    def test_set_type(self) -> None:
        """Test that sets map to 'dynamic'."""
        assert get_dart_type({1, 2, 3}) == "dynamic"


class TestIsPrimitive:
    """Tests for is_primitive function."""

    def test_string_is_primitive(self) -> None:
        """Test that strings are recognized as primitive."""
        assert is_primitive("hello") is True
        assert is_primitive("") is True
        assert is_primitive("test@example.com") is True

    def test_int_is_primitive(self) -> None:
        """Test that integers are recognized as primitive."""
        assert is_primitive(42) is True
        assert is_primitive(0) is True
        assert is_primitive(-100) is True

    def test_float_is_primitive(self) -> None:
        """Test that floats are recognized as primitive."""
        assert is_primitive(3.14) is True
        assert is_primitive(0.0) is True
        assert is_primitive(-2.5) is True

    def test_bool_is_primitive(self) -> None:
        """Test that booleans are recognized as primitive."""
        assert is_primitive(True) is True
        assert is_primitive(False) is True

    def test_list_is_not_primitive(self) -> None:
        """Test that lists are not primitive."""
        assert is_primitive([]) is False
        assert is_primitive([1, 2, 3]) is False
        assert is_primitive(["a", "b", "c"]) is False

    def test_dict_is_not_primitive(self) -> None:
        """Test that dicts are not primitive."""
        assert is_primitive({}) is False
        assert is_primitive({"key": "value"}) is False

    def test_none_is_not_primitive(self) -> None:
        """Test that None is not primitive."""
        assert is_primitive(None) is False

    def test_custom_object_is_not_primitive(self) -> None:
        """Test that custom objects are not primitive."""
        class CustomClass:
            pass

        obj = CustomClass()
        assert is_primitive(obj) is False

    def test_tuple_is_not_primitive(self) -> None:
        """Test that tuples are not primitive."""
        assert is_primitive((1, 2, 3)) is False

    def test_set_is_not_primitive(self) -> None:
        """Test that sets are not primitive."""
        assert is_primitive({1, 2, 3}) is False


class TestTypeUtilsIntegration:
    """Integration tests for type utilities."""

    def test_json_value_type_detection(self) -> None:
        """Test typical JSON value type detection."""
        json_data = {
            "id": 1,
            "name": "John Doe",
            "email": "john@example.com",
            "age": 30,
            "height": 1.75,
            "is_active": True,
            "tags": ["developer", "python"],
            "profile": {"bio": "Software engineer"},
            "metadata": None,
        }

        # Test type mapping
        assert get_dart_type(json_data["id"]) == "int"
        assert get_dart_type(json_data["name"]) == "String"
        assert get_dart_type(json_data["email"]) == "String"
        assert get_dart_type(json_data["age"]) == "int"
        assert get_dart_type(json_data["height"]) == "double"
        assert get_dart_type(json_data["is_active"]) == "bool"
        assert get_dart_type(json_data["tags"]) == "List"
        assert get_dart_type(json_data["profile"]) == "dynamic"
        assert get_dart_type(json_data["metadata"]) == "dynamic"

        # Test primitive detection
        assert is_primitive(json_data["id"]) is True
        assert is_primitive(json_data["name"]) is True
        assert is_primitive(json_data["email"]) is True
        assert is_primitive(json_data["age"]) is True
        assert is_primitive(json_data["height"]) is True
        assert is_primitive(json_data["is_active"]) is True
        assert is_primitive(json_data["tags"]) is False
        assert is_primitive(json_data["profile"]) is False
        assert is_primitive(json_data["metadata"]) is False

    def test_nested_json_structure(self) -> None:
        """Test type detection in nested JSON structure."""
        json_data = {
            "user": {
                "id": 1,
                "profile": {
                    "settings": {
                        "theme": "dark"
                    }
                }
            },
            "posts": [
                {
                    "id": 1,
                    "title": "First Post"
                }
            ]
        }

        # Top level
        assert is_primitive(json_data["user"]) is False
        assert get_dart_type(json_data["user"]) == "dynamic"

        # Nested level
        assert is_primitive(json_data["user"]["id"]) is True
        assert get_dart_type(json_data["user"]["id"]) == "int"

        # Deep nested
        assert is_primitive(json_data["user"]["profile"]["settings"]["theme"]) is True
        assert get_dart_type(json_data["user"]["profile"]["settings"]["theme"]) == "String"

        # Array
        assert is_primitive(json_data["posts"]) is False
        assert get_dart_type(json_data["posts"]) == "List"

    def test_type_determination_workflow(self) -> None:
        """Test the typical workflow for type determination in generators."""
        test_values = [
            ("John", True, "String"),
            (42, True, "int"),
            (3.14, True, "double"),
            (True, True, "bool"),
            ([1, 2, 3], False, "List"),
            ({"key": "value"}, False, "dynamic"),
            (None, False, "dynamic"),
        ]

        for value, should_be_primitive, expected_type in test_values:
            # Check if primitive
            assert is_primitive(value) == should_be_primitive

            # Get type string
            assert get_dart_type(value) == expected_type

    def test_empty_collections(self) -> None:
        """Test handling of empty collections."""
        # Empty list
        assert is_primitive([]) is False
        assert get_dart_type([]) == "List"

        # Empty dict
        assert is_primitive({}) is False
        assert get_dart_type({}) == "dynamic"

        # Empty string (is primitive)
        assert is_primitive("") is True
        assert get_dart_type("") == "String"

    def test_numeric_edge_cases(self) -> None:
        """Test numeric edge cases."""
        # Very large numbers
        assert get_dart_type(999999999999) == "int"
        assert is_primitive(999999999999) is True

        # Very small floats
        assert get_dart_type(0.0000001) == "double"
        assert is_primitive(0.0000001) is True

        # Scientific notation
        assert get_dart_type(1e10) == "double"  # Python float → Dart double
        assert is_primitive(1e10) is True
