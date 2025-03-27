import numpy as np
import joblib

def predict_disorder():
    """
    Load the trained model and make predictions based on user input.
    """
    try:
        # Load saved artifacts
        model = joblib.load('best_mental_health_model.pkl')
        scaler = joblib.load('model_scaler.pkl')
        label_mappings = joblib.load('label_encoder_mappings.pkl')

        # Reverse the label encoder mappings
        reverse_label_mappings = {v: k for k, v in label_mappings.items()}

        # List of features used in the training data
        features = [
            "ag+1:629e", "feeling.nervous", "panic", "breathing.rapidly", "sweating",
            "trouble.in.concentration", "having.trouble.in.sleeping",
            "having.trouble.with.work", "hopelessness", "anger", "over.react",
            "change.in.eating", "suicidal.thought", "feeling.tired", "close.friend",
            "social.media.addiction", "weight.gain", "introvert",
            "popping.up.stressful.memory", "having.nightmares",
            "avoids.people.or.activities", "feeling.negative", "trouble.concentrating",
            "blamming.yourself", "hallucinations", "repetitive.behaviour",
            "seasonally", "increased.energy"
        ]

        # Collect user input for each feature
        print("Please answer the following questions about your mental health. Enter 0 for No and 1 for Yes where applicable.")
        user_input = []
        for feature in features:
            while True:
                try:
                    value = int(input(f"{feature.replace('.', ' ').capitalize()} (0 or 1): "))
                    if value in [0, 1]:
                        user_input.append(value)
                        break
                    else:
                        print("Please enter 0 or 1.")
                except ValueError:
                    print("Invalid input. Please enter 0 or 1.")

        # Convert user input to a NumPy array and preprocess it
        user_input = np.array(user_input).reshape(1, -1)
        user_input_scaled = scaler.transform(user_input)

        # Make prediction
        prediction = model.predict(user_input_scaled)
        disorder = reverse_label_mappings[prediction[0]]

        print(f"\nBased on your inputs, the predicted mental health disorder is: {disorder}")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    predict_disorder()
