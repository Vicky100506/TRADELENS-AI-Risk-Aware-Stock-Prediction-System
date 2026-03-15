from typing import Dict, Optional


class DecisionEngine:
    """
    RADET Decision Engine

    Combines:
    - Model prediction direction
    - Model probability
    - Market regime
    - Risk metrics

    to produce BUY / SELL / HOLD decisions.
    """

    @staticmethod
    def make_trade_decision(
        prediction: str,
        probability: float,
        risk_metrics: Optional[Dict],
        regime: str
    ):

        # --------------------------------------------------
        # Handle missing risk metrics
        # --------------------------------------------------

        if risk_metrics is None:
            return "HOLD", "Insufficient risk data"

        cvar = risk_metrics.get("CVaR", 0)
        drawdown = risk_metrics.get("max_drawdown", 0)

        # --------------------------------------------------
        # Volatile Market Regime
        # --------------------------------------------------

        if regime == "Volatile":

            if prediction == "UP" and probability > 0.67 and cvar < 0.05:
                return "BUY", "Strong signal with controlled downside in volatile regime"

            if prediction == "DOWN" and probability > 0.60:
                return "SELL", "Downside probability elevated in volatile regime"

            return "HOLD", "Risk too high under volatile conditions"

        # --------------------------------------------------
        # Stable Market Regime
        # --------------------------------------------------

        if regime == "Stable":

            if prediction == "UP" and probability > 0.60:
                return "BUY", "Positive momentum in stable regime"

            if prediction == "DOWN" and probability > 0.55:
                return "SELL", "Weak outlook despite stable regime"

            return "HOLD", "No strong statistical edge"

        # --------------------------------------------------
        # Neutral Market Regime
        # --------------------------------------------------

        if prediction == "UP" and probability > 0.63:
            return "BUY", "Moderate confidence under neutral regime"

        if prediction == "DOWN" and probability > 0.58:
            return "SELL", "Downside bias detected"

        return "HOLD", "Signal not strong enough"


# ======================================================
# API Wrapper (used by predict.py)
# ======================================================

def generate_decision(prediction, probability, risk_metrics, regime):
    return DecisionEngine.make_trade_decision(
        prediction,
        probability,
        risk_metrics,
        regime
    )