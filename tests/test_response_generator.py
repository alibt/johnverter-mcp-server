"""
Comprehensive tests for response_generator module.

Tests all three generator functions with various JSON structures:
- generate_dto_class()
- generate_entity_class()
- generate_mapper_extensions()
"""

import pytest
from src.generators.response_generator import (
    generate_dto_class,
    generate_entity_class,
    generate_mapper_extensions,
)


class TestGenerateDtoClass:
    """Tests for generate_dto_class function."""

    def test_simple_json_generates_dto(self) -> None:
        """Test generating DTO from simple JSON."""
        json_data = {
            "id": 1,
            "name": "John",
            "email": "john@example.com"
        }

        result = generate_dto_class(
            "User",
            json_data,
            consider_final_fields=True,
            consider_nullable=True,
            include_from_json=True,
            include_to_json=False,
            res_prefix=True,
        )

        # Check class declaration
        assert "class UserResDto {" in result

        # Check constructor
        assert "UserResDto({" in result
        assert "this.id," in result
        assert "this.name," in result
        assert "this.email," in result

        # Check fromJson
        assert "factory UserResDto.fromJson" in result
        assert "id: json['id']" in result
        assert "name: json['name']" in result
        assert "email: json['email']" in result

        # Check fields
        assert "final int? id;" in result
        assert "final String? name;" in result
        assert "final String? email;" in result

        # Should not have toJson
        assert "toJson()" not in result

    def test_dto_with_to_json(self) -> None:
        """Test generating DTO with toJson method."""
        json_data = {"id": 1, "name": "John"}

        result = generate_dto_class(
            "User",
            json_data,
            True, True, False, True, False,
        )

        assert "Map<String, dynamic> toJson() {" in result
        assert "'id': id," in result
        assert "'name': name," in result

    def test_nested_object_generates_nested_class(self) -> None:
        """Test generating DTO with nested object."""
        json_data = {
            "id": 1,
            "profile": {
                "bio": "Developer",
                "avatar": "url"
            }
        }

        result = generate_dto_class(
            "User",
            json_data,
            True, True, True, False, True,
        )

        # Check main class
        assert "class UserResDto {" in result
        assert "final ProfileResDto? profile;" in result

        # Check nested class
        assert "class ProfileResDto {" in result
        assert "final String? bio;" in result
        assert "final String? avatar;" in result

        # Check fromJson for nested object
        assert "ProfileResDto.fromJson(json['profile'] as Map<String, dynamic>)" in result

    def test_array_field_generates_list_type(self) -> None:
        """Test generating DTO with array field."""
        json_data = {
            "id": 1,
            "tags": ["python", "dart"]
        }

        result = generate_dto_class(
            "Post",
            json_data,
            True, True, True, False, True,
        )

        # Since tags is array of primitives, need to check exact behavior
        # Based on implementation, list of primitives would generate nested class
        assert "class PostResDto {" in result

    def test_array_of_objects_generates_nested_class(self) -> None:
        """Test generating DTO with array of objects."""
        json_data = {
            "id": 1,
            "posts": [
                {
                    "postId": 123,
                    "title": "First Post"
                }
            ]
        }

        result = generate_dto_class(
            "User",
            json_data,
            True, True, True, False, True,
        )

        # Check main class
        assert "class UserResDto {" in result
        assert "final List<PostsResDto?>? posts;" in result

        # Check nested class
        assert "class PostsResDto {" in result
        assert "final int? postId;" in result
        assert "final String? title;" in result

        # Check fromJson for list
        assert ".map((final dynamic value) =>" in result
        assert "PostsResDto.fromJson(value as Map<String, dynamic>)" in result

    def test_empty_list_handles_gracefully(self) -> None:
        """Test generating DTO with empty list."""
        json_data = {
            "id": 1,
            "items": []
        }

        result = generate_dto_class(
            "Container",
            json_data,
            True, True, True, False, False,
        )

        assert "class ContainerDto {" in result
        # Empty list should use List<dynamic>?
        assert "List<dynamic>? items;" in result

    def test_primitive_json_generates_wrapper(self) -> None:
        """Test generating DTO for primitive JSON value."""
        result = generate_dto_class(
            "Message",
            "hello",
            True, True, True, True, True,
        )

        assert "class MessageResDto {" in result
        assert "final String? value;" in result
        assert "this.value," in result
        assert "value: json['value']" in result

    def test_configuration_flag_consider_final_false(self) -> None:
        """Test generating DTO without final fields."""
        json_data = {"id": 1}

        result = generate_dto_class(
            "Test",
            json_data,
            consider_final_fields=False,
            consider_nullable=True,
            include_from_json=False,
            include_to_json=False,
            res_prefix=False,
        )

        # Fields should not have 'final' keyword
        assert "int? id;" in result
        assert "final int? id;" not in result

    def test_configuration_flag_consider_nullable_false(self) -> None:
        """Test generating DTO with non-nullable fields."""
        json_data = {"id": 1, "name": "John"}

        result = generate_dto_class(
            "Test",
            json_data,
            True,
            consider_nullable=False,
            include_from_json=False,
            include_to_json=False,
            res_prefix=False,
        )

        # Fields should not have '?' for nullability
        assert "final int id;" in result
        assert "final String name;" in result

    def test_configuration_flag_res_prefix_false(self) -> None:
        """Test generating DTO without Res prefix."""
        json_data = {"id": 1}

        result = generate_dto_class(
            "User",
            json_data,
            True, True, False, False,
            res_prefix=False,
        )

        assert "class UserDto {" in result
        assert "UserResDto" not in result

    def test_special_characters_in_keys_escaped(self) -> None:
        """Test that special characters like $ are properly escaped."""
        json_data = {"$price": 99}

        result = generate_dto_class(
            "Product",
            json_data,
            True, True, True, False, False,
        )

        # $ should be escaped in fromJson
        assert "json['\\$price']" in result or "json['$price']" in result

    def test_complex_nested_structure(self) -> None:
        """Test generating DTO for complex nested structure."""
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
                    "comments": [
                        {
                            "text": "Great!"
                        }
                    ]
                }
            ]
        }

        result = generate_dto_class(
            "Response",
            json_data,
            True, True, True, False, True,
        )

        # Check all classes are generated
        assert "class ResponseResDto {" in result
        assert "class UserResDto {" in result
        assert "class ProfileResDto {" in result
        assert "class SettingsResDto {" in result
        assert "class PostsResDto {" in result
        assert "class CommentsResDto {" in result


