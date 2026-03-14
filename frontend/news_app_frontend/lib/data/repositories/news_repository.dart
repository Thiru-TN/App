import '../../services/api_client.dart';
import '../models/article.dart';

class NewsRepository {
  final ApiClient _apiClient;
  
  NewsRepository(this._apiClient);
  
  Future<Map<String, dynamic>> getHomeFeed({int page = 1}) async {
    final response = await _apiClient.get(
      '/api/v1/news/home',
      queryParameters: {'page': page},
    );
    return response.data;
  }
  
  Future<List<Article>> getTopNews({
    String timeFilter = 'today',
    int? categoryId,
    int page = 1,
  }) async {
    final response = await _apiClient.get(
      '/api/v1/news/top',
      queryParameters: {
        'time_filter': timeFilter,
        if (categoryId != null) 'category_id': categoryId,
        'page': page,
      },
    );
    
    // Backend returns a list directly, not wrapped in 'articles' key
    final List<dynamic> articles = response.data is List ? response.data : response.data['articles'] ?? [];
    return articles.map((json) => Article.fromJson(json)).toList();
  }
  
  Future<List<Article>> searchArticles({
    required String query,
    int? categoryId,
    int page = 1,
  }) async {
    final response = await _apiClient.get(
      '/api/v1/news/search',
      queryParameters: {
        'q': query,  // Backend expects 'q' not 'query'
        if (categoryId != null) 'category_id': categoryId,
        'page': page,
      },
    );
    
    // Backend returns SearchResponse with 'results' key
    final searchData = response.data;
    final List<dynamic> articles = searchData['results'] ?? [];
    return articles.map((json) => Article.fromJson(json)).toList();
  }
  
  Future<List<Article>> getSavedArticles({int page = 1}) async {
    final response = await _apiClient.get(
      '/api/v1/news/saved',
      queryParameters: {'page': page},
    );
    
    // Backend returns a list directly
    final List<dynamic> articles = response.data is List ? response.data : response.data['articles'] ?? [];
    return articles.map((json) => Article.fromJson(json)).toList();
  }
  
  Future<List<Article>> getLikedArticles({int page = 1}) async {
    final response = await _apiClient.get(
      '/api/v1/news/liked',
      queryParameters: {'page': page},
    );
    
    // Backend returns a list directly
    final List<dynamic> articles = response.data is List ? response.data : response.data['articles'] ?? [];
    return articles.map((json) => Article.fromJson(json)).toList();
  }
}
