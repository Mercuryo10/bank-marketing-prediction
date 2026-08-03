"""Tests for app/models/train.py."""

import joblib
import pytest
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression

from app.models.train import (
    AUC_THRESHOLD,
    MODEL_PATH,
    PREPROCESSORS_PATH,
    load_model,
    save_model,
    train_model,
)


class TestTrainModel:
    @pytest.fixture(scope="class")
    @classmethod
    def result(cls):
        """Train once and reuse across tests in this class."""
        return train_model(test_size=0.2, random_state=42)

    def test_returns_dict_with_required_keys(self, result):
        for key in [
            "model",
            "preprocessors",
            "metrics",
            "X_test",
            "y_test",
            "y_pred",
            "y_proba",
        ]:
            assert key in result

    def test_model_is_fitted(self, result):
        model = result["model"]
        assert hasattr(model, "predict")

    def test_y_pred_is_binary(self, result):
        assert set(result["y_pred"]) <= {0, 1}

    def test_y_proba_in_range(self, result):
        proba = result["y_proba"]
        assert (proba >= 0).all()
        assert (proba <= 1).all()

    def test_auc_above_threshold(self, result):
        assert result["metrics"]["auc"] >= AUC_THRESHOLD, (
            f"AUC {result['metrics']['auc']} below threshold {AUC_THRESHOLD}"
        )

    def test_all_metrics_present(self, result):
        m = result["metrics"]
        for key in ["auc", "accuracy", "f1", "precision", "recall", "cv_auc_mean", "cv_auc_std"]:
            assert key in m
            assert isinstance(m[key], float)

    def test_metrics_in_reasonable_range(self, result):
        m = result["metrics"]
        assert 0 <= m["auc"] <= 1
        assert 0 <= m["accuracy"] <= 1
        assert 0 <= m["f1"] <= 1

    def test_cv_auc_std_non_negative(self, result):
        assert result["metrics"]["cv_auc_std"] >= 0

    def test_X_test_y_test_same_length(self, result):
        assert len(result["X_test"]) == len(result["y_test"])
        assert len(result["y_test"]) == len(result["y_pred"])

    def test_with_logistic_regression(self):
        """Ensure it works with a different model type."""
        result = train_model(
            model=LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42),
            test_size=0.3,
        )
        assert result["metrics"]["auc"] > 0.5


class TestSaveAndLoadModel:
    @pytest.fixture(scope="class")
    @classmethod
    def saved(cls):
        result = train_model(test_size=0.2, random_state=42)
        save_model(result["model"], result["preprocessors"], result["metrics"])
        return result

    def test_model_file_exists(self, saved):
        assert MODEL_PATH.exists()

    def test_preprocessors_file_exists(self, saved):
        assert PREPROCESSORS_PATH.exists()

    def test_metrics_file_exists(self, saved):
        import app.models.train as t
        assert (t.MODELS_DIR / "metrics.pkl").exists()

    def test_load_returns_three_items(self, saved):
        model, preps, metrics = load_model()
        assert model is not None
        assert preps is not None
        assert isinstance(metrics, dict)

    def test_loaded_model_can_predict(self, saved):
        model, preps, _ = load_model()
        from app.utils.data_loader import preprocess_for_prediction, load_train_data

        df = load_train_data()
        sample = df.drop(columns=["subscribe"]).head(5)
        X = preprocess_for_prediction(sample, preps)
        pred = model.predict(X)
        assert len(pred) == 5
        assert set(pred) <= {0, 1}

    def test_load_metrics_match_original(self, saved):
        _, _, metrics = load_model()
        assert metrics["auc"] == saved["metrics"]["auc"]


class TestLoadModelMissing:
    def test_raises_when_model_not_found(self, tmp_path, monkeypatch):
        monkeypatch.setattr("app.models.train.MODEL_PATH", tmp_path / "nonexistent.pkl")
        with pytest.raises(FileNotFoundError, match="Model not found"):
            load_model()
