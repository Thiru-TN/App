import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../data/repositories/news_repository.dart';
import '../../data/repositories/user_repository.dart';
import '../../data/models/article.dart';
import '../../data/models/category.dart';
import '../../widgets/news_card.dart';
import '../../widgets/loading_indicator.dart';
import '../../widgets/bottom_nav_bar.dart';

class SearchScreen extends StatefulWidget {
  const SearchScreen({Key? key}) : super(key: key);
  
  @override
  State<SearchScreen> createState() => _SearchScreenState();
}

class _SearchScreenState extends State<SearchScreen> {
  final TextEditingController _searchController = TextEditingController();
  final ScrollController _scrollController = ScrollController();
  
  List<Article> _articles = [];
  List<Category> _categories = [];
  int? _selectedCategoryId;
  bool _isLoading = false;
  bool _isLoadingMore = false;
  bool _hasSearched = false;
  int _currentPage = 1;
  String? _error;
  
  @override
  void initState() {
    super.initState();
    _loadCategories();
    _scrollController.addListener(_onScroll);
  }
  
  @override
  void dispose() {
    _searchController.dispose();
    _scrollController.dispose();
    super.dispose();
  }
  
  void _onScroll() {
    if (_scrollController.position.pixels >=
        _scrollController.position.maxScrollExtent * 0.9) {
      _loadMore();
    }
  }
  
  Future<void> _loadCategories() async {
    try {
      final userRepo = context.read<UserRepository>();
      final categories = await userRepo.getCategories();
      setState(() => _categories = categories);
    } catch (e) {
      // Ignore category loading errors
    }
  }
  
  Future<void> _search() async {
    final query = _searchController.text.trim();
    if (query.isEmpty) return;
    
    setState(() {
      _isLoading = true;
      _error = null;
      _currentPage = 1;
      _hasSearched = true;
    });
    
    try {
      final newsRepo = context.read<NewsRepository>();
      final articles = await newsRepo.searchArticles(
        query: query,
        categoryId: _selectedCategoryId,
        page: _currentPage,
      );
      
      setState(() {
        _articles = articles;
        _isLoading = false;
      });
    } catch (e) {
      setState(() {
        _error = e.toString();
        _isLoading = false;
      });
    }
  }
  
  Future<void> _loadMore() async {
    if (_isLoadingMore || !_hasSearched) return;
    
    setState(() => _isLoadingMore = true);
    
    try {
      final newsRepo = context.read<NewsRepository>();
      final articles = await newsRepo.searchArticles(
        query: _searchController.text.trim(),
        categoryId: _selectedCategoryId,
        page: _currentPage + 1,
      );
      
      if (articles.isNotEmpty) {
        setState(() {
          _articles.addAll(articles);
          _currentPage++;
        });
      }
    } catch (e) {
      // Ignore pagination errors
    } finally {
      setState(() => _isLoadingMore = false);
    }
  }
  
  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    
    return Scaffold(
      appBar: AppBar(
        title: TextField(
          controller: _searchController,
          decoration: InputDecoration(
            hintText: 'Search news...',
            border: InputBorder.none,
            suffixIcon: _searchController.text.isNotEmpty
                ? IconButton(
                    icon: const Icon(Icons.clear),
                    onPressed: () {
                      _searchController.clear();
                      setState(() {
                        _articles = [];
                        _hasSearched = false;
                      });
                    },
                  )
                : null,
          ),
          textInputAction: TextInputAction.search,
          onSubmitted: (_) => _search(),
          onChanged: (_) => setState(() {}),
        ),
        actions: [
          IconButton(
            icon: const Icon(Icons.search),
            onPressed: _search,
          ),
        ],
      ),
      body: Column(
        children: [
          // Category Filter
          if (_categories.isNotEmpty)
            SizedBox(
              height: 50,
              child: ListView(
                scrollDirection: Axis.horizontal,
                padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                children: [
                  _buildCategoryChip(
                    label: 'All',
                    isSelected: _selectedCategoryId == null,
                    onTap: () {
                      setState(() => _selectedCategoryId = null);
                      if (_hasSearched) _search();
                    },
                  ),
                  const SizedBox(width: 8),
                  ..._categories.map((category) => Padding(
                        padding: const EdgeInsets.only(right: 8),
                        child: _buildCategoryChip(
                          label: category.name,
                          isSelected: _selectedCategoryId == category.id,
                          onTap: () {
                            setState(() => _selectedCategoryId = category.id);
                            if (_hasSearched) _search();
                          },
                        ),
                      )),
                ],
              ),
            ),
          
          const Divider(height: 1),
          
          // Results
          Expanded(
            child: _buildBody(),
          ),
        ],
      ),
    );
  }
  
  Widget _buildCategoryChip({
    required String label,
    required bool isSelected,
    required VoidCallback onTap,
  }) {
    final theme = Theme.of(context);
    
    return FilterChip(
      label: Text(label),
      selected: isSelected,
      onSelected: (_) => onTap(),
      backgroundColor: theme.colorScheme.surface,
      selectedColor: theme.colorScheme.primaryContainer,
      labelStyle: TextStyle(
        color: isSelected
            ? theme.colorScheme.onPrimaryContainer
            : theme.colorScheme.onSurface,
      ),
    );
  }
  
  Widget _buildBody() {
    if (_isLoading) {
      return const LoadingIndicator(message: 'Searching...');
    }
    
    if (_error != null) {
      return Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Icon(Icons.error_outline, size: 64, color: Colors.grey),
            const SizedBox(height: 16),
            Text(_error!, textAlign: TextAlign.center),
            const SizedBox(height: 16),
            ElevatedButton(
              onPressed: _search,
              child: const Text('Retry'),
            ),
          ],
        ),
      );
    }
    
    if (!_hasSearched) {
      return Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(Icons.search, size: 64, color: Colors.grey[400]),
            const SizedBox(height: 16),
            Text(
              'Search for news articles',
              style: Theme.of(context).textTheme.titleMedium?.copyWith(
                    color: Colors.grey,
                  ),
            ),
          ],
        ),
      );
    }
    
    if (_articles.isEmpty) {
      return Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(Icons.search_off, size: 64, color: Colors.grey[400]),
            const SizedBox(height: 16),
            Text(
              'No results found',
              style: Theme.of(context).textTheme.titleMedium?.copyWith(
                    color: Colors.grey,
                  ),
            ),
            const SizedBox(height: 8),
            Text(
              'Try different keywords or filters',
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: Colors.grey,
                  ),
            ),
          ],
        ),
      );
    }
    
    return ListView.builder(
      controller: _scrollController,
      itemCount: _articles.length + (_isLoadingMore ? 1 : 0),
      itemBuilder: (context, index) {
        if (index == _articles.length) {
          return const Padding(
            padding: EdgeInsets.all(16),
            child: Center(child: CircularProgressIndicator()),
          );
        }
        
        return NewsCard(article: _articles[index]);
      },
    );
  }
}