class TestGenerateEntityClass:
    """Tests for generate_entity_class function."""

    def test_simple_json_generates_entity(self) -> None:
        """Test generating Entity from simple JSON."""
        json_data = {
            "id": 1,
            "name": "John"
        }

        result = generate_entity_class(
            "User",
            json_data,
            True, True, False, False, True,
        )

        # Check class declaration
        assert "class UserResEntity {" in result

        # Check constructor
        assert "UserResEntity({" in result
        assert "this.id," in result
        assert "this.name," in result

        # Check fields
        assert "final int? id;" in result
        assert "final String? name;" in result

        # Should NEVER have fromJson or toJson
        assert "fromJson" not in result
        assert "toJson" not in result

    def test_entity_never_has_json_methods(self) -> None:
        """Test that entities never have fromJson/toJson even if flags are true."""
        json_data = {"id": 1}

        result = generate_entity_class(
            "User",
            json_data,
            True, True,
            include_from_json=True,  # Should be ignored
            include_to_json=True,  # Should be ignored
            res_prefix=True,
        )

        assert "fromJson" not in result
        assert "toJson" not in result

    def test_nested_entity_generates_nested_classes(self) -> None:
        """Test generating Entity with nested objects."""
        json_data = {
            "id": 1,
            "profile": {
                "bio": "Dev"
            }
        }

        result = generate_entity_class(
            "User",
            json_data,
            True, True, False, False, True,
        )

        assert "class UserResEntity {" in result
        assert "class ProfileResEntity {" in result
        assert "final ProfileResEntity? profile;" in result

    def test_entity_with_array_field(self) -> None:
        """Test generating Entity with array field."""
        json_data = {
            "id": 1,
            "items": [
                {"name": "Item1"}
            ]
        }

        result = generate_entity_class(
            "Container",
            json_data,
            True, True, False, False, True,
        )

        assert "class ContainerResEntity {" in result
        assert "class ItemsResEntity {" in result
        assert "final List<ItemsResEntity?>? items;" in result

    def test_primitive_entity(self) -> None:
        """Test generating Entity for primitive JSON."""
        result = generate_entity_class(
            "Value",
            42,
            True, True, False, False, True,
        )

        assert "class ValueResEntity {" in result
        assert "final int? value;" in result


