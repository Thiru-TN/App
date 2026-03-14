import 'package:flutter/foundation.dart';
import '../repositories/auth_repository.dart';
import '../repositories/user_repository.dart';
import '../models/user.dart';
import '../../core/utils/storage.dart';
import '../../services/api_client.dart';

class AuthProvider with ChangeNotifier {
  final AuthRepository _authRepository;
  final UserRepository _userRepository;
  final StorageService _storage;
  final ApiClient _apiClient;
  
  User? _currentUser;
  bool _isAuthenticated = false;
  bool _isLoading = false;
  String? _error;
  
  AuthProvider(
    this._authRepository,
    this._userRepository,
    this._storage,
    this._apiClient,
  );
  
  User? get currentUser => _currentUser;
  bool get isAuthenticated => _isAuthenticated;
  bool get isLoading => _isLoading;
  String? get error => _error;
  
  Future<void> autoLogin() async {
    _isLoading = true;
    notifyListeners();
    
    try {
      final token = await _storage.getAuthToken();
      if (token != null) {
        _apiClient.setAuthToken(token);
        final isValid = await _authRepository.checkTokenValidity();
        
        if (isValid) {
          _currentUser = await _userRepository.getProfile();
          _isAuthenticated = true;
        } else {
          await logout();
        }
      }
    } catch (e) {
      _error = e.toString();
      await logout();
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }
  
  Future<bool> register({
    required String username,
    required String password,
    required int regionId,
    required int languageId,
    required List<int> categoryIds,
  }) async {
    _isLoading = true;
    _error = null;
    notifyListeners();
    
    try {
      final response = await _authRepository.register(
        username: username,
        password: password,
        regionId: regionId,
        languageId: languageId,
        categoryIds: categoryIds,
      );
      
      final token = response['access_token'];
      await _storage.saveAuthToken(token);
      _apiClient.setAuthToken(token);
      
      _currentUser = await _userRepository.getProfile();
      _isAuthenticated = true;
      _isLoading = false;
      notifyListeners();
      return true;
    } catch (e) {
      _error = e.toString();
      _isLoading = false;
      notifyListeners();
      return false;
    }
  }
  
  Future<bool> login({
    required String username,
    required String password,
  }) async {
    _isLoading = true;
    _error = null;
    notifyListeners();
    
    try {
      final response = await _authRepository.login(
        username: username,
        password: password,
      );
      
      final token = response['access_token'];
      await _storage.saveAuthToken(token);
      _apiClient.setAuthToken(token);
      
      _currentUser = await _userRepository.getProfile();
      _isAuthenticated = true;
      _isLoading = false;
      notifyListeners();
      return true;
    } catch (e) {
      _error = e.toString();
      _isLoading = false;
      notifyListeners();
      return false;
    }
  }
  
  Future<void> logout() async {
    try {
      await _authRepository.logout();
    } catch (e) {
      // Ignore errors on logout
    }
    
    await _storage.clearAuthToken();
    _apiClient.clearAuthToken();
    _currentUser = null;
    _isAuthenticated = false;
    notifyListeners();
  }
  
  void clearError() {
    _error = null;
    notifyListeners();
  }
}
