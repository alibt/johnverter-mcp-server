"""
Comprehensive tests for request_generator module.

Tests all four generator functions for request-related code generation.
"""

import pytest
from src.generators.request_generator import (
    req_dto_class_name,
    generate_request_dto_class,
    generate_request_entity_class,
    generate_request_mapper_extensions,
)


class TestReqDtoClassName:
    """Tests for req_dto_class_name helper function."""

    def test_with_req_prefix_true(self) -> None:
        """Test class name generation with Req prefix."""
        assert req_dto_class_name("Login", True) == "LoginReqDto"
        assert req_dto_class_name("User", True) == "UserReqDto"

    def test_with_req_prefix_false(self) -> None:
        """Test class name generation without Req prefix."""
        assert req_dto_class_name("Login", False) == "LoginDto"
        assert req_dto_class_name("User", False) == "UserDto"


class TestGenerateRequestDtoClass:
    """Tests for generate_request_dto_class function."""

    def test_simple_body_params_only(self) -> None:
        """Test generating request DTO with only body params."""
        json_map = {
            "username": "john",
            "password": "secret"
        }

        result = generate_request_dto_class(
            "Login",
            json_map,
            True, True, True,
            None, None, None,
        )

        # Check class extends BaseReqDto
        assert "class LoginReqDto extends BaseReqDto {" in result

        # Check constructor
        assert "LoginReqDto({" in result
        assert "this.username," in result
        assert "this.password," in result

        # Check rawBodyParams override
        assert "@override" in result
        assert "Map<String, dynamic> rawBodyParams() {" in result
        assert "'username': username," in result
        assert "'password': password," in result

        # Check fields
        assert "final String? username;" in result
        assert "final String? password;" in result

        # Should NOT have query or path params
        assert "rawQueryParams" not in result
        assert "rawPathParams" not in result

    def test_query_params_only(self) -> None:
        """Test generating request DTO with only query params."""
        result = generate_request_dto_class(
            "Search",
            None,
            True, True, True,
            query_params_map={"page": 1, "limit": 20},
            path_params_map=None,
            body_params_map=None,
        )

        assert "class SearchReqDto extends BaseReqDto {" in result

        # Check rawQueryParams override
        assert "rawQueryParams() {" in result
        assert "'page': page," in result
        assert "'limit': limit," in result

        # Check fields
        assert "final int? page;" in result
        assert "final int? limit;" in result

        # Should NOT have body or path params
        assert "rawBodyParams" not in result
        assert "rawPathParams" not in result

    def test_path_params_only(self) -> None:
        """Test generating request DTO with only path params."""
        result = generate_request_dto_class(
            "GetUser",
            None,
            True, True, True,
            query_params_map=None,
            path_params_map={"userId": 123},
            body_params_map=None,
        )

        assert "class GetUserReqDto extends BaseReqDto {" in result

        # Check rawPathParams override
        assert "rawPathParams() {" in result
        assert "'userId': userId," in result

        # Check field
        assert "final int? userId;" in result

        # Should NOT have query or body params
        assert "rawQueryParams" not in result
        assert "rawBodyParams" not in result

    def test_all_three_param_types(self) -> None:
        """Test generating request DTO with query, path, and body params."""
        result = generate_request_dto_class(
            "UpdateUser",
            None,
            True, True, True,
            query_params_map={"notify": True},
            path_params_map={"userId": 123},
            body_params_map={"name": "John", "email": "john@example.com"},
        )

        # Check all three override methods exist
        assert "rawQueryParams() {" in result
        assert "rawPathParams() {" in result
        assert "rawBodyParams() {" in result

        # Check query params
        assert "'notify': notify," in result
        assert "final bool? notify;" in result

        # Check path params
        assert "'userId': userId," in result
        assert "final int? userId;" in result

        # Check body params
        assert "'name': name," in result
        assert "'email': email," in result
        assert "final String? name;" in result
        assert "final String? email;" in result

    def test_nested_body_object(self) -> None:
        """Test generating request DTO with nested object in body."""
        json_map = {
            "username": "john",
            "profile": {
                "firstName": "John",
                "lastName": "Doe"
            }
        }

        result = generate_request_dto_class(
            "CreateUser",
            json_map,
            True, True, True,
            None, None, None,
        )

        # Check main class
        assert "class CreateUserReqDto extends BaseReqDto {" in result
        assert "final ProfileReqDto? profile;" in result

        # Check nested class also extends BaseReqDto
        assert "class ProfileReqDto extends BaseReqDto {" in result
        assert "final String? firstName;" in result
        assert "final String? lastName;" in result

    def test_list_in_body(self) -> None:
        """Test generating request DTO with list field."""
        json_map = {
            "tags": ["python", "dart"]
        }

        result = generate_request_dto_class(
            "Post",
            json_map,
            True, True, True,
            None, None, None,
        )

        # Check list field type
        assert "List<TagsReqDto?>? tags;" in result

    def test_body_params_map_priority_over_json_map(self) -> None:
        """Test that body_params_map takes priority over json_map."""
        json_map = {"field1": "value1"}
        body_params_map = {"field2": "value2"}

        result = generate_request_dto_class(
            "Test",
            json_map,
            True, True, True,
            None, None, body_params_map,
        )

        # Should use body_params_map, not json_map
        assert "'field2': field2," in result
        # json_map should be ignored in rawBodyParams
        # But it might still create fields - let's check rawBodyParams specifically
        assert "rawBodyParams() {" in result

    def test_configuration_flag_consider_final_false(self) -> None:
        """Test generating request DTO without final fields."""
        result = generate_request_dto_class(
            "Test",
            {"field": "value"},
            consider_final_fields=False,
            consider_nullable=True,
            req_prefix=True,
            query_params_map=None,
            path_params_map=None,
            body_params_map=None,
        )

        # Field should not have 'final' keyword
        assert "String? field;" in result
        assert "final String? field;" not in result

    def test_configuration_flag_req_prefix_false(self) -> None:
        """Test generating request DTO without Req prefix."""
        result = generate_request_dto_class(
            "Login",
            {"username": "john"},
            consider_final_fields=True,
            consider_nullable=True,
            req_prefix=False,
            query_params_map=None,
            path_params_map=None,
            body_params_map=None,
        )

        assert "class LoginDto extends BaseReqDto {" in result
        assert "LoginReqDto" not in result

    def test_primitive_json_generates_wrapper(self) -> None:
        """Test generating request DTO for primitive value."""
        result = generate_request_dto_class(
            "Message",
            None,  # No json_map
            consider_final_fields=True,
            consider_nullable=True,
            req_prefix=True,
            query_params_map=None,
            path_params_map=None,
            body_params_map={"message": "hello"},
        )

        # Should still work with body_params_map
        assert "class MessageReqDto extends BaseReqDto {" in result


