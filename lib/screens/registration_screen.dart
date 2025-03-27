import 'package:flutter/material.dart';
import '../services/api_service.dart';

class RegistrationScreen extends StatefulWidget {
  @override
  _RegistrationScreenState createState() => _RegistrationScreenState();
}

class _RegistrationScreenState extends State<RegistrationScreen> {
  final _formKey = GlobalKey<FormState>();
  final _apiService = ApiService();

  String? name, email, bloodGroup, gender, phoneNumber;
  int? age;

  List<String> bloodGroups = ['A+', 'A-', 'B+', 'B-', 'O+', 'O-', 'AB+', 'AB-'];
  List<String> genders = ['Male', 'Female', 'Other'];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('User Registration')),
      body: Form(
        key: _formKey,
        child: ListView(
          padding: EdgeInsets.all(16),
          children: [
            TextFormField(
              decoration: InputDecoration(labelText: 'Name'),
              validator: (value) => value == null || value.isEmpty ? 'Please enter name' : null,
              onSaved: (value) => name = value,
            ),
            TextFormField(
              decoration: InputDecoration(labelText: 'Phone Number'),
              keyboardType: TextInputType.phone,
              validator: (value) {
                if (value == null || value.isEmpty) {
                  return 'Please enter phone number';
                }
                if (!RegExp(r'^\d{10}$').hasMatch(value)) {
                  return 'Phone number must be exactly 10 digits';
                }
                return null;
              },
              onSaved: (value) => phoneNumber = value,
            ),
            TextFormField(
              decoration: InputDecoration(labelText: 'Age'),
              keyboardType: TextInputType.number,
              validator: (value) => value == null || value.isEmpty ? 'Please enter age' : null,
              onSaved: (value) => age = int.parse(value!),
            ),
            DropdownButtonFormField<String>(
              decoration: InputDecoration(labelText: 'Blood Group'),
              items: bloodGroups
                  .map((group) => DropdownMenuItem(value: group, child: Text(group)))
                  .toList(),
              onChanged: (value) => bloodGroup = value,
              validator: (value) => value == null ? 'Please select blood group' : null,
            ),
            TextFormField(
              decoration: InputDecoration(labelText: 'Email'),
              keyboardType: TextInputType.emailAddress,
              validator: (value) =>
              value == null || !value.contains('@') ? 'Invalid email' : null,
              onSaved: (value) => email = value,
            ),
            DropdownButtonFormField<String>(
              decoration: InputDecoration(labelText: 'Gender'),
              items: genders
                  .map((gender) => DropdownMenuItem(value: gender, child: Text(gender)))
                  .toList(),
              onChanged: (value) => gender = value,
              validator: (value) => value == null ? 'Please select gender' : null,
            ),
            ElevatedButton(
              child: Text('Next'),
              onPressed: _submitForm,
            )
          ],
        ),
      ),
    );
  }

  void _submitForm() {
    if (_formKey.currentState!.validate()) {
      _formKey.currentState!.save();

      // Send registration data to API
      _apiService
          .registerUser({
        'name': name,
        'phone': phoneNumber, // Ensure phoneNumber is sent as a string
        'age': age,
        'blood_group': bloodGroup,
        'email': email,
        'gender': gender
      })
          .then((_) {
        Navigator.pushNamed(context, '/questionnaire');
      }).catchError((error) {
        ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(content: Text('Registration failed: $error')));
      });
    }
  }
}
