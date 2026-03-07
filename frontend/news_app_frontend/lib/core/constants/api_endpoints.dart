class ApiEndpoints {
  // Base
  static const String apiV1 = '/api/v1';
  
  // Authentication
  static const String register = '$apiV1/auth/register';
  static const String login = '$apiV1/auth/login';
  
  // User
  static const String userProfile = '$apiV1/user/profile';
  static const String userPreferences = '$apiV1/user/preferences';
  static const String userLogout = '$apiV1/user/logout';
  static const String userDeleteAccount = '$apiV1/user/account';
  
  // News
  static const String newsHome = '$apiV1/news/home';
  static const String newsTop = '$apiV1/news/top';
  static const String newsSaved = '$apiV1/news/saved';
  static const String newsLiked = '$apiV1/news/liked';
  static const String newsSearch = '$apiV1/news/search';
  
  // Interactions
  static const String interactions = '$apiV1/interactions';
  static String interactionCheck(String articleId) =>
      '$interactions/check/$articleId';
  static String interactionDelete(String articleId, String type) =>
      '$interactions/$articleId/$type';
  
  // Admin (optional)
  static const String adminIngest = '$apiV1/admin/ingest';
  static const String adminIngestStatus = '$apiV1/admin/ingest/status';
  
  // Health
  static const String health = '/health';
}
