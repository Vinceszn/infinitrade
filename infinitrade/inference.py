from infinitrade.events import FeatureVector, InferenceResult


class InferenceService:
    """Simple baseline scorer; replace with calibrated ML model."""

    def predict(self, features: FeatureVector) -> InferenceResult:
        x = features.values
        score = 0.5 + 6.0 * x["btc_ret_10"] - 3.0 * x["pm_spread"] + 0.5 * x["pm_imbalance"]
        p_up = min(0.99, max(0.01, score))
        return InferenceResult(
            market_id=features.market_id,
            timestamp=features.timestamp,
            p_up=p_up,
            metadata={"model": "baseline-linear"},
        )
