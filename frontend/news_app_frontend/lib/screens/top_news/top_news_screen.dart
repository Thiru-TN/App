import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../data/providers/top_news_provider.dart';
import '../../data/repositories/user_repository.dart';
import '../../data/models/category.dart';
import '../../widgets/news_card.dart';
import '../../widgets/loading_indicator.dart';
import '../../widgets/error_widget.dart';
import '../../widgets/bottom_nav_bar.dart';
import '../../widgets/category_chip.dart';

class TopNewsScreen extends StatefulWidget {
  const TopNewsScreen({Key? key}) : super(key: key);
  
  @override
  State<TopNewsScreen> createState() => _TopNewsScreenState();
}

class _TopNewsScreenState extends State<TopNewsScreen> {
  List<Category> _categories = [];
  bool _isLoadingCategories = false;
  
  @override
  void initState() {
    super.initState();
    _loadCategories();
    Future.microtask(() {
      context.read<TopNewsProvider>().loadTopNews();
    });
  }
  
  Future<void> _loadCategories() async {
    setState(() => _isLoadingCategories = true);
    try {
      final categories = await context.read<UserRepository>().getCategories();
      setState(() => _categories = categories);
    } catch (e) {
      // Ignore error, categories are optional
    } finally {
      setState(() => _isLoadingCategories = false);
    }
  }
  
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Top News'),
      ),
      body: Column(
        children: [
          // Filter Bar
          _buildFilterBar(),
          const Divider(height: 1),
          
          // News List
          Expanded(
            child: Consumer<TopNewsProvider>(
              builder: (context, topNews, _) {
                if (topNews.isLoading) {
                  return const LoadingIndicator(message: 'Loading top news...');
                }
                
                if (topNews.error != null) {
                  return ErrorDisplay(
                    message: topNews.error!,
                    onRetry: () => topNews.loadTopNews(),
                  );
                }
                
                if (topNews.articles.isEmpty) {
                  return const EmptyState(
                    message: 'No top news available for this filter',
                    icon: Icons.trending_up,
                  );
                }
                
                return RefreshIndicator(
                  onRefresh: () async => topNews.loadTopNews(),
                  child: ListView.builder(
                    itemCount: topNews.articles.length,
                    itemBuilder: (context, index) {
                      return NewsCard(article: topNews.articles[index]);
                    },
                  ),
                );
              },
            ),
          ),
        ],
      ),
      bottomNavigationBar: const BottomNavBar(currentIndex: 1),
    );
  }
  
  Widget _buildFilterBar() {
    return Consumer<TopNewsProvider>(
      builder: (context, topNews, _) {
        return Container(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Time Filter
              Row(
                children: [
                  const Icon(Icons.access_time, size: 20),
                  const SizedBox(width: 8),
                  Expanded(
                    child: SingleChildScrollView(
                      scrollDirection: Axis.horizontal,
                      child: Row(
                        children: [
                          _buildTimeChip('Today', 'today', topNews),
                          const SizedBox(width: 8),
                          _buildTimeChip('This Week', 'week', topNews),
                          const SizedBox(width: 8),
                          _buildTimeChip('This Month', 'month', topNews),
                        ],
                      ),
                    ),
                  ),
                ],
              ),
              
              // Category Filter
              if (_categories.isNotEmpty) ...[
                const SizedBox(height: 12),
                Row(
                  children: [
                    const Icon(Icons.category, size: 20),
                    const SizedBox(width: 8),
                    Expanded(
                      child: SingleChildScrollView(
                        scrollDirection: Axis.horizontal,
                        child: Row(
                          children: [
                            FilterChip(
                              label: const Text('All'),
                              selected: topNews.selectedCategory == null,
                              onSelected: (_) => topNews.clearCategoryFilter(),
                            ),
                            const SizedBox(width: 8),
                            ..._categories.map((category) {
                              return Padding(
                                padding: const EdgeInsets.only(right: 8),
                                child: CategoryChip(
                                  category: category,
                                  isSelected: topNews.selectedCategory == category.id,
                                  onTap: () {
                                    topNews.changeFilter(categoryId: category.id);
                                  },
                                ),
                              );
                            }),
                          ],
                        ),
                      ),
                    ),
                  ],
                ),
              ],
            ],
          ),
        );
      },
    );
  }
  
  Widget _buildTimeChip(String label, String value, TopNewsProvider topNews) {
    final isSelected = topNews.currentTimeFilter == value;
    
    return FilterChip(
      label: Text(label),
      selected: isSelected,
      onSelected: (_) {
        topNews.changeFilter(timeFilter: value);
      },
    );
  }
}
