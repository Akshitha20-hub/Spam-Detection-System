# IPL Winning Team Prediction

import pandas as pd
import os
import pickle
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

# Check if dataset exists
if not os.path.exists("mat.csv"):
    print("ERROR: mat.csv file not found!")
    print("Place mat.csv in the same folder as ipl_model.py")
    exit()

try:
    # Load dataset
    data = pd.read_csv("mat.csv")

    # Required columns
    required_columns = [
        'team1',
        'team2',
        'toss_winner',
        'toss_decision',
        'venue',
        'winner'
    ]

    # Check columns
    missing_columns = [col for col in required_columns if col not in data.columns]

    if missing_columns:
        print("ERROR: Missing columns in dataset:")
        print(missing_columns)
        print("\nAvailable columns:")
        print(list(data.columns))
        exit()

    # Select columns
    data = data[required_columns]

    # Remove missing values
    data = data.dropna()

    # Encode categorical data
    encoders = {}

    for col in data.columns:
        le = LabelEncoder()
        data[col] = le.fit_transform(data[col].astype(str))
        encoders[col] = le

    # Save encoders
    with open("encoders.pkl", "wb") as f:
        pickle.dump(encoders, f)

    # Features and target
    X = data.drop("winner", axis=1)
    y = data["winner"]

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42
    )

    # Train model
    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=10,
        random_state=42
    )

    model.fit(X_train, y_train)

    # Predict
    y_pred = model.predict(X_test)

    # Accuracy
    accuracy = accuracy_score(y_test, y_pred)

    print(f"Model Accuracy: {accuracy:.2%}")

    # Save model
    with open("model.pkl", "wb") as f:
        pickle.dump(model, f)

    print("Model trained successfully!")
    print("model.pkl saved")
    print("encoders.pkl saved")

except Exception as e:
    print("ERROR:", e)