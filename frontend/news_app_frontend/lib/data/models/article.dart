import 'package:flutter/material.dart';

class Article {
  final String id;
  final String title;
  final String? summary;
  final String url;
  final String? sourceName;
  final String? category;
  final String? categoryIcon;
  final DateTime publishedAt;
  
  Article({
    required this.id,
    required this.title,
    this.summary,
    required this.url,
    this.sourceName,
    this.category,
    this.categoryIcon,
    required this.publishedAt,
  });
  
  factory Article.fromJson(Map<String, dynamic> json) {
    return Article(
      id: json['id'],
      title: json['title'],
      summary: json['summary'],
      url: json['url'],
      sourceName: json['source_name'],
      category: json['category'],
      categoryIcon: json['category_icon'],
      publishedAt: DateTime.parse(json['published_at']),
    );
  }
  
  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'title': title,
      'summary': summary,
      'url': url,
      'source_name': sourceName,
      'category': category,
      'category_icon': categoryIcon,
      'published_at': publishedAt.toIso8601String(),
    };
  }
  
  // Helper method to get time ago string
  String get timeAgo {
    final now = DateTime.now();
    final difference = now.difference(publishedAt);
    
    if (difference.inDays > 365) {
      final years = (difference.inDays / 365).floor();
      return '$years ${years == 1 ? 'year' : 'years'} ago';
    } else if (difference.inDays > 30) {
      final months = (difference.inDays / 30).floor();
      return '$months ${months == 1 ? 'month' : 'months'} ago';
    } else if (difference.inDays > 0) {
      return '${difference.inDays} ${difference.inDays == 1 ? 'day' : 'days'} ago';
    } else if (difference.inHours > 0) {
      return '${difference.inHours} ${difference.inHours == 1 ? 'hour' : 'hours'} ago';
    } else if (difference.inMinutes > 0) {
      return '${difference.inMinutes} ${difference.inMinutes == 1 ? 'minute' : 'minutes'} ago';
    } else {
      return 'Just now';
    }
  }
  
  // Helper method to get category icon
  IconData getCategoryIcon() {
    switch (categoryIcon?.toLowerCase()) {
      case 'world':
        return Icons.public;
      case 'business':
        return Icons.business;
      case 'technology':
        return Icons.computer;
      case 'sports':
        return Icons.sports_soccer;
      case 'health':
        return Icons.health_and_safety;
      case 'science':
        return Icons.science;
      case 'entertainment':
        return Icons.movie;
      default:
        return Icons.article;
    }
  }
}
