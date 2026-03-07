import 'package:flutter/material.dart';

enum InteractionType {
  click,
  like,
  save,
  notInterested,
}

extension InteractionTypeExtension on InteractionType {
  String get value {
    switch (this) {
      case InteractionType.click:
        return 'click';
      case InteractionType.like:
        return 'like';
      case InteractionType.save:
        return 'save';
      case InteractionType.notInterested:
        return 'not_interested';
    }
  }
  
  String get displayName {
    switch (this) {
      case InteractionType.click:
        return 'Read';
      case InteractionType.like:
        return 'Like';
      case InteractionType.save:
        return 'Save';
      case InteractionType.notInterested:
        return 'Not Interested';
    }
  }
  
  IconData get icon {
    switch (this) {
      case InteractionType.click:
        return Icons.visibility;
      case InteractionType.like:
        return Icons.favorite;
      case InteractionType.save:
        return Icons.bookmark;
      case InteractionType.notInterested:
        return Icons.block;
    }
  }
  
  IconData get iconOutlined {
    switch (this) {
      case InteractionType.click:
        return Icons.visibility_outlined;
      case InteractionType.like:
        return Icons.favorite_border;
      case InteractionType.save:
        return Icons.bookmark_border;
      case InteractionType.notInterested:
        return Icons.block_outlined;
    }
  }
  
  static InteractionType fromString(String value) {
    switch (value) {
      case 'click':
        return InteractionType.click;
      case 'like':
        return InteractionType.like;
      case 'save':
        return InteractionType.save;
      case 'not_interested':
        return InteractionType.notInterested;
      default:
        throw ArgumentError('Invalid interaction type: $value');
    }
  }
}
