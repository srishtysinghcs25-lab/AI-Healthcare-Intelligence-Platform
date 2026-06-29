import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
import joblib

df = pd.read_csv("dataset/smart_healthcare_dataset.csv")

le = LabelEncoder()
df["gender"] = le.fit_transform(df["gender"])

X = df[
[
    "age",
    "gender",
    "bmi",
    "exercise_level",
    "smoking",
    "alcohol",
    "blood_pressure",
    "cholesterol",
    "glucose",
    "fatigue",
    "chest_pain",
    "dizziness"
]]

y = df["heart_disease"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

model = RandomForestClassifier(
    n_estimators=200,
    random_state=42
)

model.fit(X_train, y_train)

accuracy = model.score(X_test, y_test)

print("Accuracy:", accuracy)

joblib.dump(model, "model/model.pkl")
joblib.dump(le, "model/encoder.pkl")

print("Model Saved Successfully")