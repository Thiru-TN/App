import '../../services/api_client.dart';
import '../models/interaction.dart';
import '../../core/constants/interaction_types.dart';

class InteractionRepository {
  final ApiClient _apiClient;

  InteractionRepository(this._apiClient);

  Future<void> recordInteraction({
    required String articleId,
    required InteractionType type,
    int timeSpentSeconds = 0,
  }) async {
    await _apiClient.post(
      '/api/v1/interactions',
      data: {
        'article_id': articleId,
        'interaction_type': type.value,
        'time_spent_seconds': timeSpentSeconds,
      },
    );
  }

  Future<void> like(String articleId) async {
    await recordInteraction(articleId: articleId, type: InteractionType.like);
  }

  Future<void> unlike(String articleId) async {
    await _apiClient.delete('/api/v1/interactions/$articleId/like');
  }

  Future<void> save(String articleId) async {
    await recordInteraction(articleId: articleId, type: InteractionType.save);
  }

  Future<void> unsave(String articleId) async {
    await _apiClient.delete('/api/v1/interactions/$articleId/save');
  }

  Future<void> notInterested(String articleId) async {
    await recordInteraction(articleId: articleId, type: InteractionType.notInterested);
  }

  Future<void> undoNotInterested(String articleId) async {
    await _apiClient.delete('/api/v1/interactions/$articleId/not_interested');
  }

  /// Fetch like/save/hidden status for an article in a single request.
  Future<Map<String, bool>> getArticleStatus(String articleId) async {
    try {
      final response = await _apiClient.get('/api/v1/interactions/status/$articleId');
      final data = response.data as Map<String, dynamic>;
      return {
        'liked': data['liked'] == true,
        'saved': data['saved'] == true,
        'hidden': data['hidden'] == true,
      };
    } catch (_) {
      return {'liked': false, 'saved': false, 'hidden': false};
    }
  }
}
