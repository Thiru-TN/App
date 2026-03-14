import 'package:flutter/material.dart';
import '../data/models/category.dart';

class CategoryChip extends StatelessWidget {
  final Category category;
  final bool isSelected;
  final VoidCallback onTap;
  
  const CategoryChip({
    Key? key,
    required this.category,
    required this.isSelected,
    required this.onTap,
  }) : super(key: key);
  
  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    
    return Padding(
      padding: const EdgeInsets.only(right: 8),
      child: FilterChip(
        label: Text(category.name),
        selected: isSelected,
        onSelected: (_) => onTap(),
        backgroundColor: theme.colorScheme.surface,
        selectedColor: theme.colorScheme.primaryContainer,
        checkmarkColor: theme.colorScheme.onPrimaryContainer,
      ),
    );
  }
}

class CategoryIcon extends StatelessWidget {
  final String categoryName;
  final double size;
  final Color? color;
  
  const CategoryIcon({
    Key? key,
    required this.categoryName,
    this.size = 24,
    this.color,
  }) : super(key: key);
  
  @override
  Widget build(BuildContext context) {
    return Icon(
      _getIcon(),
      size: size,
      color: color ?? Theme.of(context).colorScheme.primary,
    );
  }
  
  IconData _getIcon() {
    switch (categoryName.toLowerCase()) {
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
      case 'ai':
        return Icons.psychology;
      case 'india news':
        return Icons.flag;
      default:
        return Icons.article;
    }
  }
}
