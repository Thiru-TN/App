import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../constants/app_constants.dart';

class StorageService {
  static final StorageService _instance = StorageService._internal();
  factory StorageService() => _instance;
  StorageService._internal();
  
  final _secureStorage = const FlutterSecureStorage();
  SharedPreferences? _prefs;
  
  // Initialize shared preferences
  Future<void> init() async {
    _prefs = await SharedPreferences.getInstance();
  }
  
  // Secure Storage (for sensitive data like tokens)
  Future<void> saveToken(String token) async {
    await _secureStorage.write(
      key: AppConstants.keyAuthToken,
      value: token,
    );
  }
  
  Future<String?> getToken() async {
    return await _secureStorage.read(key: AppConstants.keyAuthToken);
  }
  
  Future<void> deleteToken() async {
    await _secureStorage.delete(key: AppConstants.keyAuthToken);
  }
  
  // Shared Preferences (for non-sensitive data)
  Future<void> saveUserId(String userId) async {
    await _prefs?.setString(AppConstants.keyUserId, userId);
  }
  
  String? getUserId() {
    return _prefs?.getString(AppConstants.keyUserId);
  }
  
  Future<void> saveUsername(String username) async {
    await _prefs?.setString(AppConstants.keyUsername, username);
  }
  
  String? getUsername() {
    return _prefs?.getString(AppConstants.keyUsername);
  }
  
  // Theme Settings
  Future<void> saveThemeMode(String themeMode) async {
    await _prefs?.setString(AppConstants.keyThemeMode, themeMode);
  }
  
  String getThemeMode() {
    return _prefs?.getString(AppConstants.keyThemeMode) ??
        AppConstants.defaultThemeMode;
  }
  
  Future<void> saveAccentColor(int colorValue) async {
    await _prefs?.setInt(AppConstants.keyAccentColor, colorValue);
  }
  
  int getAccentColor() {
    return _prefs?.getInt(AppConstants.keyAccentColor) ??
        AppConstants.defaultAccentColor;
  }
  
  // User Preferences
  Future<void> saveRegionId(int regionId) async {
    await _prefs?.setInt(AppConstants.keyRegionId, regionId);
  }
  
  int? getRegionId() {
    return _prefs?.getInt(AppConstants.keyRegionId);
  }
  
  Future<void> saveLanguageId(int languageId) async {
    await _prefs?.setInt(AppConstants.keyLanguageId, languageId);
  }
  
  int? getLanguageId() {
    return _prefs?.getInt(AppConstants.keyLanguageId);
  }
  
  // Onboarding
  Future<void> setOnboardingComplete(bool complete) async {
    await _prefs?.setBool(AppConstants.keyOnboardingComplete, complete);
  }
  
  bool isOnboardingComplete() {
    return _prefs?.getBool(AppConstants.keyOnboardingComplete) ?? false;
  }
  
  // Clear all data (on logout)
  Future<void> clearAll() async {
    await _secureStorage.deleteAll();
    await _prefs?.clear();
  }
  
  // Check if user is logged in
  Future<bool> isLoggedIn() async {
    final token = await getToken();
    return token != null && token.isNotEmpty;
  }
}
