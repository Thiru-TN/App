import 'package:flutter/material.dart';
import 'package:flutter/foundation.dart' show kIsWeb;
import 'app_routes.dart';
import '../../screens/landing/landing_screen.dart';
import '../../screens/auth/login_screen.dart';
import '../../screens/auth/register_screen.dart';
import '../../screens/home/home_screen.dart';
import '../../screens/top_news/top_news_screen.dart';
import '../../screens/saved/saved_screen.dart';
import '../../screens/profile/profile_screen.dart';
import '../../screens/profile/preferences_screen.dart';
import '../../screens/profile/appearance_screen.dart';
import '../../screens/profile/hidden_articles_screen.dart';
import '../../screens/profile/interest_dashboard_screen.dart';
import '../../screens/search/search_screen.dart';

class RouteGenerator {
  static Route<dynamic> generateRoute(RouteSettings settings) {
    switch (settings.name) {
      case AppRoutes.landing:
        return _buildRoute(const LandingScreen());
      
      case AppRoutes.login:
        return _buildRoute(const LoginScreen());
      
      case AppRoutes.register:
        return _buildRoute(const RegisterScreen());
      
      case AppRoutes.home:
        return _buildRoute(const HomeScreen());
      
      case AppRoutes.topNews:
        return _buildRoute(const TopNewsScreen());
      
      case AppRoutes.saved:
        return _buildRoute(const SavedScreen());
      
      case AppRoutes.profile:
        return _buildRoute(const ProfileScreen());
      
      case AppRoutes.search:
        return _buildRoute(const SearchScreen());
      
      case AppRoutes.preferences:
        return _buildRoute(const PreferencesScreen());
      
      case AppRoutes.appearance:
        return _buildRoute(const AppearanceScreen());
      
      case AppRoutes.hiddenArticles:
        return _buildRoute(const HiddenArticlesScreen());
      
      case AppRoutes.interestDashboard:
        return _buildRoute(const InterestDashboardScreen());
      
      default:
        return _buildRoute(
          Scaffold(
            body: Center(
              child: Text('No route defined for ${settings.name}'),
            ),
          ),
        );
    }
  }
  
  static PageRoute _buildRoute(Widget page) {
    return MaterialPageRoute(builder: (_) => page);
  }
  
  static String getInitialRoute(bool isAuthenticated) {
    // On web, always show landing page
    // On mobile, go directly to auth or home
    if (kIsWeb) {
      return AppRoutes.landing;
    }
    return isAuthenticated ? AppRoutes.home : AppRoutes.login;
  }
}