class TestGenerateRequestEntityClass:
    """Tests for generate_request_entity_class function."""

    def test_simple_entity_generation(self) -> None:
        """Test generating request entity from simple JSON."""
        json_map = {
            "username": "john",
            "password": "secret"
        }

        result = generate_request_entity_class(
            "Login",
            json_map,
            True, True, True,
        )

        # Check class does NOT extend BaseReqDto
        assert "class LoginReqEntity {" in result
        assert "extends BaseReqDto" not in result

        # Check constructor
        assert "LoginReqEntity({" in result
        assert "this.username," in result
        assert "this.password," in result

        # Check fields
        assert "final String? username;" in result
        assert "final String? password;" in result

        # Should NEVER have override methods
        assert "@override" not in result
        assert "rawQueryParams" not in result
        assert "rawPathParams" not in result
        assert "rawBodyParams" not in result

    def test_nested_entity(self) -> None:
        """Test generating request entity with nested object."""
        json_map = {
            "username": "john",
            "profile": {
                "firstName": "John"
            }
        }

        result = generate_request_entity_class(
            "CreateUser",
            json_map,
            True, True, True,
        )

        # Check main entity
        assert "class CreateUserReqEntity {" in result
        assert "final ProfileReqEntity? profile;" in result

        # Check nested entity
        assert "class ProfileReqEntity {" in result
        assert "final String? firstName;" in result

    def test_entity_with_list(self) -> None:
        """Test generating request entity with list field."""
        json_map = {
            "items": [{"name": "Item1"}]
        }

        result = generate_request_entity_class(
            "Container",
            json_map,
            True, True, True,
        )

        assert "class ContainerReqEntity {" in result
        assert "List<ItemsReqEntity?>? items;" in result
        assert "class ItemsReqEntity {" in result

    def test_primitive_entity(self) -> None:
        """Test generating entity for primitive value."""
        result = generate_request_entity_class(
            "Value",
            42,
            True, True, True,
        )

        assert "class ValueReqEntity {" in result
        assert "final int? value;" in result
        assert "extends" not in result


