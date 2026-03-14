import 'package:flutter/material.dart';
import '../utils/storage.dart';
import '../constants/app_constants.dart';

class ThemeProvider extends ChangeNotifier {
  ThemeMode _themeMode = ThemeMode.light;
  Color _accentColor = Color(AppConstants.defaultAccentColor);
  final StorageService _storage = StorageService();
  
  ThemeMode get themeMode => _themeMode;
  Color get accentColor => _accentColor;
  
  bool get isDarkMode => _themeMode == ThemeMode.dark;
  
  ThemeProvider() {
    _loadFromStorage();
  }
  
  // Load theme settings from storage
  Future<void> _loadFromStorage() async {
    final themeModeStr = _storage.getThemeMode();
    _themeMode = themeModeStr == 'dark'
        ? ThemeMode.dark
        : themeModeStr == 'system'
            ? ThemeMode.system
            : ThemeMode.light;
    
    final colorValue = _storage.getAccentColor();
    _accentColor = Color(colorValue);
    
    notifyListeners();
  }
  
  // Set theme mode
  Future<void> setThemeMode(ThemeMode mode) async {
    _themeMode = mode;
    final modeStr = mode == ThemeMode.dark
        ? 'dark'
        : mode == ThemeMode.system
            ? 'system'
            : 'light';
    await _storage.saveThemeMode(modeStr);
    notifyListeners();
  }
  
  // Toggle between light and dark
  Future<void> toggleTheme() async {
    final newMode = _themeMode == ThemeMode.light
        ? ThemeMode.dark
        : ThemeMode.light;
    await setThemeMode(newMode);
  }
  
  // Set accent color
  Future<void> setAccentColor(Color color) async {
    _accentColor = color;
    await _storage.saveAccentColor(color.value);
    notifyListeners();
  }
  
  // Predefined accent colors
  static const List<Color> accentColors = [
    Color(0xFF2196F3), // Blue
    Color(0xFFF44336), // Red
    Color(0xFF4CAF50), // Green
    Color(0xFFFF9800), // Orange
    Color(0xFF9C27B0), // Purple
    Color(0xFF00BCD4), // Cyan
    Color(0xFFFFEB3B), // Yellow
    Color(0xFF795548), // Brown
  ];
}
