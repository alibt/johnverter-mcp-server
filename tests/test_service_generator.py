"""
Comprehensive tests for service_generator module.

Tests all seven generator functions with various scenarios:
1. generate_service_class()
2. generate_service_impl_class()
3. generate_remote_data_source_class()
4. generate_remote_data_source_impl_class()
5. generate_repository_class()
6. generate_repository_impl_class()
7. generate_use_case_class()
"""

import pytest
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


class TestGenerateServiceClass:
    """Tests for generate_service_class function."""

    def test_full_class_with_request_dto(self) -> None:
        """Test generating full service class with request DTO."""
        result = generate_service_class(
            request_name="getUser",
            service_class_name="User",
            generate_classes=True,
            has_request_dto=True,
            request_dto_class="GetUserReqDto",
        )

        # Check class declaration
        assert "abstract class UserService extends ApiService {" in result
        assert "UserService(super.dio);" in result

        # Check method signature
        assert "Future<Response<dynamic>> getUser(" in result
        assert "final GetUserReqDto getUserReq," in result

        # Check it's abstract (ends with semicolon)
        assert ");" in result

    def test_full_class_without_request_dto(self) -> None:
        """Test generating full service class without request DTO."""
        result = generate_service_class(
            request_name="getUsers",
            service_class_name="User",
            generate_classes=True,
            has_request_dto=False,
        )

        # Check class declaration
        assert "abstract class UserService extends ApiService {" in result

        # Check method has no parameters
        assert "Future<Response<dynamic>> getUsers(" in result
        # Should not have DTO parameter
        assert "ReqDto" not in result

    def test_method_only_mode(self) -> None:
        """Test generating only method signature without class."""
        result = generate_service_class(
            request_name="createPost",
            service_class_name="Post",
            generate_classes=False,
            has_request_dto=True,
            request_dto_class="CreatePostReqDto",
        )

        # Should not have class declaration
        assert "abstract class" not in result
        assert "extends ApiService" not in result

        # Should only have method
        assert "Future<Response<dynamic>> createPost(" in result
        assert "final CreatePostReqDto createPostReq," in result


class TestGenerateServiceImplClass:
    """Tests for generate_service_impl_class function."""

    def test_full_class_basic(self) -> None:
        """Test generating full service implementation class."""
        result = generate_service_impl_class(
            has_named_dio=False,
            dio_name_tag=None,
            service_class_name="User",
            generate_classes=True,
            method_name="getUser",
            url="/api/users/{id}",
            http_method="get",
            has_request_dto=True,
            request_dto_class="GetUserReqDto",
        )

        # Check class declaration and annotation
        assert "@LazySingleton(as: UserService)" in result
        assert "class UserServiceImpl extends UserService {" in result

        # Check constructor (basic Dio)
        assert "UserServiceImpl(super.dio);" in result

        # Check method implementation
        assert "@override" in result
        assert "Future<Response<dynamic>> getUser(" in result
        assert "return request(" in result
        assert "url: '/api/users/{id}'," in result
        assert "method: HttpMethodType.get," in result
        assert "reqDto: getUserReq," in result

    def test_named_dio_injection(self) -> None:
        """Test service implementation with named Dio."""
        result = generate_service_impl_class(
            has_named_dio=True,
            dio_name_tag="authenticated",
            service_class_name="User",
            generate_classes=True,
            method_name="getUser",
            url="/api/users",
            http_method="get",
            has_request_dto=False,
        )

        # Check named Dio in constructor
        assert "UserServiceImpl(@Named('authenticated') super.dio);" in result

    def test_without_request_dto(self) -> None:
        """Test service implementation without request DTO."""
        result = generate_service_impl_class(
            has_named_dio=False,
            dio_name_tag=None,
            service_class_name="Product",
            generate_classes=True,
            method_name="getProducts",
            url="/api/products",
            http_method="get",
            has_request_dto=False,
        )

        # Should not have reqDto parameter in request call
        assert "reqDto:" not in result

        # Method should have no parameters
        assert "Future<Response<dynamic>> getProducts(" in result

    def test_method_only_mode(self) -> None:
        """Test generating only method implementation."""
        result = generate_service_impl_class(
            has_named_dio=False,
            dio_name_tag=None,
            service_class_name="User",
            generate_classes=False,
            method_name="createUser",
            url="/api/users",
            http_method="post",
            has_request_dto=True,
            request_dto_class="CreateUserReqDto",
        )

        # Should not have class declaration
        assert "@LazySingleton" not in result
        assert "class " not in result

        # Should have method implementation
        assert "@override" in result
        assert "Future<Response<dynamic>> createUser(" in result

    def test_different_http_methods(self) -> None:
        """Test service implementation with different HTTP methods."""
        methods = ["get", "post", "put", "delete"]

        for http_method in methods:
            result = generate_service_impl_class(
                has_named_dio=False,
                dio_name_tag=None,
                service_class_name="Test",
                generate_classes=True,
                method_name=f"test{http_method.capitalize()}",
                url="/api/test",
                http_method=http_method,
                has_request_dto=False,
            )

            assert f"method: HttpMethodType.{http_method}," in result


