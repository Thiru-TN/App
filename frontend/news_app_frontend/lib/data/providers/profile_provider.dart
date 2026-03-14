import 'package:flutter/foundation.dart';
import '../repositories/user_repository.dart';
import '../models/user.dart';
import '../models/category.dart' as models;

class ProfileProvider with ChangeNotifier {
  final UserRepository _userRepository;
  
  UserPreferences? _preferences;
  List<models.Category> _allCategories = [];
  Map<int, double> _categoryWeights = {};
  bool _isLoading = false;
  String? _error;
  
  ProfileProvider(this._userRepository);
  
  UserPreferences? get preferences => _preferences;
  List<models.Category> get allCategories => _allCategories;
  Map<int, double> get categoryWeights => _categoryWeights;
  bool get isLoading => _isLoading;
  String? get error => _error;
  
  Future<void> loadPreferences() async {
    _isLoading = true;
    _error = null;
    notifyListeners();
    
    try {
      _preferences = await _userRepository.getPreferences();
      _allCategories = await _userRepository.getCategories();
      _categoryWeights = await _userRepository.getCategoryWeights();
    } catch (e) {
      _error = e.toString();
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }
  
  Future<bool> updatePreferences({
    int? regionId,
    int? languageId,
    String? themeMode,
    String? accentColor,
    List<int>? categoryIds,
  }) async {
    _isLoading = true;
    _error = null;
    notifyListeners();
    
    try {
      await _userRepository.updatePreferences(
        regionId: regionId,
        languageId: languageId,
        themeMode: themeMode,
        accentColor: accentColor,
        categoryIds: categoryIds,
      );
      
      await loadPreferences();
      return true;
    } catch (e) {
      _error = e.toString();
      _isLoading = false;
      notifyListeners();
      return false;
    }
  }
}
