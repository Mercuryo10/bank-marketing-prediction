"""Data loading and preprocessing utilities for bank marketing data."""

from pathlib import Path

import pandas as pd
from sklearn.preprocessing import LabelEncoder, StandardScaler

# ── Constants ──────────────────────────────────────────────────────────────────

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
DATA_DIR = PROJECT_ROOT / "data"
MODELS_DIR = PROJECT_ROOT / "models"

CATEGORICAL_COLS = [
    "job",
    "marital",
    "education",
    "default",
    "housing",
    "loan",
    "contact",
    "month",
    "day_of_week",
    "poutcome",
]

NUMERICAL_COLS = [
    "age",
    "duration",
    "campaign",
    "pdays",
    "previous",
    "emp_var_rate",
    "cons_price_index",
    "cons_conf_index",
    "lending_rate3m",
    "nr_employed",
]

TARGET_COL = "subscribe"
DROP_COLS = ["id"]


# ── Data Loading ───────────────────────────────────────────────────────────────


def load_train_data() -> pd.DataFrame:
    """Load the training dataset (has subscribe column)."""
    path = DATA_DIR / "train.csv"
    if not path.exists():
        raise FileNotFoundError(f"Training data not found: {path}")
    return pd.read_csv(path)


def load_test_data() -> pd.DataFrame:
    """Load the test dataset (no subscribe column, for prediction demo)."""
    path = DATA_DIR / "test.csv"
    if not path.exists():
        raise FileNotFoundError(f"Test data not found: {path}")
    return pd.read_csv(path)


# ── Feature Info ───────────────────────────────────────────────────────────────


def get_numerical_stats(df: pd.DataFrame) -> dict:
    """Return basic statistics for numerical columns as a dict."""
    numerical_cols = [c for c in NUMERICAL_COLS if c in df.columns]
    if not numerical_cols:
        return {}
    return df[numerical_cols].describe().to_dict()


def get_column_info(df: pd.DataFrame) -> list[dict]:
    """Return per-column metadata: name, dtype, nunique, sample values.

    Returns a list of dicts usable by Streamlit tables.
    """
    rows = []
    for col in df.columns:
        dtype = str(df[col].dtype)
        nunique = df[col].nunique()
        sample_vals = df[col].dropna().unique()[:5].tolist()
        sample_str = ", ".join(str(v) for v in sample_vals)
        if len(sample_vals) < nunique:
            sample_str += " …"
        rows.append(
            {
                "列名": col,
                "类型": dtype,
                "唯一值数": nunique,
                "缺失值": int(df[col].isna().sum()),
                "示例值": sample_str,
            }
        )
    return rows


# ── Preprocessing for ML ──────────────────────────────────────────────────────


def preprocess_for_training(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series, dict]:
    """Prepare features and target for model training.

    Returns (X, y, preprocessors) where preprocessors is a dict containing
    the fitted LabelEncoders and StandardScaler for reuse during prediction.
    """
    df = df.copy()

    # Drop ID-like columns
    df = df.drop(columns=[c for c in DROP_COLS if c in df.columns], errors="ignore")

    # Separate target
    y = df[TARGET_COL].map({"yes": 1, "no": 0})
    if y.isna().any():
        raise ValueError("Target column contains unexpected values (not yes/no)")
    df = df.drop(columns=[TARGET_COL])

    feature_cols = list(df.columns)

    # Encode categorical columns
    encoders: dict[str, LabelEncoder] = {}
    for col in [c for c in CATEGORICAL_COLS if c in df.columns]:
        le = LabelEncoder()
        df[col] = le.fit_transform(df[col].astype(str))
        encoders[col] = le

    # Scale numerical columns
    num_cols = [c for c in NUMERICAL_COLS if c in df.columns]
    scaler = StandardScaler()
    if num_cols:
        df[num_cols] = scaler.fit_transform(df[num_cols])

    preprocessors = {
        "feature_cols": feature_cols,
        "encoders": encoders,
        "scaler": scaler,
        "num_cols": num_cols,
        "cat_cols": [c for c in CATEGORICAL_COLS if c in df.columns],
    }

    return df, y, preprocessors


def preprocess_for_prediction(
    df: pd.DataFrame, preprocessors: dict
) -> pd.DataFrame:
    """Apply the same preprocessing (from training) to new data for prediction.

    Args:
        df: Raw input DataFrame (should have same feature columns as training).
        preprocessors: The dict returned by preprocess_for_training.

    Returns:
        Preprocessed feature DataFrame ready for model.predict.
    """
    df = df.copy()

    # Drop ID-like columns
    df = df.drop(columns=[c for c in DROP_COLS if c in df.columns], errors="ignore")

    # Keep only known feature columns
    feature_cols = preprocessors["feature_cols"]
    missing = set(feature_cols) - set(df.columns)
    if missing:
        raise ValueError(f"Input missing columns: {missing}")
    df = df[feature_cols]

    # Apply label encoders
    for col, le in preprocessors["encoders"].items():
        if col in df.columns:
            # Handle unseen categories by mapping to -1
            known = set(le.classes_)
            df[col] = df[col].astype(str).apply(
                lambda x: le.transform([x])[0] if x in known else -1
            )

    # Apply scaler
    num_cols = preprocessors["num_cols"]
    if num_cols:
        df[num_cols] = preprocessors["scaler"].transform(df[num_cols])

    return df
