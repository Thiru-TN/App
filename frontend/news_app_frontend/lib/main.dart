import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'core/routes/app_routes.dart';
import 'core/routes/route_generator.dart';
import 'core/theme/app_theme.dart';
import 'core/theme/theme_provider.dart';
import 'core/utils/storage.dart';
import 'services/api_client.dart';
import 'data/repositories/auth_repository.dart';
import 'data/repositories/news_repository.dart';
import 'data/repositories/interaction_repository.dart';
import 'data/repositories/user_repository.dart';
import 'data/providers/auth_provider.dart';
import 'data/providers/feed_provider.dart';
import 'data/providers/top_news_provider.dart';
import 'data/providers/saved_provider.dart';
import 'data/providers/profile_provider.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  
  // Initialize services
  final storage = StorageService();
  await storage.init();
  
  final apiClient = ApiClient();
  apiClient.init();
  
  // Initialize repositories
  final authRepository = AuthRepository(apiClient);
  final newsRepository = NewsRepository(apiClient);
  final interactionRepository = InteractionRepository(apiClient);
  final userRepository = UserRepository(apiClient);
  
  runApp(
    MultiProvider(
      providers: [
        // Services
        Provider<StorageService>.value(value: storage),
        Provider<ApiClient>.value(value: apiClient),
        
        // Repositories
        Provider<AuthRepository>.value(value: authRepository),
        Provider<NewsRepository>.value(value: newsRepository),
        Provider<InteractionRepository>.value(value: interactionRepository),
        Provider<UserRepository>.value(value: userRepository),
        
        // Theme Provider
        ChangeNotifierProvider(create: (_) => ThemeProvider()),
        
        // Providers
        ChangeNotifierProvider(
          create: (_) => AuthProvider(
            authRepository,
            userRepository,
            storage,
            apiClient,
          )..autoLogin(),
        ),
        ChangeNotifierProxyProvider<AuthProvider, FeedProvider>(
          create: (context) => FeedProvider(newsRepository),
          update: (context, auth, previous) {
            if (auth.isAuthenticated && previous != null) {
              previous.loadFeed(refresh: true);
            }
            return previous ?? FeedProvider(newsRepository);
          },
        ),
        ChangeNotifierProvider(
          create: (_) => TopNewsProvider(newsRepository),
        ),
        ChangeNotifierProvider(
          create: (_) => SavedProvider(newsRepository),
        ),
        ChangeNotifierProvider(
          create: (_) => ProfileProvider(userRepository),
        ),
      ],
      child: const MyApp(),
    ),
  );
}

class MyApp extends StatelessWidget {
  const MyApp({Key? key}) : super(key: key);
  
  @override
  Widget build(BuildContext context) {
    return Consumer2<AuthProvider, ThemeProvider>(
      builder: (context, authProvider, themeProvider, _) {
        return MaterialApp(
          title: 'News App',
          theme: AppTheme.lightTheme(themeProvider.accentColor),
          darkTheme: AppTheme.darkTheme(themeProvider.accentColor),
          themeMode: themeProvider.themeMode,
          initialRoute: RouteGenerator.getInitialRoute(authProvider.isAuthenticated),
          onGenerateRoute: RouteGenerator.generateRoute,
          debugShowCheckedModeBanner: false,
        );
      },
    );
  }
}
