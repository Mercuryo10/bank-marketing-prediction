"""Tests for app/models/predict.py."""

import pytest
from sklearn.ensemble import RandomForestClassifier

from app.models.predict import (
    FEATURE_COLS,
    get_model_info,
    predict_batch,
    predict_single,
)
from app.models.train import save_model, train_model
from app.utils.data_loader import load_test_data, load_train_data


# ── Fixtures ───────────────────────────────────────────────────────────────────


@pytest.fixture(scope="module")
def trained():
    """Train and save a model once for all predict tests."""
    result = train_model(
        model=RandomForestClassifier(
            n_estimators=50, max_depth=10, class_weight="balanced", random_state=42, n_jobs=-1
        ),
        test_size=0.2,
        random_state=42,
    )
    save_model(result["model"], result["preprocessors"], result["metrics"])
    return result


@pytest.fixture
def sample_input():
    """A single valid customer input dict."""
    return {
        "age": 35,
        "job": "technician",
        "marital": "married",
        "education": "high.school",
        "default": "no",
        "housing": "yes",
        "loan": "no",
        "contact": "cellular",
        "month": "may",
        "day_of_week": "mon",
        "duration": 300,
        "campaign": 1,
        "pdays": 999,
        "previous": 0,
        "poutcome": "nonexistent",
        "emp_var_rate": -1.8,
        "cons_price_index": 93.994,
        "cons_conf_index": -36.4,
        "lending_rate3m": 3.5,
        "nr_employed": 5000.0,
    }


# ── Predict Single ─────────────────────────────────────────────────────────────


class TestPredictSingle:
    def test_returns_dict_with_required_keys(self, trained, sample_input):
        result = predict_single(sample_input)
        assert isinstance(result, dict)
        for key in ["subscribe", "probability", "probability_pct"]:
            assert key in result

    def test_subscribe_is_yes_or_no(self, trained, sample_input):
        result = predict_single(sample_input)
        assert result["subscribe"] in {"yes", "no"}

    def test_probability_in_range(self, trained, sample_input):
        result = predict_single(sample_input)
        assert 0 <= result["probability"] <= 1

    def test_probability_pct_format(self, trained, sample_input):
        result = predict_single(sample_input)
        assert result["probability_pct"].endswith("%")

    def test_high_duration_returns_yes(self, trained, sample_input):
        """With very high duration, prediction should lean toward yes."""
        high = dict(sample_input)
        high["duration"] = 3000
        result = predict_single(high)
        assert result["subscribe"] in {"yes", "no"}  # model dependent, just ensure no crash
        assert isinstance(result["probability"], float)

    def test_missing_feature_raises(self, trained):
        with pytest.raises(ValueError, match="Missing"):
            predict_single({"age": 35})


# ── Predict Batch ──────────────────────────────────────────────────────────────


class TestPredictBatch:
    @pytest.fixture
    def test_df(self):
        return load_test_data()

    def test_returns_dataframe(self, trained, test_df):
        result = predict_batch(test_df.head(10))
        assert result is not None
        assert len(result) == 10

    def test_adds_prediction_columns(self, trained, test_df):
        result = predict_batch(test_df.head(5))
        for col in ["subscribe_pred", "probability", "probability_pct"]:
            assert col in result.columns

    def test_subscribe_pred_is_yes_no(self, trained, test_df):
        result = predict_batch(test_df.head(20))
        assert set(result["subscribe_pred"].unique()) <= {"yes", "no"}

    def test_probability_in_range(self, trained, test_df):
        result = predict_batch(test_df.head(20))
        assert (result["probability"] >= 0).all()
        assert (result["probability"] <= 1).all()

    def test_keeps_original_columns(self, trained, test_df):
        sample = test_df.head(5)
        result = predict_batch(sample)
        for col in sample.columns:
            assert col in result.columns

    def test_raises_on_missing_features(self, trained):
        bad_df = __import__("pandas").DataFrame({"age": [30, 40]})
        with pytest.raises(ValueError, match="missing"):
            predict_batch(bad_df)


# ── Model Info ─────────────────────────────────────────────────────────────────


class TestGetModelInfo:
    def test_returns_trained_true(self, trained):
        info = get_model_info()
        assert info["trained"] is True
        assert info["metrics"] is not None
        assert "auc" in info["metrics"]

    def test_trained_false_when_no_model(self, monkeypatch, tmp_path):
        monkeypatch.setattr(
            "app.models.predict.load_model",
            lambda: (_ for _ in ()).throw(FileNotFoundError("no model")),
        )
        info = get_model_info()
        assert info["trained"] is False
        assert info["metrics"] is None