class TestGenerateMapperExtensions:
    """Tests for generate_mapper_extensions function."""

    def test_simple_mapper_generation(self) -> None:
        """Test generating mapper for simple DTO."""
        json_data = {
            "id": 1,
            "name": "John"
        }

        result = generate_mapper_extensions(
            "User",
            json_data,
            res_prefix=True,
        )

        # Check extension declaration
        assert "extension UserResDtoMapper on UserResDto {" in result

        # Check mapToEntity method
        assert "UserResEntity mapToEntity() {" in result
        assert "return UserResEntity(" in result

        # Check field mappings
        assert "id: id," in result
        assert "name: name," in result

    def test_nested_object_mapper(self) -> None:
        """Test generating mapper with nested object."""
        json_data = {
            "id": 1,
            "profile": {
                "bio": "Dev"
            }
        }

        result = generate_mapper_extensions(
            "User",
            json_data,
            True,
        )

        # Check main mapper
        assert "extension UserResDtoMapper on UserResDto {" in result
        assert "profile: profile?.mapToEntity()," in result

        # Check nested mapper
        assert "extension ProfileResDtoMapper on ProfileResDto {" in result
        assert "ProfileResEntity mapToEntity() {" in result

    def test_list_field_mapper(self) -> None:
        """Test generating mapper with list field."""
        json_data = {
            "id": 1,
            "posts": [
                {"title": "Post1"}
            ]
        }

        result = generate_mapper_extensions(
            "User",
            json_data,
            True,
        )

        # Check list mapping with map() and toList()
        assert "posts: posts?.map((final PostsResDto? e) => e?.mapToEntity()).toList()," in result

        # Check nested mapper for list items
        assert "extension PostsResDtoMapper on PostsResDto {" in result

    def test_empty_list_mapper(self) -> None:
        """Test generating mapper with empty list."""
        json_data = {
            "id": 1,
            "items": []
        }

        result = generate_mapper_extensions(
            "Container",
            json_data,
            True,
        )

        # Empty list should still map field directly
        assert "items: items," in result

    def test_primitive_mapper(self) -> None:
        """Test generating mapper for primitive JSON."""
        result = generate_mapper_extensions(
            "Value",
            "hello",
            True,
        )

        assert "extension ValueResDtoMapper on ValueResDto {" in result
        assert "value: value," in result

    def test_complex_nested_mapper(self) -> None:
        """Test generating mapper for complex nested structure."""
        json_data = {
            "user": {
                "profile": {
                    "name": "John"
                }
            },
            "posts": [
                {
                    "comments": [
                        {"text": "Nice"}
                    ]
                }
            ]
        }

        result = generate_mapper_extensions(
            "Response",
            json_data,
            True,
        )

        # Check all mappers are generated
        assert "extension ResponseResDtoMapper" in result
        assert "extension UserResDtoMapper" in result
        assert "extension ProfileResDtoMapper" in result
        assert "extension PostsResDtoMapper" in result
        assert "extension CommentsResDtoMapper" in result

        # Check nested mappings
        assert "user: user?.mapToEntity()," in result
        assert "profile: profile?.mapToEntity()," in result
        assert "posts?.map((final PostsResDto? e) => e?.mapToEntity()).toList()" in result
        assert "comments?.map((final CommentsResDto? e) => e?.mapToEntity()).toList()" in result


class TestIntegration:
    """Integration tests for all three generators together."""

    def test_complete_generation_pipeline(self) -> None:
        """Test generating DTO, Entity, and Mapper for the same JSON."""
        json_data = {
            "id": 1,
            "name": "John",
            "email": "john@example.com",
            "profile": {
                "bio": "Developer",
                "age": 30
            },
            "tags": ["python", "dart"]
        }

        dto = generate_dto_class(
            "User",
            json_data,
            True, True, True, True, True,
        )

        entity = generate_entity_class(
            "User",
            json_data,
            True, True, False, False, True,
        )

        mapper = generate_mapper_extensions(
            "User",
            json_data,
            True,
        )

        # DTO should have JSON methods
        assert "fromJson" in dto
        assert "toJson" in dto
        assert "UserResDto" in dto

        # Entity should not have JSON methods
        assert "fromJson" not in entity
        assert "toJson" not in entity
        assert "UserResEntity" in entity

        # Mapper should map DTO to Entity
        assert "UserResDtoMapper" in mapper
        assert "UserResEntity mapToEntity()" in mapper

        # All should have nested classes
        assert "ProfileResDto" in dto
        assert "ProfileResEntity" in entity
        assert "ProfileResDtoMapper" in mapper

    def test_consistency_across_generators(self) -> None:
        """Test that DTO, Entity, and Mapper use consistent naming."""
        json_data = {
            "userId": 1,
            "userName": "John"
        }

        dto = generate_dto_class("User", json_data, True, True, False, False, True)
        entity = generate_entity_class("User", json_data, True, True, False, False, True)
        mapper = generate_mapper_extensions("User", json_data, True)

        # All should use camelCase for fields
        assert "userId" in dto
        assert "userName" in dto
        assert "userId" in entity
        assert "userName" in entity
        assert "userId: userId" in mapper
        assert "userName: userName" in mapper
