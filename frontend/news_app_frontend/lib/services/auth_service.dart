import 'package:dio/dio.dart';
import '../core/constants/api_endpoints.dart';
import '../core/utils/storage.dart';
import '../data/models/user.dart';
import 'api_client.dart';

class AuthService {
  final ApiClient _apiClient = ApiClient();
  final StorageService _storage = StorageService();
  
  // Register new user
  Future<Map<String, dynamic>> register({
    required String username,
    required String password,
    required int regionId,
    required int languageId,
    required List<int> categoryIds,
  }) async {
    try {
      final response = await _apiClient.dio.post(
        ApiEndpoints.register,
        data: {
          'username': username,
          'password': password,
          'region_id': regionId,
          'language_id': languageId,
          'category_ids': categoryIds,
        },
      );
      
      // Save token
      final token = response.data['access_token'];
      await _storage.saveToken(token);
      await _storage.saveUsername(username);
      
      return {
        'success': true,
        'token': token,
      };
    } on DioException catch (e) {
      return {
        'success': false,
        'error': _apiClient.getErrorMessage(e),
      };
    }
  }
  
  // Login user
  Future<Map<String, dynamic>> login({
    required String username,
    required String password,
  }) async {
    try {
      final response = await _apiClient.dio.post(
        ApiEndpoints.login,
        data: {
          'username': username,
          'password': password,
        },
      );
      
      // Save token
      final token = response.data['access_token'];
      await _storage.saveToken(token);
      await _storage.saveUsername(username);
      
      return {
        'success': true,
        'token': token,
      };
    } on DioException catch (e) {
      return {
        'success': false,
        'error': _apiClient.getErrorMessage(e),
      };
    }
  }
  
  // Logout user
  Future<void> logout() async {
    try {
      // Call logout endpoint (optional, since JWT is stateless)
      await _apiClient.dio.post(ApiEndpoints.userLogout);
    } catch (e) {
      // Ignore errors on logout
    } finally {
      // Clear local storage
      await _storage.clearAll();
    }
  }
  
  // Check if user is logged in
  Future<bool> isLoggedIn() async {
    return await _storage.isLoggedIn();
  }
  
  // Auto-login check
  Future<bool> checkAuth() async {
    final token = await _storage.getToken();
    if (token == null || token.isEmpty) {
      return false;
    }
    
    // Optionally verify token with backend
    try {
      await _apiClient.dio.get(ApiEndpoints.userProfile);
      return true;
    } catch (e) {
      // Token invalid, clear storage
      await _storage.clearAll();
      return false;
    }
  }
  
  // Get current user profile
  Future<User?> getCurrentUser() async {
    try {
      final response = await _apiClient.dio.get(ApiEndpoints.userProfile);
      return User.fromJson(response.data);
    } catch (e) {
      return null;
    }
  }
}
