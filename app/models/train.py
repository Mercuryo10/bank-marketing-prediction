"""Model training and evaluation for bank marketing subscription prediction."""

import joblib
from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import cross_val_score, train_test_split

from app.utils.data_loader import load_train_data, MODELS_DIR, preprocess_for_training

# ── Constants ──────────────────────────────────────────────────────────────────

RANDOM_STATE = 42
TEST_SIZE = 0.2
AUC_THRESHOLD = 0.70

MODEL_PATH = MODELS_DIR / "model.pkl"
PREPROCESSORS_PATH = MODELS_DIR / "preprocessors.pkl"


# ── Training ───────────────────────────────────────────────────────────────────


def train_model(
    model=None,
    test_size: float = TEST_SIZE,
    random_state: int = RANDOM_STATE,
) -> dict:
    """Train a classification model and return metrics.

    Args:
        model: A scikit-learn classifier instance. Defaults to RandomForest.
        test_size: Fraction of data to hold out for evaluation.
        random_state: Seed for reproducibility.

    Returns:
        dict with keys: model, preprocessors, metrics (auc, accuracy, f1,
        precision, recall, cv_auc_mean, cv_auc_std), X_test, y_test,
        y_pred, y_proba.
    """
    # Load and preprocess
    df = load_train_data()
    X, y, preprocessors = preprocess_for_training(df)

    # Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )

    # Default model: RandomForest with balanced class weights
    if model is None:
        model = RandomForestClassifier(
            n_estimators=100,
            max_depth=15,
            class_weight="balanced",
            random_state=random_state,
            n_jobs=-1,
        )

    # Fit
    model.fit(X_train, y_train)

    # Predict
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1]

    # Metrics
    auc = roc_auc_score(y_test, y_proba)
    accuracy = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred)
    recall = recall_score(y_test, y_pred)

    # Cross-validation AUC
    cv_scores = cross_val_score(model, X, y, cv=5, scoring="roc_auc", n_jobs=-1)
    cv_auc_mean = float(np.mean(cv_scores))
    cv_auc_std = float(np.std(cv_scores))

    metrics = {
        "auc": round(auc, 4),
        "accuracy": round(accuracy, 4),
        "f1": round(f1, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "cv_auc_mean": round(cv_auc_mean, 4),
        "cv_auc_std": round(cv_auc_std, 4),
    }

    result = {
        "model": model,
        "preprocessors": preprocessors,
        "metrics": metrics,
        "X_test": X_test,
        "y_test": y_test,
        "y_pred": y_pred,
        "y_proba": y_proba,
    }

    return result


# ── Persistence ────────────────────────────────────────────────────────────────


def save_model(model, preprocessors: dict, metrics: dict) -> None:
    """Persist trained model, preprocessors, and metrics to disk."""
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    joblib.dump(preprocessors, PREPROCESSORS_PATH)
    joblib.dump(metrics, MODELS_DIR / "metrics.pkl")


def load_model():
    """Load the persisted model and preprocessors. Returns (model, preps, metrics)."""
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model not found at {MODEL_PATH}. Please train the model first."
        )
    model = joblib.load(MODEL_PATH)
    preps = joblib.load(PREPROCESSORS_PATH)
    metrics_path = MODELS_DIR / "metrics.pkl"
    metrics = joblib.load(metrics_path) if metrics_path.exists() else {}
    return model, preps, metrics


# ── CLI entry point ────────────────────────────────────────────────────────────


def main():
    """Train model and save artifacts. Suitable for CLI invocation."""
    print("Training model on bank marketing data...")
    result = train_model()

    metrics = result["metrics"]
    print(f"\nMetrics:")
    print(f"  AUC:       {metrics['auc']:.4f}")
    print(f"  Accuracy:  {metrics['accuracy']:.4f}")
    print(f"  F1:        {metrics['f1']:.4f}")
    print(f"  Precision: {metrics['precision']:.4f}")
    print(f"  Recall:    {metrics['recall']:.4f}")
    print(f"  CV AUC:    {metrics['cv_auc_mean']:.4f} ± {metrics['cv_auc_std']:.4f}")

    if metrics["auc"] < AUC_THRESHOLD:
        print(
            f"\n⚠ Warning: AUC {metrics['auc']:.4f} is below threshold "
            f"{AUC_THRESHOLD}. Consider feature engineering or model tuning."
        )

    save_model(result["model"], result["preprocessors"], metrics)
    print(f"\nModel saved to {MODEL_PATH}")
    print(f"Preprocessors saved to {PREPROCESSORS_PATH}")
    print("Done.")


if __name__ == "__main__":
    main()
