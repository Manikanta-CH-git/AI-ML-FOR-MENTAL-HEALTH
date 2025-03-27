// main.dart
import 'package:flutter/material.dart';
import 'screens/splash_screen.dart';
import 'screens/registration_screen.dart';
import 'screens/questionnaire_screen.dart';

void main() {
  runApp(MentalHealthApp());
}

class MentalHealthApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Mental Health AI',
      theme: ThemeData(
        primarySwatch: Colors.blue,
        visualDensity: VisualDensity.adaptivePlatformDensity,
      ),
      initialRoute: '/splash',
      routes: {
        '/splash': (context) => SplashScreen(),
        '/register': (context) => RegistrationScreen(),
        '/questionnaire': (context) => QuestionnaireScreen(),
      },
    );
  }
}
