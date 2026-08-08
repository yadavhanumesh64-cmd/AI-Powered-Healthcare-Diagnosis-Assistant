import joblib
import pandas as pd


# ==========================================
# Load Trained Model
# ==========================================

model = joblib.load("model/disease_model.pkl")

encoder = joblib.load("model/encoder.pkl")

features = joblib.load("model/features.pkl")


# ==========================================
# Create Feature Vector
# ==========================================

def create_feature_vector(selected_symptoms):

    # Create all symptoms with value 0
    symptom_data = {
        feature: 0
        for feature in features
    }

    # Set selected symptoms to 1
    for symptom in selected_symptoms:

        if symptom in symptom_data:
            symptom_data[symptom] = 1

    # Convert to DataFrame
    input_data = pd.DataFrame(
        [symptom_data],
        columns=features
    )

    return input_data


# ==========================================
# Disease Prediction
# ==========================================

def predict_with_confidence(selected_symptoms):

    input_data = create_feature_vector(
        selected_symptoms
    )

    prediction = model.predict(input_data)

    probabilities = model.predict_proba(
        input_data
    )

    disease = encoder.inverse_transform(
        prediction
    )[0]

    confidence = max(
        probabilities[0]
    ) * 100

    return disease, confidence