// screens/questionnaire_screen.dart
import 'package:flutter/material.dart';
import '../services/api_service.dart';

class QuestionnaireScreen extends StatefulWidget {
  @override
  _QuestionnaireScreenState createState() => _QuestionnaireScreenState();
}

class _QuestionnaireScreenState extends State<QuestionnaireScreen> {
  final _apiService = ApiService();

  // List of all questions derived from FEATURES
  final List<String> questions = [
    "Feeling nervous",
    "Experiencing panic",
    "Breathing rapidly",
    "Sweating excessively",
    "Trouble concentrating",
    "Having trouble sleeping",
    "Having trouble with work",
    "Feeling hopeless",
    "Experiencing anger",
    "Overreacting to situations",
    "Changes in eating habits",
    "Suicidal thoughts",
    "Feeling tired",
    "Difficulty maintaining close friendships",
    "Social media addiction",
    "Weight gain",
    "Introvert tendencies",
    "Popping up stressful memories",
    "Having nightmares",
    "Avoiding people or activities",
    "Feeling negative",
    "Trouble concentrating repeatedly",
    "Blaming yourself for everything",
    "Experiencing hallucinations",
    "Repetitive behaviors",
    "Mood or symptoms fluctuating seasonally",
    "Experiencing increased energy levels",
  ];

  // Map to hold responses for all questions
  Map<String, int> responses = {};

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('Mental Health Questionnaire')),
      body: ListView.builder(
        itemCount: questions.length,
        itemBuilder: (context, index) {
          return QuestionWidget(
            question: questions[index],
            onResponse: (response) {
              responses[questions[index]] = response ? 1 : 0;
            },
          );
        },
      ),
      bottomNavigationBar: Padding(
        padding: const EdgeInsets.all(16.0),
        child: ElevatedButton(
          child: Text('Submit Questionnaire'),
          onPressed: _submitQuestionnaire,
        ),
      ),
    );
  }

  void _submitQuestionnaire() {
    if (responses.length == questions.length) {
      _apiService
          .predictMentalHealth(responses)
          .then((result) {
        // Show prediction result
        showDialog(
          context: context,
          builder: (context) => AlertDialog(
            title: Text('Mental Health Prediction'),
            content: Text(result.toString()),
            actions: [
              TextButton(
                onPressed: () => Navigator.of(context).pop(),
                child: Text('OK'),
              ),
            ],
          ),
        );
      }).catchError((error) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Prediction failed: $error')),
        );
      });
    } else {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Please answer all questions')),
      );
    }
  }
}

class QuestionWidget extends StatefulWidget {
  final String question;
  final Function(bool) onResponse;

  QuestionWidget({required this.question, required this.onResponse});

  @override
  _QuestionWidgetState createState() => _QuestionWidgetState();
}

class _QuestionWidgetState extends State<QuestionWidget> {
  bool? _response;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 8.0, horizontal: 16.0),
      child: Card(
        elevation: 2.0,
        child: ListTile(
          title: Text(widget.question),
          trailing: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              Radio<bool>(
                value: true,
                groupValue: _response,
                onChanged: (value) {
                  setState(() {
                    _response = value;
                    widget.onResponse(value!);
                  });
                },
              ),
              Text('Yes'),
              Radio<bool>(
                value: false,
                groupValue: _response,
                onChanged: (value) {
                  setState(() {
                    _response = value;
                    widget.onResponse(value!);
                  });
                },
              ),
              Text('No'),
            ],
          ),
        ),
      ),
    );
  }
}
