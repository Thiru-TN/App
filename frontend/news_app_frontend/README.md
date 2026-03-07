# News App Frontend

Flutter application for news aggregation with personalized recommendations.

## Getting Started

### Prerequisites
- Flutter SDK (>=3.0.0)
- Dart SDK
- Android Studio / Xcode (for mobile development)
- Chrome (for web development)

### Installation

1. Install dependencies:
```bash
flutter pub get
```

2. Run the app:
```bash
# For web
flutter run -d chrome

# For Android
flutter run -d android

# For iOS
flutter run -d ios
```

### Project Structure

```
lib/
├── main.dart          # App entry point
├── core/              # Core utilities and configuration
│   ├── constants/     # App constants
│   ├── theme/         # Theme configuration
│   ├── routes/        # Navigation routes
│   └── utils/         # Utility functions
├── data/              # Data layer
│   ├── models/        # Data models
│   ├── repositories/  # Data repositories
│   └── providers/     # State providers
├── services/          # API and external services
├── widgets/           # Reusable widgets
└── screens/           # App screens
```

## Features

- User authentication
- Personalized news feed
- Content recommendations
- Search functionality
- Theme customization
- Cross-platform support (Android, iOS, Web)
