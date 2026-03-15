"""
TRADELENS AI Feature Engineering
--------------------------------
Creates quantitative features used by the model.

Works for:
• research training
• REST API prediction
"""

import pandas as pd
import numpy as np


# ==========================================================
# MODEL FEATURES
# ==========================================================

FEATURE_COLUMNS = [
    "Open",
    "High",
    "Low",
    "Close",
    "Volume",
    "returns_1",
    "returns_5",
    "returns_10",
    "returns_20",
    "volatility_10",
    "volatility_20",
    "momentum_5",
    "momentum_10",
    "momentum_20",
    "sma_10",
    "sma_20",
    "ema_10",
    "ema_20",
    "rsi_14",
    "atr_14"
]


class FeatureEngineer:

    @staticmethod
    def generate_features(df: pd.DataFrame) -> pd.DataFrame:

        df = df.copy()

        # ------------------------------------------------------
        # Fix yfinance column structure
        # ------------------------------------------------------

        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        # Ensure numeric columns
        for col in ["Open", "High", "Low", "Close", "Volume"]:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")

        # Ensure chronological order
        if "date" in df.columns:
            df = df.sort_values("date")
        else:
            df = df.sort_index()

        # ------------------------------------------------------
        # RETURNS
        # ------------------------------------------------------

        df["returns_1"] = df["Close"].pct_change(1)
        df["returns_5"] = df["Close"].pct_change(5)
        df["returns_10"] = df["Close"].pct_change(10)
        df["returns_20"] = df["Close"].pct_change(20)

        # ------------------------------------------------------
        # VOLATILITY
        # ------------------------------------------------------

        df["volatility_10"] = (
            df["returns_1"].rolling(10).std() * np.sqrt(252)
        )

        df["volatility_20"] = (
            df["returns_1"].rolling(20).std() * np.sqrt(252)
        )

        # ------------------------------------------------------
        # MOMENTUM
        # ------------------------------------------------------

        df["momentum_5"] = df["Close"] / df["Close"].shift(5) - 1
        df["momentum_10"] = df["Close"] / df["Close"].shift(10) - 1
        df["momentum_20"] = df["Close"] / df["Close"].shift(20) - 1

        # ------------------------------------------------------
        # SIMPLE MOVING AVERAGES
        # ------------------------------------------------------

        df["sma_10"] = df["Close"].rolling(10).mean()
        df["sma_20"] = df["Close"].rolling(20).mean()

        # ------------------------------------------------------
        # EXPONENTIAL MOVING AVERAGES
        # ------------------------------------------------------

        df["ema_10"] = df["Close"].ewm(span=10, adjust=False).mean()
        df["ema_20"] = df["Close"].ewm(span=20, adjust=False).mean()

        # ------------------------------------------------------
        # RSI (Relative Strength Index)
        # ------------------------------------------------------

        delta = df["Close"].diff()

        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)

        avg_gain = gain.rolling(14).mean()
        avg_loss = loss.rolling(14).mean()

        rs = avg_gain / avg_loss

        df["rsi_14"] = 100 - (100 / (1 + rs))

        # ------------------------------------------------------
        # ATR (Average True Range)
        # ------------------------------------------------------

        high_low = df["High"] - df["Low"]
        high_close = (df["High"] - df["Close"].shift()).abs()
        low_close = (df["Low"] - df["Close"].shift()).abs()

        true_range = pd.concat(
            [high_low, high_close, low_close], axis=1
        ).max(axis=1)

        df["atr_14"] = true_range.rolling(14).mean()

        # ------------------------------------------------------
        # TARGET (Training Only)
        # ------------------------------------------------------

        df["target"] = (df["Close"].shift(-5) > df["Close"]).astype(int)

        # ------------------------------------------------------
        # CLEAN DATA
        # ------------------------------------------------------

        df = df.dropna()

        return df


# ==========================================================
# Convenience Function
# ==========================================================

def generate_features(df: pd.DataFrame) -> pd.DataFrame:
    return FeatureEngineer.generate_features(df)