class TestGenerateRemoteDataSourceClass:
    """Tests for generate_remote_data_source_class function."""

    def test_full_class_with_single_response(self) -> None:
        """Test generating remote data source with single item response."""
        result = generate_remote_data_source_class(
            service_class_name="User",
            generate_classes=True,
            has_entity_wrapper=True,
            entity_wrapper="AppResult",
            request_name="getUser",
            response_class_name="GetUser",
            request_body='{"id": 1}',
            request_type=RequestType.REQUEST,
        )

        # Check class declaration
        assert "abstract class UserRemoteDataSource {" in result

        # Check method signature with parameters
        assert "Future<AppResult<GetUserResEntity?>> getUser(" in result
        assert "final GetUserReqDto getUserReq," in result

    def test_list_response_type(self) -> None:
        """Test generating remote data source with list response."""
        result = generate_remote_data_source_class(
            service_class_name="User",
            generate_classes=True,
            has_entity_wrapper=True,
            entity_wrapper="AppResult",
            request_name="getUsers",
            response_class_name="GetUsers",
            request_body="",
            request_type=RequestType.LIST_REQUEST,
        )

        # Check list return type
        assert "Future<AppResult<List<GetUsersResEntity?>>> getUsers(" in result

        # Should have no parameters
        assert "ReqDto" not in result or "getUsers(\n  );" in result

    def test_list_with_pages_response(self) -> None:
        """Test generating remote data source with paginated list response."""
        result = generate_remote_data_source_class(
            service_class_name="Product",
            generate_classes=True,
            has_entity_wrapper=True,
            entity_wrapper="AppResult",
            request_name="getProducts",
            response_class_name="GetProducts",
            request_body='{"page": 1}',
            request_type=RequestType.LIST_WITH_PAGES_REQUEST,
        )

        # Check paginated list return type
        assert "Future<AppResult<List<GetProductsResEntity?>>> getProducts(" in result

    def test_empty_request_type(self) -> None:
        """Test generating remote data source with empty response."""
        result = generate_remote_data_source_class(
            service_class_name="User",
            generate_classes=True,
            has_entity_wrapper=True,
            entity_wrapper="AppResult",
            request_name="deleteUser",
            response_class_name="DeleteUser",
            request_body='{"id": 1}',
            request_type=RequestType.EMPTY_REQUEST,
        )

        # Check dynamic return type for empty response
        assert "Future<dynamic> deleteUser(" in result

    def test_without_entity_wrapper(self) -> None:
        """Test generating remote data source without entity wrapper."""
        result = generate_remote_data_source_class(
            service_class_name="User",
            generate_classes=True,
            has_entity_wrapper=False,
            entity_wrapper="AppResult",
            request_name="getUser",
            response_class_name="GetUser",
            request_body='{"id": 1}',
            request_type=RequestType.REQUEST,
        )

        # Should not have wrapper
        assert "AppResult" not in result
        assert "Future<GetUserResEntity?> getUser(" in result

    def test_method_only_mode(self) -> None:
        """Test generating only method signature."""
        result = generate_remote_data_source_class(
            service_class_name="User",
            generate_classes=False,
            has_entity_wrapper=True,
            entity_wrapper="AppResult",
            request_name="getUser",
            response_class_name="GetUser",
            request_body='{"id": 1}',
            request_type=RequestType.REQUEST,
        )

        # Should not have class declaration
        assert "abstract class" not in result

        # Should have method
        assert "Future<AppResult<GetUserResEntity?>> getUser(" in result


