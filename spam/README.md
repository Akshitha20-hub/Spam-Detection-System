# Spam Mail Detection Project

This is a Spam Mail Detection project for the InternPe AI/ML 6 Weeks task. It uses a Naive Bayes classifier (MultinomialNB) and TF-IDF vectorization to classify messages as Spam or Ham.

## Project Structure

*   `train_model.py`: Script to download the SMS Spam Collection dataset, train the machine learning model, and save the model as `.pkl` files.
*   `app.py`: A modern, dark-themed Streamlit web application to test the model interactively.
*   `requirements.txt`: List of Python dependencies.
*   `README.md`: Instructions to run the project.

## How to Run Locally

### 1. Install Dependencies
Open your terminal and install the required Python libraries:
```bash
pip install -r requirements.txt
```

### 2. Train the Model
Run the training script. This will download the dataset from the UCI Machine Learning Repository and generate `spam_model.pkl` and `vectorizer.pkl`.
```bash
python train_model.py
```

### 3. Run the Web App
Start the Streamlit application:
```bash
streamlit run app.py
```
This will open the spam detector in your web browser. You can type or paste any message to test if the model classifies it as Spam or Not Spam!

## LinkedIn Post & Video Submission
To complete your InternPe task:
1. Run the Streamlit app.
2. Record your screen showing the code and demonstrating the Streamlit app with a few spam and ham messages.
3. Post the video on LinkedIn.
4. Tag **InternPe** in your post.
