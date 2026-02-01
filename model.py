import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from datetime import datetime
from pathlib import Path

class RandomForestPricePredictor:
    def __init__(self):
        self.model = RandomForestRegressor(
            n_estimators=200,
            random_state=42
        )
        self.is_trained = False
        self.t0 = None

    def load_training_data(self, csv_path="save.csv", coin_pair="BTC_USDT"):
        csv_path = Path(csv_path)

        if not csv_path.exists():
            raise FileNotFoundError(f"Training data not found at: {csv_path.resolve()}")

        df = pd.read_csv(csv_path)

        df = df[df["coin_pair"] == coin_pair]

        if len(df) < 10:
            raise ValueError("Not enough data to train the model.")

        df["timestamp"] = pd.to_datetime(df["timestamp"])
        self.t0 = df["timestamp"].min()

        # numeric feature
        df["time_numeric"] = (df["timestamp"] - self.t0).dt.total_seconds()

        # additional features
        df["minute"] = df["timestamp"].dt.minute
        df["hour"] = df["timestamp"].dt.hour

        X = df[["time_numeric", "hour", "minute"]]
        y = df["price"]

        self.model.fit(X, y)
        self.is_trained = True

    def predict_next_price(self):
        if not self.is_trained:
            raise ValueError("Model is not trained yet.")

        now = datetime.utcnow()
        time_numeric = (now - self.t0).total_seconds()

        input_df = pd.DataFrame([{
            "time_numeric": time_numeric,
            "hour": now.hour,
            "minute": now.minute
        }])

        return float(self.model.predict(input_df)[0])