class TestGenerateRemoteDataSourceImplClass:
    """Tests for generate_remote_data_source_impl_class function."""

    def test_full_class_single_request(self) -> None:
        """Test generating remote data source implementation for single item."""
        result = generate_remote_data_source_impl_class(
            request_name="getUser",
            request_type=RequestType.REQUEST,
            request_body='{"id": 1}',
            has_entity_wrapper=True,
            entity_wrapper="AppResult",
            response_class_name="GetUser",
            service_class_name="User",
            generate_classes=True,
            has_request_dto=True,
            request_dto_class_name="GetUserReqDto",
            response_dto_class_name="GetUserResDto",
        )

        # Check class declaration
        assert "@LazySingleton(as: UserRemoteDataSource)" in result
        assert "class UserRemoteDataSourceImpl extends BaseRemoteDataSource" in result
        assert "implements UserRemoteDataSource {" in result

        # Check service injection
        assert "UserRemoteDataSourceImpl(this._userService);" in result
        assert "final UserService _userService;" in result

        # Check method implementation for REQUEST type
        assert "@override" in result
        assert "Future<AppResult<GetUserResEntity?>> getUser(" in result
        assert "return request<GetUserResEntity, GetUserResDto>(" in result
        assert "fromJson: (final Map<String, dynamic>? map) => GetUserResDto.fromJson(map)," in result
        assert "request: () async => await _userService.getUser(getUserReq)," in result
        assert "mapper: (final GetUserResDto? response) => response?.mapToEntity()," in result

    def test_list_request_type(self) -> None:
        """Test generating remote data source implementation for list."""
        result = generate_remote_data_source_impl_class(
            request_name="getUsers",
            request_type=RequestType.LIST_REQUEST,
            request_body="",
            has_entity_wrapper=True,
            entity_wrapper="AppResult",
            response_class_name="GetUsers",
            service_class_name="User",
            generate_classes=True,
            has_request_dto=False,
            response_dto_class_name="GetUsersResDto",
        )

        # Check list request call
        assert "return listRequest<GetUsersResEntity, GetUsersResDto>(" in result
        assert "_userService.getUsers()" in result

    def test_list_with_pages_request_type(self) -> None:
        """Test generating remote data source implementation for paginated list."""
        result = generate_remote_data_source_impl_class(
            request_name="getProducts",
            request_type=RequestType.LIST_WITH_PAGES_REQUEST,
            request_body='{"page": 1}',
            has_entity_wrapper=True,
            entity_wrapper="AppResult",
            response_class_name="GetProducts",
            service_class_name="Product",
            generate_classes=True,
            has_request_dto=True,
            request_dto_class_name="GetProductsReqDto",
            response_dto_class_name="GetProductsResDto",
        )

        # Check paginated list request call
        assert "return listRequestWithPages<GetProductsResEntity, GetProductsResDto>(" in result

    def test_empty_request_type(self) -> None:
        """Test generating remote data source implementation for empty response."""
        result = generate_remote_data_source_impl_class(
            request_name="deleteUser",
            request_type=RequestType.EMPTY_REQUEST,
            request_body='{"id": 1}',
            has_entity_wrapper=True,
            entity_wrapper="AppResult",
            response_class_name="DeleteUser",
            service_class_name="User",
            generate_classes=True,
            has_request_dto=True,
            request_dto_class_name="DeleteUserReqDto",
        )

        # Check empty request call (no fromJson, no mapper)
        assert "return emptyRequest(" in result
        assert "request: () async => await _userService.deleteUser(deleteUserReq)," in result
        assert "fromJson:" not in result
        assert "mapper:" not in result

    def test_method_only_mode(self) -> None:
        """Test generating only method implementation."""
        result = generate_remote_data_source_impl_class(
            request_name="getUser",
            request_type=RequestType.REQUEST,
            request_body='{"id": 1}',
            has_entity_wrapper=True,
            entity_wrapper="AppResult",
            response_class_name="GetUser",
            service_class_name="User",
            generate_classes=False,
            has_request_dto=True,
            request_dto_class_name="GetUserReqDto",
            response_dto_class_name="GetUserResDto",
        )

        # Should not have class declaration
        assert "@LazySingleton" not in result
        assert "class " not in result

        # Should have method
        assert "@override" in result
        assert "Future<AppResult<GetUserResEntity?>> getUser(" in result


