from flask import Flask, render_template, request
import pandas as pd
import joblib
from pathlib import Path

app = Flask(__name__)

# Load the trained model
model_path = Path(__file__).resolve().parent / "crop_recommendation_model.pkl"
model = joblib.load(model_path)

features = [
    "N", "P", "K", "temperature",
    "humidity", "ph", "rainfall"
]

@app.route("/", methods=["GET", "POST"])
def home():
    prediction = None
    error = None
    values = {}

    if request.method == "POST":
        try:
            values = {
                feature: request.form[feature]
                for feature in features
            }

            input_data = pd.DataFrame([{
                feature: float(values[feature])
                for feature in features
            }], columns=features)

            prediction = model.predict(input_data)[0]

        except (ValueError, KeyError):
            error = "Please enter valid values in all fields."

    return render_template(
        "index.html",
        prediction=prediction,
        error=error,
        values=values
    )

if __name__ == "__main__":
    app.run(debug=True)