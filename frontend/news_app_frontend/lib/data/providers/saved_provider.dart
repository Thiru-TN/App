import 'package:flutter/foundation.dart';
import '../repositories/news_repository.dart';
import '../models/article.dart';

class SavedProvider with ChangeNotifier {
  final NewsRepository _newsRepository;
  
  List<Article> _saved = [];
  List<Article> _liked = [];
  bool _isLoadingSaved = false;
  bool _isLoadingLiked = false;
  String? _error;
  
  SavedProvider(this._newsRepository);
  
  List<Article> get saved => _saved;
  List<Article> get liked => _liked;
  bool get isLoadingSaved => _isLoadingSaved;
  bool get isLoadingLiked => _isLoadingLiked;
  String? get error => _error;
  
  Future<void> loadSaved() async {
    _isLoadingSaved = true;
    _error = null;
    notifyListeners();
    
    try {
      _saved = await _newsRepository.getSavedArticles();
    } catch (e) {
      _error = e.toString();
    } finally {
      _isLoadingSaved = false;
      notifyListeners();
    }
  }
  
  Future<void> loadLiked() async {
    _isLoadingLiked = true;
    _error = null;
    notifyListeners();
    
    try {
      _liked = await _newsRepository.getLikedArticles();
    } catch (e) {
      _error = e.toString();
    } finally {
      _isLoadingLiked = false;
      notifyListeners();
    }
  }
  
  void removeFromSaved(String articleId) {
    _saved.removeWhere((a) => a.id == articleId);
    notifyListeners();
  }
  
  void removeFromLiked(String articleId) {
    _liked.removeWhere((a) => a.id == articleId);
    notifyListeners();
  }
}
