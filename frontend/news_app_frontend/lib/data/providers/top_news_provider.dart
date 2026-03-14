import 'package:flutter/foundation.dart';
import '../repositories/news_repository.dart';
import '../models/article.dart';

class TopNewsProvider with ChangeNotifier {
  final NewsRepository _newsRepository;
  
  List<Article> _articles = [];
  String _currentTimeFilter = 'today';
  int? _selectedCategory;
  bool _isLoading = false;
  String? _error;
  
  TopNewsProvider(this._newsRepository);
  
  List<Article> get articles => _articles;
  String get currentTimeFilter => _currentTimeFilter;
  int? get selectedCategory => _selectedCategory;
  bool get isLoading => _isLoading;
  String? get error => _error;
  
  Future<void> loadTopNews({
    String? timeFilter,
    int? categoryId,
  }) async {
    if (timeFilter != null) _currentTimeFilter = timeFilter;
    if (categoryId != null) _selectedCategory = categoryId;
    
    _isLoading = true;
    _error = null;
    notifyListeners();
    
    try {
      _articles = await _newsRepository.getTopNews(
        timeFilter: _currentTimeFilter,
        categoryId: _selectedCategory,
      );
    } catch (e) {
      _error = e.toString();
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }
  
  void changeFilter({String? timeFilter, int? categoryId}) {
    loadTopNews(timeFilter: timeFilter, categoryId: categoryId);
  }
  
  void clearCategoryFilter() {
    _selectedCategory = null;
    loadTopNews();
  }
}
