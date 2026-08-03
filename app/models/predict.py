"""Prediction / inference utilities for the trained model."""

import pandas as pd

from app.models.train import load_model
from app.utils.data_loader import (
    CATEGORICAL_COLS,
    NUMERICAL_COLS,
    preprocess_for_prediction,
)

# ── Constants ──────────────────────────────────────────────────────────────────

# All feature columns the model expects (no target, no id)
FEATURE_COLS = CATEGORICAL_COLS + NUMERICAL_COLS


# ── Single prediction ──────────────────────────────────────────────────────────


def predict_single(input_dict: dict) -> dict:
    """Predict subscription for a single customer record.

    Args:
        input_dict: Dict mapping feature column names to values.
            Keys should match CATEGORICAL_COLS + NUMERICAL_COLS.
            Example: {"age": 35, "job": "technician", ...}

    Returns:
        dict with keys:
            - subscribe: "yes" or "no"
            - probability: float (0-1) probability of "yes"
            - probability_pct: string like "72.5%"
    """
    model, preps, _ = load_model()

    # Build single-row DataFrame
    try:
        df = pd.DataFrame([input_dict])
    except Exception as e:
        raise ValueError(f"Invalid input_dict: {e}")

    # Validate required columns
    missing = set(FEATURE_COLS) - set(df.columns)
    if missing:
        raise ValueError(f"Missing required features: {missing}")

    # Preprocess
    X = preprocess_for_prediction(df[FEATURE_COLS], preps)

    # Predict
    pred = model.predict(X)[0]  # 0 or 1
    proba = model.predict_proba(X)[0, 1]  # probability of class "yes"

    return {
        "subscribe": "yes" if pred == 1 else "no",
        "probability": round(float(proba), 4),
        "probability_pct": f"{proba * 100:.1f}%",
    }


# ── Batch prediction ───────────────────────────────────────────────────────────


def predict_batch(df: pd.DataFrame) -> pd.DataFrame:
    """Predict subscription for multiple customer records (batch).

    Args:
        df: DataFrame with feature columns (same structure as test data).

    Returns:
        DataFrame with original columns plus: subscribe_pred, probability, probability_pct.
    """
    model, preps, _ = load_model()

    # Keep a copy for result
    result_df = df.copy()

    # Ensure required columns exist
    missing = set(FEATURE_COLS) - set(df.columns)
    if missing:
        raise ValueError(f"Input missing required columns: {missing}")

    input_features = df[FEATURE_COLS].copy()

    # Preprocess
    X = preprocess_for_prediction(input_features, preps)

    # Predict
    result_df["subscribe_pred"] = model.predict(X)
    result_df["subscribe_pred"] = result_df["subscribe_pred"].map({1: "yes", 0: "no"})
    result_df["probability"] = model.predict_proba(X)[:, 1].round(4)
    result_df["probability_pct"] = (
        (result_df["probability"] * 100).round(1).astype(str) + "%"
    )

    return result_df


# ── Model info ─────────────────────────────────────────────────────────────────


def get_model_info() -> dict:
    """Return model metadata for display in the prediction UI."""
    try:
        _, _, metrics = load_model()
        return {
            "trained": True,
            "metrics": metrics,
        }
    except FileNotFoundError:
        return {
            "trained": False,
            "metrics": None,
        }
