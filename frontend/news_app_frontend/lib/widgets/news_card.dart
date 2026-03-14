import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:provider/provider.dart';
import 'package:url_launcher/url_launcher.dart';
import 'package:intl/intl.dart';
import '../data/models/article.dart';
import '../data/repositories/interaction_repository.dart';
import '../data/providers/feed_provider.dart';
import '../core/constants/interaction_types.dart';

class NewsCard extends StatefulWidget {
  final Article article;
  final VoidCallback? onRemove;

  const NewsCard({
    Key? key,
    required this.article,
    this.onRemove,
  }) : super(key: key);

  @override
  State<NewsCard> createState() => _NewsCardState();
}

class _NewsCardState extends State<NewsCard> {
  bool _isLiked = false;
  bool _isSaved = false;
  bool _isLikeLoading = false;
  bool _isSaveLoading = false;

  @override
  void initState() {
    super.initState();
    _loadInteractionStatus();
  }

  Future<void> _loadInteractionStatus() async {
    try {
      final repo = context.read<InteractionRepository>();
      final status = await repo.getArticleStatus(widget.article.id);
      if (mounted) {
        setState(() {
          _isLiked = status['liked'] ?? false;
          _isSaved = status['saved'] ?? false;
        });
      }
    } catch (_) {
      // Silently fail — status defaults to false
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);

    return Card(
      margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      child: InkWell(
        onTap: () => _openArticle(context),
        borderRadius: BorderRadius.circular(12),
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Header: Category icon + Source + Time
              Row(
                children: [
                  Icon(
                    _getCategoryIcon(),
                    size: 16,
                    color: theme.colorScheme.primary,
                  ),
                  const SizedBox(width: 6),
                  Expanded(
                    child: Text(
                      '${widget.article.sourceName ?? "News"} • ${_formatTime(widget.article.publishedAt)}',
                      style: theme.textTheme.bodySmall,
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                    ),
                  ),
                  if (widget.article.category != null)
                    Container(
                      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                      decoration: BoxDecoration(
                        color: theme.colorScheme.primaryContainer,
                        borderRadius: BorderRadius.circular(12),
                      ),
                      child: Text(
                        widget.article.category!,
                        style: theme.textTheme.labelSmall?.copyWith(
                          color: theme.colorScheme.onPrimaryContainer,
                        ),
                      ),
                    ),
                ],
              ),
              const SizedBox(height: 10),

              // Title
              Text(
                widget.article.title,
                style: theme.textTheme.titleMedium?.copyWith(
                  fontWeight: FontWeight.bold,
                ),
                maxLines: 2,
                overflow: TextOverflow.ellipsis,
              ),

              // Summary
              if (widget.article.summary != null) ...[
                const SizedBox(height: 6),
                Text(
                  widget.article.summary!,
                  style: theme.textTheme.bodyMedium,
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                ),
              ],
              const SizedBox(height: 14),

              // Action Buttons
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Row(
                    children: [
                      _buildIconButton(
                        icon: _isLiked ? Icons.favorite : Icons.favorite_border,
                        label: 'Like',
                        isActive: _isLiked,
                        isLoading: _isLikeLoading,
                        color: Colors.red,
                        onTap: _toggleLike,
                      ),
                      const SizedBox(width: 4),
                      _buildIconButton(
                        icon: _isSaved ? Icons.bookmark : Icons.bookmark_border,
                        label: 'Save',
                        isActive: _isSaved,
                        isLoading: _isSaveLoading,
                        color: theme.colorScheme.primary,
                        onTap: _toggleSave,
                      ),
                      const SizedBox(width: 4),
                      _buildIconButton(
                        icon: Icons.share_outlined,
                        label: 'Share',
                        onTap: _share,
                      ),
                    ],
                  ),
                  _buildIconButton(
                    icon: Icons.visibility_off_outlined,
                    label: 'Hide',
                    onTap: _notInterested,
                  ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildIconButton({
    required IconData icon,
    required String label,
    required VoidCallback onTap,
    bool isActive = false,
    bool isLoading = false,
    Color? color,
  }) {
    final theme = Theme.of(context);
    final activeColor = color ?? theme.colorScheme.primary;

    return InkWell(
      onTap: isLoading ? null : onTap,
      borderRadius: BorderRadius.circular(8),
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            if (isLoading)
              SizedBox(
                width: 18,
                height: 18,
                child: CircularProgressIndicator(strokeWidth: 2, color: activeColor),
              )
            else
              Icon(
                icon,
                size: 20,
                color: isActive ? activeColor : theme.iconTheme.color?.withOpacity(0.7),
              ),
            const SizedBox(width: 4),
            Text(
              label,
              style: theme.textTheme.bodySmall?.copyWith(
                color: isActive ? activeColor : null,
                fontWeight: isActive ? FontWeight.w600 : null,
              ),
            ),
          ],
        ),
      ),
    );
  }

  IconData _getCategoryIcon() {
    return widget.article.getCategoryIcon();
  }

  String _formatTime(DateTime dt) {
    final now = DateTime.now();
    final diff = now.difference(dt);
    if (diff.inDays == 0) {
      return DateFormat('h:mm a').format(dt);
    } else if (diff.inDays < 7) {
      return DateFormat('MMM d, h:mm a').format(dt);
    } else {
      return DateFormat('MMM d, yyyy').format(dt);
    }
  }

  Future<void> _openArticle(BuildContext context) async {
    final interactionRepo = context.read<InteractionRepository>();
    try {
      // Record click (non-blocking)
      interactionRepo.recordInteraction(
        articleId: widget.article.id,
        type: InteractionType.click,
      ).catchError((_) {});

      final uri = Uri.parse(widget.article.url);
      if (await canLaunchUrl(uri)) {
        await launchUrl(uri, mode: LaunchMode.externalApplication);
      }
    } catch (e) {
      if (context.mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Could not open article: $e')),
        );
      }
    }
  }

