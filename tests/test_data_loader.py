"""Tests for app/utils/data_loader.py."""

import pandas as pd
import pytest

from app.utils.data_loader import (
    CATEGORICAL_COLS,
    DROP_COLS,
    NUMERICAL_COLS,
    TARGET_COL,
    get_column_info,
    get_numerical_stats,
    load_test_data,
    load_train_data,
    preprocess_for_prediction,
    preprocess_for_training,
)


# ── Fixtures ───────────────────────────────────────────────────────────────────


@pytest.fixture
def train_df():
    return load_train_data()


@pytest.fixture
def test_df():
    return load_test_data()


# ── Data loading ───────────────────────────────────────────────────────────────


class TestLoadTrainData:
    def test_returns_dataframe(self, train_df):
        assert isinstance(train_df, pd.DataFrame)

    def test_has_expected_columns(self, train_df):
        assert TARGET_COL in train_df.columns
        assert "id" in train_df.columns
        for col in CATEGORICAL_COLS + NUMERICAL_COLS:
            assert col in train_df.columns

    def test_shape_is_reasonable(self, train_df):
        assert len(train_df) > 10000
        assert len(train_df.columns) == 22

    def test_no_missing_values(self, train_df):
        assert train_df.isnull().sum().sum() == 0

    def test_subscribe_only_yes_no(self, train_df):
        assert set(train_df[TARGET_COL].unique()) <= {"yes", "no"}


class TestLoadTestData:
    def test_returns_dataframe(self, test_df):
        assert isinstance(test_df, pd.DataFrame)

    def test_has_no_subscribe_column(self, test_df):
        assert TARGET_COL not in test_df.columns

    def test_has_id_and_features(self, test_df):
        assert "id" in test_df.columns
        for col in CATEGORICAL_COLS + NUMERICAL_COLS:
            assert col in test_df.columns

    def test_shape_is_reasonable(self, test_df):
        assert len(test_df) > 1000
        assert len(test_df.columns) == 21


# ── Column info ────────────────────────────────────────────────────────────────


class TestGetColumnInfo:
    def test_returns_list_of_dicts(self, train_df):
        info = get_column_info(train_df)
        assert isinstance(info, list)
        assert len(info) == len(train_df.columns)
        for row in info:
            assert "列名" in row
            assert "类型" in row
            assert "唯一值数" in row
            assert "缺失值" in row
            assert "示例值" in row

    def test_missing_values_is_zero(self, train_df):
        info = get_column_info(train_df)
        for row in info:
            assert row["缺失值"] == 0


class TestGetNumericalStats:
    def test_returns_dict(self, train_df):
        stats = get_numerical_stats(train_df)
        assert isinstance(stats, dict)
        assert len(stats) > 0

    def test_contains_basic_stats(self, train_df):
        stats = get_numerical_stats(train_df)
        for col in NUMERICAL_COLS:
            if col in train_df.columns:
                # describe().to_dict() returns {col: {stat: value}}
                assert col in stats
                assert "mean" in stats[col]
                assert "std" in stats[col]
                assert "min" in stats[col]
                assert "max" in stats[col]


# ── Preprocessing for training ─────────────────────────────────────────────────


class TestPreprocessForTraining:
    @pytest.fixture
    def result(self, train_df):
        X, y, preprocessors = preprocess_for_training(train_df)
        return X, y, preprocessors

    def test_X_is_dataframe(self, result):
        X, _, _ = result
        assert isinstance(X, pd.DataFrame)

    def test_y_is_binary(self, result):
        _, y, _ = result
        assert set(y.unique()) <= {0, 1}

    def test_y_has_both_classes(self, result):
        _, y, _ = result
        assert 0 in y.values
        assert 1 in y.values

    def test_X_has_no_id_column(self, result):
        X, _, _ = result
        for col in DROP_COLS:
            assert col not in X.columns

    def test_X_has_no_subscribe_column(self, result):
        X, _, _ = result
        assert TARGET_COL not in X.columns

    def test_X_has_no_object_columns(self, result):
        X, _, _ = result
        object_cols = X.select_dtypes(include=["object"]).columns
        assert len(object_cols) == 0, f"Still has object cols: {list(object_cols)}"

    def test_y_length_matches_X(self, result):
        X, y, _ = result
        assert len(X) == len(y)

    def test_preprocessors_has_required_keys(self, result):
        _, _, preps = result
        for key in ["feature_cols", "encoders", "scaler", "num_cols", "cat_cols"]:
            assert key in preps, f"Missing key: {key}"

    def test_encoders_cover_categoricals(self, result):
        _, _, preps = result
        for col in preps["cat_cols"]:
            assert col in preps["encoders"]


# ── Preprocessing for prediction ───────────────────────────────────────────────


class TestPreprocessForPrediction:
    @pytest.fixture
    def preps(self, train_df):
        _, _, preps = preprocess_for_training(train_df)
        return preps

    def test_output_shape_matches_input(self, train_df, preps):
        # Use a subset for speed
        sample = train_df.drop(columns=[TARGET_COL]).head(50)
        X = preprocess_for_prediction(sample, preps)
        assert len(X) == 50
        for col in preps["feature_cols"]:
            assert col in X.columns

    def test_drops_id_columns(self, train_df, preps):
        sample = train_df.head(10)
        X = preprocess_for_prediction(sample, preps)
        for col in DROP_COLS:
            assert col not in X.columns

    def test_no_object_columns(self, train_df, preps):
        sample = train_df.drop(columns=[TARGET_COL]).head(50)
        X = preprocess_for_prediction(sample, preps)
        object_cols = X.select_dtypes(include=["object"]).columns
        assert len(object_cols) == 0

    def test_raises_on_missing_columns(self, preps):
        bad_df = pd.DataFrame({"age": [30, 40]})
        with pytest.raises(ValueError, match="missing"):
            preprocess_for_prediction(bad_df, preps)

    def test_handles_unseen_category(self, train_df, preps):
        """Unseen categories should map to -1 gracefully."""
        sample = train_df.drop(columns=[TARGET_COL]).head(5).copy()
        # Put an unseen value in a categorical column
        sample["job"] = "___UNKNOWN_JOB___"
        X = preprocess_for_prediction(sample, preps)
        assert X["job"].iloc[0] == -1