class TestGenerateRepositoryClass:
    """Tests for generate_repository_class function."""

    def test_full_class_with_params(self) -> None:
        """Test generating full repository class with parameters."""
        result = generate_repository_class(
            service_class_name="User",
            generate_classes=True,
            has_entity_wrapper=True,
            entity_wrapper="AppResult",
            request_name="getUser",
            response_class_name="GetUser",
            request_body='{"id": 1}',
            request_type=RequestType.REQUEST,
        )

        # Check class declaration
        assert "abstract class UserRepository {" in result

        # Check method with named parameters
        assert "Future<AppResult<GetUserResEntity?>> getUser({" in result
        assert "required final GetUserReqEntity getUserReq," in result
        assert "});" in result

    def test_without_params(self) -> None:
        """Test generating repository class without parameters."""
        result = generate_repository_class(
            service_class_name="User",
            generate_classes=True,
            has_entity_wrapper=True,
            entity_wrapper="AppResult",
            request_name="getUsers",
            response_class_name="GetUsers",
            request_body="",
            request_type=RequestType.LIST_REQUEST,
        )

        # Should have no parameters
        assert "Future<AppResult<List<GetUsersResEntity?>>> getUsers();" in result

    def test_list_response(self) -> None:
        """Test repository with list response type."""
        result = generate_repository_class(
            service_class_name="Product",
            generate_classes=True,
            has_entity_wrapper=True,
            entity_wrapper="AppResult",
            request_name="getProducts",
            response_class_name="GetProducts",
            request_body="",
            request_type=RequestType.LIST_REQUEST,
        )

        # Check list return type
        assert "Future<AppResult<List<GetProductsResEntity?>>>" in result

    def test_empty_response(self) -> None:
        """Test repository with empty response."""
        result = generate_repository_class(
            service_class_name="User",
            generate_classes=True,
            has_entity_wrapper=True,
            entity_wrapper="AppResult",
            request_name="deleteUser",
            response_class_name="DeleteUser",
            request_body='{"id": 1}',
            request_type=RequestType.EMPTY_REQUEST,
        )

        # Check dynamic return type
        assert "Future<dynamic> deleteUser({" in result

    def test_method_only_mode(self) -> None:
        """Test generating only method signature."""
        result = generate_repository_class(
            service_class_name="User",
            generate_classes=False,
            has_entity_wrapper=True,
            entity_wrapper="AppResult",
            request_name="getUser",
            response_class_name="GetUser",
            request_body='{"id": 1}',
            request_type=RequestType.REQUEST,
        )

        # Should not have class declaration
        assert "abstract class" not in result

        # Should have method
        assert "Future<AppResult<GetUserResEntity?>> getUser({" in result


class TestGenerateRepositoryImplClass:
    """Tests for generate_repository_impl_class function."""

    def test_full_class_with_params(self) -> None:
        """Test generating full repository implementation with parameters."""
        result = generate_repository_impl_class(
            service_class_name="User",
            generate_classes=True,
            has_entity_wrapper=True,
            entity_wrapper="AppResult",
            request_name="getUser",
            response_class_name="GetUser",
            request_body='{"id": 1}',
            request_query_params="",
            request_type=RequestType.REQUEST,
        )

        # Check class declaration
        assert "@LazySingleton(as: UserRepository)" in result
        assert "class UserRepositoryImpl implements UserRepository {" in result

        # Check data source injection
        assert "UserRepositoryImpl(" in result
        assert "this._userRemoteDataSource," in result
        assert "final UserRemoteDataSource _userRemoteDataSource;" in result

        # Check method implementation
        assert "@override" in result
        assert "Future<AppResult<GetUserResEntity?>> getUser({" in result
        assert "required final GetUserReqEntity getUserReq," in result
        assert "final result = await _userRemoteDataSource.getUser(" in result
        assert "getUserReq.mapToDto()," in result
        assert "return result;" in result

    def test_without_params(self) -> None:
        """Test generating repository implementation without parameters."""
        result = generate_repository_impl_class(
            service_class_name="User",
            generate_classes=True,
            has_entity_wrapper=True,
            entity_wrapper="AppResult",
            request_name="getUsers",
            response_class_name="GetUsers",
            request_body="",
            request_query_params="",
            request_type=RequestType.LIST_REQUEST,
        )

        # Should call data source with no parameters
        assert "_userRemoteDataSource.getUsers()" in result
        # Should not have mapToDto call
        assert "mapToDto" not in result

    def test_with_query_params_only(self) -> None:
        """Test repository implementation with query params but no body."""
        result = generate_repository_impl_class(
            service_class_name="Product",
            generate_classes=True,
            has_entity_wrapper=True,
            entity_wrapper="AppResult",
            request_name="searchProducts",
            response_class_name="SearchProducts",
            request_body="",
            request_query_params='{"query": "test"}',
            request_type=RequestType.LIST_REQUEST,
        )

        # Should have parameters because of query params
        assert "required final SearchProductsReqEntity searchProductsReq," in result
        assert "searchProductsReq.mapToDto()," in result

    def test_method_only_mode(self) -> None:
        """Test generating only method implementation."""
        result = generate_repository_impl_class(
            service_class_name="User",
            generate_classes=False,
            has_entity_wrapper=True,
            entity_wrapper="AppResult",
            request_name="getUser",
            response_class_name="GetUser",
            request_body='{"id": 1}',
            request_query_params="",
            request_type=RequestType.REQUEST,
        )

        # Should not have class declaration
        assert "@LazySingleton" not in result
        assert "class " not in result

        # Should have method
        assert "@override" in result


