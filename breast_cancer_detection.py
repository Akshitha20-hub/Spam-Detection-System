import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# ==========================================
# LOAD DATASET
# ==========================================
print("Loading Dataset...")

df = pd.read_csv("data.csv")

# Remove unnecessary columns
if "id" in df.columns:
    df.drop("id", axis=1, inplace=True)

if "Unnamed: 32" in df.columns:
    df.drop("Unnamed: 32", axis=1, inplace=True)

# Convert Diagnosis Column
# M = Malignant = 1
# B = Benign = 0
df["diagnosis"] = df["diagnosis"].map({
    "M": 1,
    "B": 0
})

# ==========================================
# FEATURES AND TARGET
# ==========================================
X = df.drop("diagnosis", axis=1)
y = df["diagnosis"]

# ==========================================
# SPLIT DATA
# Different accuracy every run
# ==========================================
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    stratify=y
)

# ==========================================
# RANDOM FOREST MODEL
# ==========================================
model = RandomForestClassifier(
    n_estimators=300
)

model.fit(X_train, y_train)

# ==========================================
# PREDICTIONS
# ==========================================
y_pred = model.predict(X_test)

# ==========================================
# ACCURACY
# ==========================================
accuracy = accuracy_score(y_test, y_pred)

print("\n" + "="*60)
print("      BREAST CANCER DETECTION SYSTEM")
print("="*60)

print(f"\nModel Accuracy : {accuracy*100:.2f}%")

# ==========================================
# CLASSIFICATION REPORT
# ==========================================
print("\nClassification Report:\n")
print(classification_report(y_test, y_pred))

# ==========================================
# CONFUSION MATRIX
# ==========================================
print("Confusion Matrix:\n")
print(confusion_matrix(y_test, y_pred))

# ==========================================
# SAMPLE PREDICTIONS
# ==========================================
print("\n" + "="*60)
print("SAMPLE PREDICTIONS")
print("="*60)

for i in range(5):

    sample = X_test.iloc[[i]]

    prediction = model.predict(sample)[0]

    actual = y_test.iloc[i]

    print(f"\nPatient {i+1}")

    print(
        "Predicted :",
        "Malignant" if prediction == 1 else "Benign"
    )

    print(
        "Actual    :",
        "Malignant" if actual == 1 else "Benign"
    )

    print("-"*30)

# ==========================================
# FEATURE IMPORTANCE
# ==========================================
importance = pd.DataFrame({
    "Feature": X.columns,
    "Importance": model.feature_importances_
})

importance = importance.sort_values(
    by="Importance",
    ascending=False
)

print("\nTop 10 Important Features:\n")
print(importance.head(10))

# ==========================================
# SUMMARY
# ==========================================
print("\n" + "="*60)
print("PROJECT SUMMARY")
print("="*60)

print(f"Total Records       : {len(df)}")
print(f"Training Records    : {len(X_train)}")
print(f"Testing Records     : {len(X_test)}")
print(f"Final Accuracy      : {accuracy*100:.2f}%")

print("\nModel Training Completed Successfully!")