class TestGenerateRequestMapperExtensions:
    """Tests for generate_request_mapper_extensions function."""

    def test_simple_bidirectional_mapper(self) -> None:
        """Test generating bidirectional mappers for simple DTO/Entity."""
        json_map = {
            "username": "john",
            "password": "secret"
        }

        result = generate_request_mapper_extensions(
            "Login",
            json_map,
            True,
        )

        # Check DTO → Entity mapper
        assert "extension LoginReqDtoMapper on LoginReqDto {" in result
        assert "LoginReqEntity mapToEntity() {" in result
        assert "return LoginReqEntity(" in result
        assert "username: username," in result
        assert "password: password," in result

        # Check Entity → DTO mapper
        assert "extension LoginReqEntityMapper on LoginReqEntity {" in result
        assert "LoginReqDto mapToDto() {" in result
        assert "return LoginReqDto(" in result

    def test_nested_object_bidirectional_mapping(self) -> None:
        """Test bidirectional mappers with nested object."""
        json_map = {
            "username": "john",
            "profile": {
                "firstName": "John"
            }
        }

        result = generate_request_mapper_extensions(
            "CreateUser",
            json_map,
            True,
        )

        # Check main mappers
        assert "extension CreateUserReqDtoMapper" in result
        assert "extension CreateUserReqEntityMapper" in result

        # Check nested object mapping DTO → Entity
        assert "profile: profile?.mapToEntity()," in result

        # Check nested object mapping Entity → DTO
        assert "profile: profile?.mapToDto()," in result

        # Check nested mappers exist
        assert "extension ProfileReqDtoMapper" in result
        assert "extension ProfileReqEntityMapper" in result

    def test_list_field_bidirectional_mapping(self) -> None:
        """Test bidirectional mappers with list field."""
        json_map = {
            "items": [{"name": "Item1"}]
        }

        result = generate_request_mapper_extensions(
            "Container",
            json_map,
            True,
        )

        # Check list mapping DTO → Entity
        assert "items?.map((final ItemsReqDto? e) => e?.mapToEntity()).toList()" in result

        # Check list mapping Entity → DTO
        assert "items?.map((final ItemsReqEntity? e) => e?.mapToDto()).toList()" in result

        # Check nested mappers
        assert "extension ItemsReqDtoMapper" in result
        assert "extension ItemsReqEntityMapper" in result

    def test_primitive_bidirectional_mapper(self) -> None:
        """Test bidirectional mappers for primitive value."""
        result = generate_request_mapper_extensions(
            "Value",
            "hello",
            True,
        )

        # Check both directions exist
        assert "extension ValueReqDtoMapper" in result
        assert "extension ValueReqEntityMapper" in result
        assert "value: value," in result

    def test_mapper_with_req_prefix_false(self) -> None:
        """Test mapper generation without Req prefix."""
        json_map = {"field": "value"}

        result = generate_request_mapper_extensions(
            "Test",
            json_map,
            req_prefix=False,
        )

        assert "extension TestDtoMapper" in result
        assert "extension TestEntityMapper" in result
        assert "TestDto mapToDto()" in result
        assert "TestEntity mapToEntity()" in result


class TestIntegration:
    """Integration tests for all request generators together."""

    def test_complete_request_generation_pipeline(self) -> None:
        """Test generating DTO, Entity, and Mappers for the same request."""
        json_map = {
            "username": "john",
            "email": "john@example.com",
            "profile": {
                "bio": "Developer"
            }
        }

        dto = generate_request_dto_class(
            "CreateUser",
            json_map,
            True, True, True,
            query_params_map={"notify": True},
            path_params_map=None,
            body_params_map=None,
        )

        entity = generate_request_entity_class(
            "CreateUser",
            json_map,
            True, True, True,
        )

        mapper = generate_request_mapper_extensions(
            "CreateUser",
            json_map,
            True,
        )

        # DTO should extend BaseReqDto and have override methods
        assert "extends BaseReqDto" in dto
        assert "rawQueryParams" in dto
        assert "rawBodyParams" in dto

        # Entity should not have BaseReqDto or override methods
        assert "extends BaseReqDto" not in entity
        assert "@override" not in entity

        # Mapper should have both directions
        assert "mapToEntity()" in mapper
        assert "mapToDto()" in mapper

        # All should have nested classes
        assert "ProfileReqDto" in dto
        assert "ProfileReqEntity" in entity
        assert "ProfileReqDtoMapper" in mapper
        assert "ProfileReqEntityMapper" in mapper

    def test_consistency_across_request_generators(self) -> None:
        """Test that DTO, Entity, and Mapper use consistent naming."""
        json_map = {
            "userId": 123,
            "userName": "john"
        }

        dto = generate_request_dto_class(
            "Update",
            json_map,
            True, True, True,
            query_params_map=None,
            path_params_map=None,
            body_params_map=None,
        )
        entity = generate_request_entity_class("Update", json_map, True, True, True)
        mapper = generate_request_mapper_extensions("Update", json_map, True)

        # All should use camelCase for fields
        assert "userId" in dto
        assert "userName" in dto
        assert "userId" in entity
        assert "userName" in entity
        assert "userId: userId" in mapper
        assert "userName: userName" in mapper
