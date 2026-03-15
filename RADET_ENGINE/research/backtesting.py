import pandas as pd
import numpy as np
import joblib
import yfinance as yf

from app.services.features.feature_engineering import generate_features
from research.universe import STOCK_UNIVERSE


REBALANCE_DAYS = 5
TOP_N = 10


def run_backtest():

    print("Loading model...")
    model = joblib.load("saved_models/model.pkl")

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

    df = generate_features(df)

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

    portfolio_returns = []

    dates = sorted(df["Date"].unique())

    for i in range(50, len(dates), REBALANCE_DAYS):

        date = dates[i]

        day_data = df[df["Date"] == date]

        if len(day_data) == 0:
            continue

        X = day_data[feature_cols]

        probs = model.predict_proba(X)[:, 1]

        day_data = day_data.copy()
        day_data["prob"] = probs

        selected = day_data.sort_values("prob", ascending=False).head(TOP_N)

        returns = selected["future_return"].mean()

        portfolio_returns.append(returns)

    portfolio_returns = pd.Series(portfolio_returns)

    cumulative_returns = (1 + portfolio_returns).cumprod()

    sharpe = portfolio_returns.mean() / portfolio_returns.std() * np.sqrt(252)

    print("\nBacktest Results")
    print("Total Return:", cumulative_returns.iloc[-1])
    print("Sharpe Ratio:", sharpe)


if __name__ == "__main__":
    run_backtest()