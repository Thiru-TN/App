import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../data/providers/feed_provider.dart';
import '../../widgets/news_card.dart';
import '../../widgets/loading_indicator.dart';
import '../../widgets/error_widget.dart';
import '../../widgets/bottom_nav_bar.dart';
import '../../core/routes/app_routes.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({Key? key}) : super(key: key);
  
  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  final ScrollController _scrollController = ScrollController();
  
  @override
  void initState() {
    super.initState();
    Future.microtask(() {
      context.read<FeedProvider>().loadFeed(refresh: true);
    });
    
    _scrollController.addListener(_onScroll);
  }
  
  @override
  void dispose() {
    _scrollController.dispose();
    super.dispose();
  }
  
  void _onScroll() {
    if (_scrollController.position.pixels >=
        _scrollController.position.maxScrollExtent * 0.9) {
      context.read<FeedProvider>().loadMore();
    }
  }
  
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Home'),
        actions: [
          IconButton(
            icon: const Icon(Icons.search),
            onPressed: () => Navigator.pushNamed(context, AppRoutes.search),
          ),
        ],
      ),
      body: Consumer<FeedProvider>(
        builder: (context, feed, _) {
          if (feed.isLoading && feed.latest.isEmpty) {
            return const LoadingIndicator(message: 'Loading your feed...');
          }
          
          if (feed.error != null && feed.latest.isEmpty) {
            return ErrorDisplay(
              message: feed.error!,
              onRetry: () => feed.loadFeed(refresh: true),
            );
          }
          
          if (feed.recommended.isEmpty &&
              feed.regional.isEmpty &&
              feed.latest.isEmpty) {
            return const EmptyState(
              message: 'No news available yet.\nPull down to refresh!',
              icon: Icons.newspaper,
            );
          }
          
          return RefreshIndicator(
            onRefresh: () => feed.loadFeed(refresh: true),
            child: ListView(
              controller: _scrollController,
              children: [
                // Recommended Section
                if (feed.recommended.isNotEmpty) ...[
                  _buildSectionHeader('Recommended for You'),
                  ...feed.recommended.map((article) => NewsCard(article: article)),
                  const Divider(height: 32),
                ],
                
                // Regional Section
                if (feed.regional.isNotEmpty) ...[
                  _buildSectionHeader('Trending in Your Region'),
                  SizedBox(
                    height: 280,
                    child: ListView.builder(
                      scrollDirection: Axis.horizontal,
                      padding: const EdgeInsets.symmetric(horizontal: 8),
                      itemCount: feed.regional.length,
                      itemBuilder: (context, index) {
                        return SizedBox(
                          width: 320,
                          child: NewsCard(article: feed.regional[index]),
                        );
                      },
                    ),
                  ),
                  const Divider(height: 32),
                ],
                
                // Latest Section
                if (feed.latest.isNotEmpty) ...[
                  _buildSectionHeader('Latest News'),
                  ...feed.latest.map((article) => NewsCard(article: article)),
                ],
                
                // Loading more indicator
                if (feed.isLoadingMore)
                  const Padding(
                    padding: EdgeInsets.all(16),
                    child: Center(child: CircularProgressIndicator()),
                  ),
                
                // End message
                if (!feed.hasMore && feed.latest.isNotEmpty)
                  Padding(
                    padding: const EdgeInsets.all(24),
                    child: Text(
                      'You\'re all caught up!',
                      style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                            color: Colors.grey,
                          ),
                      textAlign: TextAlign.center,
                    ),
                  ),
                
                const SizedBox(height: 80), // Bottom nav padding
              ],
            ),
          );
        },
      ),
      bottomNavigationBar: const BottomNavBar(currentIndex: 0),
    );
  }
  
  Widget _buildSectionHeader(String title) {
    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
      child: Text(
        title,
        style: Theme.of(context).textTheme.titleLarge?.copyWith(
              fontWeight: FontWeight.bold,
            ),
      ),
    );
  }
}
