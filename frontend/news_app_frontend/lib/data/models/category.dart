import 'package:flutter/material.dart';

class Category {
  final int id;
  final String name;
  final String iconName;
  
  Category({
    required this.id,
    required this.name,
    required this.iconName,
  });
  
  factory Category.fromJson(Map<String, dynamic> json) {
    return Category(
      id: json['id'],
      name: json['name'],
      iconName: json['icon_name'],
    );
  }
  
  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'name': name,
      'icon_name': iconName,
    };
  }
  
  // Get icon from icon name
  IconData get icon {
    switch (iconName.toLowerCase()) {
      case 'world':
      case 'public':
        return Icons.public;
      case 'business':
        return Icons.business;
      case 'technology':
      case 'tech':
        return Icons.computer;
      case 'sports':
        return Icons.sports_soccer;
      case 'health':
        return Icons.health_and_safety;
      case 'science':
        return Icons.science;
      case 'entertainment':
        return Icons.movie;
      case 'politics':
        return Icons.account_balance;
      default:
        return Icons.article;
    }
  }
}
