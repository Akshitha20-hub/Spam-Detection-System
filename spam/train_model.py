import pandas as pd
import numpy as np
import urllib.request
import zipfile
import os
import joblib
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, classification_report

def download_dataset():
    url = "https://archive.ics.uci.edu/ml/machine-learning-databases/00228/smsspamcollection.zip"
    zip_path = "smsspamcollection.zip"
    
    if not os.path.exists("SMSSpamCollection"):
        print("Downloading dataset...")
        urllib.request.urlretrieve(url, zip_path)
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(".")
        os.remove(zip_path)
        print("Dataset downloaded and extracted.")
    else:
        print("Dataset already exists.")

def main():
    download_dataset()
    
    print("Loading data...")
    # The dataset is tab-separated, with columns 'label' and 'message'
    df = pd.read_csv("SMSSpamCollection", sep='\t', header=None, names=['label', 'message'])
    
    # Map labels to binary values: ham = 0, spam = 1
    df['label'] = df['label'].map({'ham': 0, 'spam': 1})
    
    # Split the data
    X_train, X_test, y_train, y_test = train_test_split(df['message'], df['label'], test_size=0.2, random_state=42)
    
    # Feature extraction using TF-IDF
    print("Extracting features...")
    vectorizer = TfidfVectorizer(stop_words='english', max_df=0.95)
    X_train_transformed = vectorizer.fit_transform(X_train)
    X_test_transformed = vectorizer.transform(X_test)
    
    # Train Naive Bayes classifier
    print("Training model...")
    model = MultinomialNB()
    model.fit(X_train_transformed, y_train)
    
    # Evaluate
    print("Evaluating model...")
    y_pred = model.predict(X_test_transformed)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"Accuracy: {accuracy * 100:.2f}%")
    print("Classification Report:")
    print(classification_report(y_test, y_pred))
    
    # Save the model and vectorizer
    print("Saving model and vectorizer...")
    joblib.dump(model, 'spam_model.pkl')
    joblib.dump(vectorizer, 'vectorizer.pkl')
    print("Done! You can now use 'spam_model.pkl' and 'vectorizer.pkl' for predictions.")

if __name__ == "__main__":
    main()
