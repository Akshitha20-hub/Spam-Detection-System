import pandas as pd
import pickle

# Load model and encoders
model = pickle.load(open("model.pkl", "rb"))
encoders = pickle.load(open("encoders.pkl", "rb"))

print("\n========== IPL WINNER PREDICTION ==========\n")

print("Available Teams:")
for team in encoders["team1"].classes_:
    print("-", team)

print("\nAvailable Venues:")
for venue in encoders["venue"].classes_:
    print("-", venue)

print("\nEnter details exactly as shown above:\n")

team1 = input("Team 1: ")
team2 = input("Team 2: ")
toss_winner = input("Toss Winner: ")
toss_decision = input("Toss Decision (bat/field): ")
venue = input("Venue: ")

# Create dataframe
df = pd.DataFrame({
    "team1": [team1],
    "team2": [team2],
    "toss_winner": [toss_winner],
    "toss_decision": [toss_decision],
    "venue": [venue]
})

try:
    # Encode inputs
    for col in df.columns:
        df[col] = encoders[col].transform(df[col])

    # Predict
    prediction = model.predict(df)

    # Decode winner
    winner = encoders["winner"].inverse_transform(prediction)

    print("\n================================")
    print("Predicted Winner:", winner[0])
    print("================================")

except ValueError as e:
    print("\nERROR!")
    print(e)

    print("\nPlease use only the values shown in the lists above.")