  Future<void> _toggleLike() async {
    // Optimistic update
    final wasLiked = _isLiked;
    setState(() {
      _isLiked = !_isLiked;
      _isLikeLoading = true;
    });

    try {
      final repo = context.read<InteractionRepository>();
      if (wasLiked) {
        await repo.unlike(widget.article.id);
      } else {
        await repo.like(widget.article.id);
      }
    } catch (e) {
      // Revert on failure
      if (mounted) {
        setState(() => _isLiked = wasLiked);
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Failed to ${wasLiked ? "unlike" : "like"}: $e')),
        );
      }
    } finally {
      if (mounted) setState(() => _isLikeLoading = false);
    }
  }

  Future<void> _toggleSave() async {
    final wasSaved = _isSaved;
    setState(() {
      _isSaved = !_isSaved;
      _isSaveLoading = true;
    });

    try {
      final repo = context.read<InteractionRepository>();
      if (wasSaved) {
        await repo.unsave(widget.article.id);
      } else {
        await repo.save(widget.article.id);
      }
    } catch (e) {
      if (mounted) {
        setState(() => _isSaved = wasSaved);
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Failed to ${wasSaved ? "unsave" : "save"}: $e')),
        );
      }
    } finally {
      if (mounted) setState(() => _isSaveLoading = false);
    }
  }

  Future<void> _share() async {
    final url = widget.article.url;
    final title = widget.article.title;

    if (kIsWeb) {
      // On web: copy URL to clipboard
      await Clipboard.setData(ClipboardData(text: '$title\n$url'));
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('Link copied to clipboard'),
            duration: Duration(seconds: 2),
          ),
        );
      }
    } else {
      // On mobile: open share sheet via url_launcher
      final shareUri = Uri.parse('https://wa.me/?text=${Uri.encodeComponent("$title\n$url")}');
      try {
        await Clipboard.setData(ClipboardData(text: '$title\n$url'));
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(
              content: Text('Link copied to clipboard'),
              duration: Duration(seconds: 2),
            ),
          );
        }
      } catch (_) {}
    }
  }

  Future<void> _notInterested() async {
    try {
      final repo = context.read<InteractionRepository>();
      await repo.notInterested(widget.article.id);

      if (widget.onRemove != null) {
        widget.onRemove!();
      } else if (mounted) {
        context.read<FeedProvider>().removeArticle(widget.article.id);
      }

      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: const Text('Article hidden'),
            duration: const Duration(seconds: 4),
            action: SnackBarAction(
              label: 'Undo',
              onPressed: _undoNotInterested,
            ),
          ),
        );
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Error hiding article: $e')),
        );
      }
    }
  }

  Future<void> _undoNotInterested() async {
    try {
      final repo = context.read<InteractionRepository>();
      await repo.undoNotInterested(widget.article.id);
      if (mounted) {
        context.read<FeedProvider>().loadFeed(refresh: true);
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Error restoring article: $e')),
        );
      }
    }
  }
}
