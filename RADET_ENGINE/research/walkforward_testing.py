# research/walkforward_testing.py

import pandas as pd
import yfinance as yf

from xgboost import XGBClassifier
from sklearn.metrics import accuracy_score

from app.services.features.feature_engineering import generate_features
from research.universe import STOCK_UNIVERSE


def load_data():

    all_data = []

    print("Downloading historical data...")

    for ticker in STOCK_UNIVERSE:

        try:
            df = yf.download(ticker, start="2018-01-01", end="2024-01-01")

            df["ticker"] = ticker
            df.reset_index(inplace=True)

            all_data.append(df)

        except:
            continue

    df = pd.concat(all_data)

    df["year"] = pd.to_datetime(df["Date"]).dt.year

    return df


def walkforward_test():

    df = load_data()

    df = generate_features(df)

    df = df.dropna()

    feature_cols = [
        "returns",
        "volatility",
        "momentum_5",
        "momentum_10",
        "momentum_20",
        "sma_10",
        "sma_20",
        "sma_50",
        "atr"
    ]

    years = sorted(df["year"].unique())

    results = []

    print("\nStarting Walk Forward Testing\n")

    for i in range(3, len(years)):

        train_years = years[:i]
        test_year = years[i]

        train_df = df[df["year"].isin(train_years)]
        test_df = df[df["year"] == test_year]

        X_train = train_df[feature_cols]
        y_train = train_df["target"]

        X_test = test_df[feature_cols]
        y_test = test_df["target"]

        model = XGBClassifier(
            n_estimators=200,
            max_depth=5,
            learning_rate=0.05
        )

        model.fit(X_train, y_train)

        preds = model.predict(X_test)

        acc = accuracy_score(y_test, preds)

        results.append(acc)

        print(f"Test Year {test_year} Accuracy: {acc:.4f}")

    avg_acc = sum(results) / len(results)

    print("\nWalk Forward Average Accuracy:", round(avg_acc, 4))


if __name__ == "__main__":
    walkforward_test()