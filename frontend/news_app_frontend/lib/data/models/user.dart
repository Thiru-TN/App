class User {
  final String id;
  final String username;
  final DateTime createdAt;
  final UserPreferences preferences;
  final Map<String, int> stats;
  
  User({
    required this.id,
    required this.username,
    required this.createdAt,
    required this.preferences,
    required this.stats,
  });
  
  factory User.fromJson(Map<String, dynamic> json) {
    return User(
      id: json['id'],
      username: json['username'],
      createdAt: DateTime.parse(json['created_at']),
      preferences: UserPreferences.fromJson(json['preferences']),
      stats: Map<String, int>.from(json['stats'] ?? {}),
    );
  }
  
  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'username': username,
      'created_at': createdAt.toIso8601String(),
      'preferences': preferences.toJson(),
      'stats': stats,
    };
  }
}

class UserPreferences {
  final String userId;
  final int? regionId;
  final int? languageId;
  final String themeMode;
  final String accentColor;
  final Map<int, double> categoryWeights;
  
  UserPreferences({
    required this.userId,
    this.regionId,
    this.languageId,
    required this.themeMode,
    required this.accentColor,
    required this.categoryWeights,
  });
  
  factory UserPreferences.fromJson(Map<String, dynamic> json) {
    return UserPreferences(
      userId: json['user_id'],
      regionId: json['region_id'],
      languageId: json['language_id'],
      themeMode: json['theme_mode'] ?? 'light',
      accentColor: json['accent_color'] ?? 'blue',
      categoryWeights: (json['category_weights'] as Map<String, dynamic>?)
              ?.map((key, value) => MapEntry(int.parse(key), value.toDouble())) ??
          {},
    );
  }
  
  Map<String, dynamic> toJson() {
    return {
      'user_id': userId,
      'region_id': regionId,
      'language_id': languageId,
      'theme_mode': themeMode,
      'accent_color': accentColor,
      'category_weights': categoryWeights.map(
        (key, value) => MapEntry(key.toString(), value),
      ),
    };
  }
}
