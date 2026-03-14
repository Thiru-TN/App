import '../../services/api_client.dart';
import '../models/user.dart';
import '../models/category.dart';

class UserRepository {
  final ApiClient _apiClient;
  
  UserRepository(this._apiClient);
  
  Future<User> getProfile() async {
    final response = await _apiClient.get('/api/v1/user/profile');
    return User.fromJson(response.data);
  }
  
  Future<UserPreferences> getPreferences() async {
    final response = await _apiClient.get('/api/v1/user/preferences');
    return UserPreferences.fromJson(response.data);
  }
  
  Future<void> updatePreferences({
    int? regionId,
    int? languageId,
    String? themeMode,
    String? accentColor,
    List<int>? categoryIds,
  }) async {
    await _apiClient.put(
      '/api/v1/user/preferences',
      data: {
        if (regionId != null) 'region_id': regionId,
        if (languageId != null) 'language_id': languageId,
        if (themeMode != null) 'theme_mode': themeMode,
        if (accentColor != null) 'accent_color': accentColor,
        if (categoryIds != null) 'category_ids': categoryIds,
      },
    );
  }
  
  Future<Map<int, double>> getCategoryWeights() async {
    final response = await _apiClient.get('/api/v1/user/category-weights');
    final Map<String, dynamic> weights = response.data['weights'];
    return weights.map((key, value) => MapEntry(int.parse(key), value.toDouble()));
  }
  
  Future<void> deleteAccount() async {
    await _apiClient.delete('/api/v1/user/account');
  }
  
  // Get available regions, languages, categories
  Future<List<Map<String, dynamic>>> getRegions() async {
    final response = await _apiClient.get('/api/v1/user/regions');
    return List<Map<String, dynamic>>.from(response.data['regions']);
  }
  
  Future<List<Map<String, dynamic>>> getLanguages() async {
    final response = await _apiClient.get('/api/v1/user/languages');
    return List<Map<String, dynamic>>.from(response.data['languages']);
  }
  
  Future<List<Category>> getCategories() async {
    final response = await _apiClient.get('/api/v1/user/categories');
    final List<dynamic> categories = response.data['categories'];
    return categories.map((json) => Category.fromJson(json)).toList();
  }
}
