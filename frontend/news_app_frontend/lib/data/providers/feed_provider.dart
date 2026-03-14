import 'package:flutter/foundation.dart';
import '../repositories/news_repository.dart';
import '../models/article.dart';

class FeedProvider with ChangeNotifier {
  final NewsRepository _newsRepository;
  
  List<Article> _recommended = [];
  List<Article> _regional = [];
  List<Article> _latest = [];
  
  bool _isLoading = false;
  bool _isLoadingMore = false;
  String? _error;
  int _currentPage = 1;
  bool _hasMore = true;
  
  FeedProvider(this._newsRepository);
  
  List<Article> get recommended => _recommended;
  List<Article> get regional => _regional;
  List<Article> get latest => _latest;
  bool get isLoading => _isLoading;
  bool get isLoadingMore => _isLoadingMore;
  String? get error => _error;
  bool get hasMore => _hasMore;
  
  Future<void> loadFeed({bool refresh = false}) async {
    if (refresh) {
      _currentPage = 1;
      _hasMore = true;
    }
    
    _isLoading = true;
    _error = null;
    notifyListeners();
    
    try {
      final response = await _newsRepository.getHomeFeed(page: _currentPage);
      
      if (refresh) {
        _recommended = (response['recommended'] as List)
            .map((json) => Article.fromJson(json))
            .toList();
        _regional = (response['regional'] as List)
            .map((json) => Article.fromJson(json))
            .toList();
        _latest = (response['latest'] as List)
            .map((json) => Article.fromJson(json))
            .toList();
      } else {
        _latest.addAll(
          (response['latest'] as List)
              .map((json) => Article.fromJson(json))
              .toList(),
        );
      }
      
      _hasMore = (response['latest'] as List).length >= 20;
      _currentPage++;
    } catch (e) {
      _error = e.toString();
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }
  
  Future<void> loadMore() async {
    if (_isLoadingMore || !_hasMore) return;
    
    _isLoadingMore = true;
    notifyListeners();
    
    try {
      final response = await _newsRepository.getHomeFeed(page: _currentPage);
      
      _latest.addAll(
        (response['latest'] as List)
            .map((json) => Article.fromJson(json))
            .toList(),
      );
      
      _hasMore = (response['latest'] as List).length >= 20;
      _currentPage++;
    } catch (e) {
      _error = e.toString();
    } finally {
      _isLoadingMore = false;
      notifyListeners();
    }
  }
  
  void removeArticle(String articleId) {
    _recommended.removeWhere((a) => a.id == articleId);
    _regional.removeWhere((a) => a.id == articleId);
    _latest.removeWhere((a) => a.id == articleId);
    notifyListeners();
  }
}
