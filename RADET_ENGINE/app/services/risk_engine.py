import numpy as np
import pandas as pd


class RiskEngine:

    # ==========================================================
    # 1️⃣ Portfolio Mode (Ranking Risk Score)
    # ==========================================================

    @staticmethod
    def compute_risk_scores(historical_data):

        raw_risk = {}

        for ticker, df in historical_data.items():

            if df is None or df.empty:
                continue

            if "Close" not in df.columns:
                continue

            returns = df["Close"].pct_change().dropna()

            if len(returns) < 30:
                continue

            volatility = returns.std().item()
            var_95 = abs(np.percentile(returns, 5))

            cumulative = (1 + returns).cumprod()
            peak = cumulative.cummax()
            drawdown = (cumulative - peak) / peak
            max_drawdown = abs(drawdown.min().item())

            raw_risk[ticker] = {
                "volatility": volatility,
                "var_95": float(var_95),
                "max_drawdown": max_drawdown
            }

        if not raw_risk:
            raise ValueError("No valid risk data computed.")

        tickers = list(raw_risk.keys())

        vol_values = np.array([raw_risk[t]["volatility"] for t in tickers])
        var_values = np.array([raw_risk[t]["var_95"] for t in tickers])
        dd_values = np.array([raw_risk[t]["max_drawdown"] for t in tickers])

        def normalize(arr):
            return (arr - arr.min()) / (arr.max() - arr.min() + 1e-8)

        vol_norm = normalize(vol_values)
        var_norm = normalize(var_values)
        dd_norm = normalize(dd_values)

        risk_scores = {}

        for i, ticker in enumerate(tickers):

            risk_score = (
                0.4 * vol_norm[i] +
                0.3 * var_norm[i] +
                0.3 * dd_norm[i]
            )

            risk_scores[ticker] = float(risk_score)

        return risk_scores


    # ==========================================================
    # 2️⃣ Single Stock Mode (RADET Decision Metrics)
    # ==========================================================

    @staticmethod
    def compute_risk_metrics(df: pd.DataFrame):

        if df is None or df.empty:
            return None

        if "Close" not in df.columns:
            return None

        returns = df["Close"].pct_change().dropna()

        if len(returns) < 30:
            return None

        # VaR (5%)
        var_95 = float(np.percentile(returns, 5))

        # CVaR (Expected Shortfall)
        tail_losses = returns[returns <= var_95]
        cvar_95 = tail_losses.mean().item()

        # Volatility
        volatility = returns.std().item()

        # Max Drawdown
        cumulative = (1 + returns).cumprod()
        peak = cumulative.cummax()
        drawdown = (cumulative - peak) / peak
        max_drawdown = drawdown.min().item()

        return {
            "VaR": abs(var_95),
            "CVaR": abs(cvar_95),
            "volatility": abs(volatility),
            "max_drawdown": abs(max_drawdown)
        }


# ==========================================================
# Convenience Wrapper (Used by decision_engine)
# ==========================================================

def calculate_risk_metrics(df: pd.DataFrame):
    return RiskEngine.compute_risk_metrics(df)