import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import joblib
import os


# ==========================================
# 1. Load Training Dataset
# ==========================================

data = pd.read_csv("dataset/Training.csv")

print("Training dataset loaded successfully!")

print("Rows:", len(data))
print("Columns:", len(data.columns))


# ==========================================
# 2. Separate Features and Target
# ==========================================

target_column = "prognosis"

X = data.drop(target_column, axis=1)

y = data[target_column]


# ==========================================
# 3. Encode Disease Names
# ==========================================

encoder = LabelEncoder()

y_encoded = encoder.fit_transform(y)


# ==========================================
# 4. Create Random Forest Model
# ==========================================

model = RandomForestClassifier(
    n_estimators=200,
    random_state=42,
    n_jobs=-1
)


# ==========================================
# 5. Train Model
# ==========================================

print("\nTraining model...")

model.fit(X, y_encoded)

print("Model training completed!")


# ==========================================
# 6. Create Model Folder
# ==========================================

os.makedirs("model", exist_ok=True)


# ==========================================
# 7. Save Model
# ==========================================

joblib.dump(
    model,
    "model/disease_model.pkl"
)

joblib.dump(
    encoder,
    "model/encoder.pkl"
)

# Save feature names
joblib.dump(
    list(X.columns),
    "model/features.pkl"
)


# ==========================================
# 8. Success Message
# ==========================================

print("\n===================================")
print("MODEL TRAINING SUCCESSFUL")
print("===================================")

print("Diseases:", len(encoder.classes_))
print("Symptoms:", len(X.columns))

print("\nCreated files:")
print("model/disease_model.pkl")
print("model/encoder.pkl")
print("model/features.pkl")