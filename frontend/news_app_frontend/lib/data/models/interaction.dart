import '../../core/constants/interaction_types.dart';

class Interaction {
  final String id;
  final String userId;
  final String articleId;
  final InteractionType interactionType;
  final int timeSpentSeconds;
  final DateTime createdAt;
  
  Interaction({
    required this.id,
    required this.userId,
    required this.articleId,
    required this.interactionType,
    required this.timeSpentSeconds,
    required this.createdAt,
  });
  
  factory Interaction.fromJson(Map<String, dynamic> json) {
    return Interaction(
      id: json['id'],
      userId: json['user_id'],
      articleId: json['article_id'],
      interactionType: InteractionTypeExtension.fromString(
        json['interaction_type'],
      ),
      timeSpentSeconds: json['time_spent_seconds'] ?? 0,
      createdAt: DateTime.parse(json['created_at']),
    );
  }
  
  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'user_id': userId,
      'article_id': articleId,
      'interaction_type': interactionType.value,
      'time_spent_seconds': timeSpentSeconds,
      'created_at': createdAt.toIso8601String(),
    };
  }
}

class InteractionCreate {
  final String articleId;
  final InteractionType interactionType;
  final int timeSpentSeconds;
  
  InteractionCreate({
    required this.articleId,
    required this.interactionType,
    this.timeSpentSeconds = 0,
  });
  
  Map<String, dynamic> toJson() {
    return {
      'article_id': articleId,
      'interaction_type': interactionType.value,
      'time_spent_seconds': timeSpentSeconds,
    };
  }
}
