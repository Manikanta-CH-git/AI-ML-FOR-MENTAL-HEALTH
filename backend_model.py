from http.client import HTTPException

import numpy as np
import joblib
import json

from backend import QuestionnaireResponse, app

# Feature list from the prediction script
FEATURES = [
    "ag+1:629e", "feeling.nervous", "panic", "breathing.rapidly", "sweating",
    "trouble.in.concentration", "having.trouble.in.sleeping", "having.trouble.with.work",
    "hopelessness", "anger", "over.react", "change.in.eating", "suicidal.thought",
    "feeling.tired", "close.friend", "social.media.addiction", "weight.gain",
    "introvert", "popping.up.stressful.memory", "having.nightmares",
    "avoids.people.or.activities", "feeling.negative", "trouble.concentrating",
    "blamming.yourself", "hallucinations", "repetitive.behaviour",
    "seasonally", "increased.energy"
]


def predict_disorder(user_input_dict):
    """
    Predict mental health disorder based on user input

    Args:
    user_input_dict (dict): Dictionary of feature responses

    Returns:
    dict: Prediction results
    """
    try:
        # Load saved artifacts
        model = joblib.load('best_mental_health_model.pkl')
        scaler = joblib.load('model_scaler.pkl')
        label_mappings = joblib.load('label_encoder_mappings.pkl')

        # Reverse the label encoder mappings
        reverse_label_mappings = {v: k for k, v in label_mappings.items()}

        # Ensure input matches feature order
        user_input = [user_input_dict.get(feature, 0) for feature in FEATURES]

        # Convert to numpy array and reshape
        user_input_array = np.array(user_input).reshape(1, -1)

        # Scale the input
        user_input_scaled = scaler.transform(user_input_array)

        # Make prediction
        prediction = model.predict(user_input_scaled)
        prediction_proba = model.predict_proba(user_input_scaled)

        # Get disorder name and probability
        disorder = reverse_label_mappings[prediction[0]]
        max_probability = np.max(prediction_proba)

        return {
            "disorder": disorder,
            "probability": float(max_probability),
            "features_used": FEATURES
        }

    except Exception as e:
        raise ValueError(f"Prediction error: {str(e)}")


# Example usage in FastAPI endpoint (to be integrated with previous backend)
@app.post("/predict")
def predict_mental_health(questionnaire: QuestionnaireResponse):
    try:
        # Convert responses to dictionary
        responses = {
            feature: questionnaire.responses.get(feature, 0)
            for feature in FEATURES
        }

        # Make prediction
        result = predict_disorder(responses)

        return {
            "prediction": result['disorder'],
            "probability": result['probability']
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))