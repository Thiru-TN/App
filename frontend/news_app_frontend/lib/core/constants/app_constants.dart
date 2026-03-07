class AppConstants {
  // App Info
  static const String appName = 'News App';
  static const String appVersion = '1.0.0';
  
  // API Configuration
  static const String apiBaseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://localhost:8000',
  );
  
  // Storage Keys
  static const String keyAuthToken = 'auth_token';
  static const String keyUserId = 'user_id';
  static const String keyUsername = 'username';
  static const String keyThemeMode = 'theme_mode';
  static const String keyAccentColor = 'accent_color';
  static const String keyRegionId = 'region_id';
  static const String keyLanguageId = 'language_id';
  static const String keyOnboardingComplete = 'onboarding_complete';
  
  // Default Values
  static const int defaultPageSize = 20;
  static const int defaultTimeout = 30; // seconds
  static const String defaultThemeMode = 'light';
  static const int defaultAccentColor = 0xFF2196F3; // Blue
  
  // Pagination
  static const int articlesPerPage = 20;
  static const int maxArticlesPerPage = 50;
  
  // Cache Duration
  static const Duration cacheDuration = Duration(minutes: 15);
  static const Duration tokenRefreshThreshold = Duration(minutes: 5);
  
  // Time Filters
  static const List<String> timeFilters = ['today', 'week', 'month'];
  
  // Interaction Types
  static const String interactionClick = 'click';
  static const String interactionLike = 'like';
  static const String interactionSave = 'save';
  static const String interactionNotInterested = 'not_interested';
}
