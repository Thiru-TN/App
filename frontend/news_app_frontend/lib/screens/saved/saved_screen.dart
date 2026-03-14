import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../data/providers/saved_provider.dart';
import '../../widgets/news_card.dart';
import '../../widgets/loading_indicator.dart';
import '../../widgets/error_widget.dart';
import '../../widgets/bottom_nav_bar.dart';

class SavedScreen extends StatefulWidget {
  const SavedScreen({Key? key}) : super(key: key);
  
  @override
  State<SavedScreen> createState() => _SavedScreenState();
}

class _SavedScreenState extends State<SavedScreen>
    with SingleTickerProviderStateMixin {
  late TabController _tabController;
  
  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 2, vsync: this);
    Future.microtask(() {
      final savedProvider = context.read<SavedProvider>();
      savedProvider.loadSaved();
      savedProvider.loadLiked();
    });
  }
  
  @override
  void dispose() {
    _tabController.dispose();
    super.dispose();
  }
  
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Saved'),
        bottom: TabBar(
          controller: _tabController,
          tabs: const [
            Tab(text: 'Saved', icon: Icon(Icons.bookmark)),
            Tab(text: 'Liked', icon: Icon(Icons.favorite)),
          ],
        ),
      ),
      body: TabBarView(
        controller: _tabController,
        children: [
          _buildSavedTab(),
          _buildLikedTab(),
        ],
      ),
      bottomNavigationBar: const BottomNavBar(currentIndex: 2),
    );
  }
  
  Widget _buildSavedTab() {
    return Consumer<SavedProvider>(
      builder: (context, saved, _) {
        if (saved.isLoadingSaved) {
          return const LoadingIndicator(message: 'Loading saved articles...');
        }
        
        if (saved.error != null) {
          return ErrorDisplay(
            message: saved.error!,
            onRetry: () => saved.loadSaved(),
          );
        }
        
        if (saved.saved.isEmpty) {
          return const EmptyState(
            message: 'No saved articles yet.\nSave articles to read them later!',
            icon: Icons.bookmark_border,
          );
        }
        
        return RefreshIndicator(
          onRefresh: () async => saved.loadSaved(),
          child: ListView.builder(
            itemCount: saved.saved.length,
            itemBuilder: (context, index) {
              return NewsCard(
                article: saved.saved[index],
                onRemove: () => saved.removeFromSaved(saved.saved[index].id),
              );
            },
          ),
        );
      },
    );
  }
  
  Widget _buildLikedTab() {
    return Consumer<SavedProvider>(
      builder: (context, saved, _) {
        if (saved.isLoadingLiked) {
          return const LoadingIndicator(message: 'Loading liked articles...');
        }
        
        if (saved.error != null) {
          return ErrorDisplay(
            message: saved.error!,
            onRetry: () => saved.loadLiked(),
          );
        }
        
        if (saved.liked.isEmpty) {
          return const EmptyState(
            message: 'No liked articles yet.\nLike articles you enjoy!',
            icon: Icons.favorite_border,
          );
        }
        
        return RefreshIndicator(
          onRefresh: () async => saved.loadLiked(),
          child: ListView.builder(
            itemCount: saved.liked.length,
            itemBuilder: (context, index) {
              return NewsCard(
                article: saved.liked[index],
                onRemove: () => saved.removeFromLiked(saved.liked[index].id),
              );
            },
          ),
        );
      },
    );
  }
}