class TestGenerateUseCaseClass:
    """Tests for generate_use_case_class function."""

    def test_use_case_with_params_and_response(self) -> None:
        """Test generating use case with parameters and response."""
        result = generate_use_case_class(
            service_class_name="User",
            generate_classes=True,
            has_entity_wrapper=True,
            entity_wrapper="AppResult",
            request_name="getUser",
            response_class_name="GetUser",
            request_body='{"id": 1}',
            request_query_params="",
            path_variable="",
            request_type=RequestType.REQUEST,
        )

        # Check class declaration
        assert "@lazySingleton" in result
        assert "class GetUserUseCase implements BaseUseCase<AppResult<GetUserResEntity?>, GetUserReqEntity> {" in result

        # Check repository injection
        assert "GetUserUseCase(this._userRepository);" in result
        assert "final UserRepository _userRepository;" in result

        # Check execute method
        assert "@override" in result
        assert "Future<AppResult<AppResult<GetUserResEntity?>>> execute(" in result
        assert "final GetUserReqEntity getUserReq," in result
        assert "return _userRepository.getUser({" in result
        assert "getUserReq: getUserReq," in result

    def test_use_case_no_params_with_response(self) -> None:
        """Test generating use case without parameters but with response."""
        result = generate_use_case_class(
            service_class_name="User",
            generate_classes=True,
            has_entity_wrapper=True,
            entity_wrapper="AppResult",
            request_name="getUsers",
            response_class_name="GetUsers",
            request_body="",
            request_query_params="",
            path_variable="",
            request_type=RequestType.LIST_REQUEST,
        )

        # Check base class for no params
        assert "class GetUsersUseCase implements BaseUseCaseNoParams<AppResult<List<GetUsersResEntity?>>> {" in result

        # Execute should have no parameters
        assert "Future<AppResult<AppResult<List<GetUsersResEntity?>>>> execute(" in result
        # Should not have parameter in execute
        assert "return _userRepository.getUsers()" in result

    def test_use_case_with_params_no_response(self) -> None:
        """Test generating use case with parameters but no response."""
        result = generate_use_case_class(
            service_class_name="User",
            generate_classes=True,
            has_entity_wrapper=True,
            entity_wrapper="AppResult",
            request_name="deleteUser",
            response_class_name="DeleteUser",
            request_body='{"id": 1}',
            request_query_params="",
            path_variable="",
            request_type=RequestType.EMPTY_REQUEST,
        )

        # Check base class for no response
        assert "class DeleteUserUseCase implements BaseUseCaseNoResponse<dynamic, DeleteUserReqEntity> {" in result

        # Check execute return type
        assert "Future<AppResult<dynamic>> execute(" in result
        assert "final DeleteUserReqEntity deleteUserReq," in result

    def test_use_case_with_path_variable(self) -> None:
        """Test use case recognizes path variable as parameter."""
        result = generate_use_case_class(
            service_class_name="Product",
            generate_classes=True,
            has_entity_wrapper=True,
            entity_wrapper="AppResult",
            request_name="getProduct",
            response_class_name="GetProduct",
            request_body="",
            request_query_params="",
            path_variable='{"id": 1}',
            request_type=RequestType.REQUEST,
        )

        # Should treat path variable as parameter
        assert "BaseUseCase<" in result
        assert "GetProductReqEntity" in result

    def test_use_case_with_query_params(self) -> None:
        """Test use case recognizes query params as parameter."""
        result = generate_use_case_class(
            service_class_name="Product",
            generate_classes=True,
            has_entity_wrapper=True,
            entity_wrapper="AppResult",
            request_name="searchProducts",
            response_class_name="SearchProducts",
            request_body="",
            request_query_params='{"query": "test"}',
            path_variable="",
            request_type=RequestType.LIST_REQUEST,
        )

        # Should treat query params as parameter
        assert "BaseUseCase<" in result
        assert "SearchProductsReqEntity" in result

    def test_use_case_list_response(self) -> None:
        """Test use case with list response type."""
        result = generate_use_case_class(
            service_class_name="Product",
            generate_classes=True,
            has_entity_wrapper=True,
            entity_wrapper="AppResult",
            request_name="getProducts",
            response_class_name="GetProducts",
            request_body="",
            request_query_params="",
            path_variable="",
            request_type=RequestType.LIST_REQUEST,
        )

        # Check list in base class
        assert "BaseUseCaseNoParams<AppResult<List<GetProductsResEntity?>>> {" in result
