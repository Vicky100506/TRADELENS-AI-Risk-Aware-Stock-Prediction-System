from typing import Dict, Optional


class ExplainabilityEngine:

    @staticmethod
    def generate_explanation(
        ticker: str,
        probability: float,
        regime: str,
        regime_confidence: float,
        risk_metrics: Optional[Dict],
        decision: str,
        reason: str
    ) -> Dict:

        prediction_label = "UP" if probability >= 0.5 else "DOWN"

        # --------------------------------------------------
        # Confidence Level
        # --------------------------------------------------
        if probability >= 0.7:
            confidence_level = "HIGH"
        elif probability >= 0.6:
            confidence_level = "MODERATE"
        else:
            confidence_level = "LOW"

        explanation_points = []

        # --------------------------------------------------
        # Model Prediction
        # --------------------------------------------------
        explanation_points.append(
            f"Model predicts {prediction_label} movement "
            f"with {round(probability * 100, 2)}% probability."
        )

        explanation_points.append(
            f"Confidence level classified as {confidence_level}."
        )

        # --------------------------------------------------
        # Market Regime
        # --------------------------------------------------
        explanation_points.append(
            f"Current market regime detected as {regime} "
            f"(confidence {round(regime_confidence * 100, 2)}%)."
        )

        # --------------------------------------------------
        # Risk Metrics
        # --------------------------------------------------
        if risk_metrics:

            vol = risk_metrics.get("volatility", None)
            cvar = risk_metrics.get("CVaR", None)
            dd = risk_metrics.get("max_drawdown", None)

            if vol is not None:
                explanation_points.append(
                    f"Observed volatility is {round(vol * 100, 2)}%."
                )

            if cvar is not None:
                explanation_points.append(
                    f"CVaR (expected worst-case loss) estimated at "
                    f"{round(cvar * 100, 2)}%."
                )

            if dd is not None:
                explanation_points.append(
                    f"Historical maximum drawdown observed at "
                    f"{round(dd * 100, 2)}%."
                )

        else:
            explanation_points.append(
                "Risk metrics unavailable due to limited data."
            )

        # --------------------------------------------------
        # Decision Logic Explanation
        # --------------------------------------------------
        if decision == "BUY":
            explanation_points.append(
                "Decision: BUY because prediction is positive "
                "and risk conditions are acceptable."
            )

        elif decision == "SELL":
            explanation_points.append(
                "Decision: SELL due to negative prediction or elevated risk."
            )

        elif decision == "HOLD":
            explanation_points.append(
                "Decision: HOLD due to moderate confidence or uncertain market conditions."
            )

        # Additional reasoning from decision engine
        explanation_points.append(f"Decision engine reason: {reason}")

        # --------------------------------------------------
        # Final Structured Output
        # --------------------------------------------------
        output = {
            "asset": ticker,
            "model_prediction": prediction_label,
            "probability_up": round(probability, 4),
            "confidence_level": confidence_level,
            "market_regime": regime,
            "regime_confidence": round(regime_confidence, 4),
            "risk_metrics": risk_metrics,
            "final_decision": decision,
            "decision_reason": reason,
            "explanation_summary": " | ".join(explanation_points)
        }

        return output