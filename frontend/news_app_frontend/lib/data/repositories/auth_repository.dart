import '../../services/api_client.dart';
import '../models/user.dart';

class AuthRepository {
  final ApiClient _apiClient;
  
  AuthRepository(this._apiClient);
  
  Future<Map<String, dynamic>> register({
    required String username,
    required String password,
    required int regionId,
    required int languageId,
    required List<int> categoryIds,
  }) async {
    final response = await _apiClient.post(
      '/api/v1/auth/register',
      data: {
        'username': username,
        'password': password,
        'region_id': regionId,
        'language_id': languageId,
        'category_ids': categoryIds,
      },
    );
    return response.data;
  }
  
  Future<Map<String, dynamic>> login({
    required String username,
    required String password,
  }) async {
    final response = await _apiClient.post(
      '/api/v1/auth/login',
      data: {
        'username': username,
        'password': password,
      },
    );
    return response.data;
  }
  
  Future<void> logout() async {
    await _apiClient.post('/api/v1/user/logout');
  }
  
  Future<bool> checkTokenValidity() async {
    try {
      await _apiClient.get('/api/v1/user/profile');
      return true;
    } catch (e) {
      return false;
    }
  }
}
