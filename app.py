from flask import Flask, render_template, request
import pandas as pd
import joblib
from pathlib import Path

app = Flask(__name__)

# Load crop recommendation model
base_path = Path(__file__).resolve().parent

crop_model_path = base_path / "crop_recommendation_model.pkl"
crop_model = joblib.load(crop_model_path)

# Load market price prediction model
market_model_path = base_path / "market_price_model.pkl"
market_model = joblib.load(market_model_path)

# Crop recommendation features
features = [
    "N", "P", "K", "temperature",
    "humidity", "ph", "rainfall"
]


# Existing crop recommendation page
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

            prediction = crop_model.predict(input_data)[0]

        except (ValueError, KeyError):
            error = "Please enter valid values in all fields."

    return render_template(
        "index.html",
        prediction=prediction,
        error=error,
        values=values
    )


# Market price and income prediction page
@app.route("/market-price", methods=["GET", "POST"])
def market_price():
    result = None
    error = None
    values = {}

    if request.method == "POST":
        try:
            values = {
                "crop": request.form["crop"],
                "state": request.form["state"],
                "district": request.form["district"],
                "mandi": request.form["mandi"],
                "variety": request.form["variety"],
                "date": request.form["date"],
                "land_size": request.form["land_size"],
                "yield_per_acre": request.form["yield_per_acre"]
            }

            # Convert date
            date = pd.to_datetime(values["date"])

            # Prepare model input
            input_data = pd.DataFrame([{
                "Crop": values["crop"],
                "State": values["state"],
                "District": values["district"],
                "Mandi": values["mandi"],
                "Variety": values["variety"],
                "Year": date.year,
                "Month": date.month,
                "Day": date.day
            }])

            # Predict market price
            predicted_price = float(
                market_model.predict(input_data)[0]
            )

            # Read land and yield
            land_size = float(values["land_size"])
            yield_per_acre = float(values["yield_per_acre"])

            if land_size <= 0 or yield_per_acre <= 0:
                raise ValueError("Land size and yield must be positive.")

            # Calculate production
            total_production = land_size * yield_per_acre

            # Calculate gross income
            total_income = total_production * predicted_price

            result = {
                "crop": values["crop"],
                "predicted_price": round(predicted_price, 2),
                "land_size": land_size,
                "yield_per_acre": yield_per_acre,
                "total_production": round(total_production, 2),
                "total_income": round(total_income, 2)
            }

        except (ValueError, KeyError):
            error = "Please enter valid details. Land size and yield must be positive."

    return render_template(
        "market_price.html",
        result=result,
        error=error,
        values=values
    )


if __name__ == "__main__":
    app.run(debug=True)
