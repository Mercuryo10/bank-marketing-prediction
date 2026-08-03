"""Smoke tests for app/main.py and page existence."""

from pathlib import Path


class TestMainExists:
    def test_main_py_exists(self):
        main = Path("app/main.py")
        assert main.exists()

    def test_analysis_page_exists(self):
        analysis = Path("app/pages/analysis.py")
        assert analysis.exists()

    def test_prediction_page_exists(self):
        prediction = Path("app/pages/prediction.py")
        assert prediction.exists()

    def test_main_can_be_imported(self):
        """Import main module without crashing."""
        import app.main  # noqa: F401


class TestPackagesInit:
    def test_app_init_exists(self):
        assert Path("app/__init__.py").exists()

    def test_pages_init_exists(self):
        assert Path("app/pages/__init__.py").exists()

    def test_models_init_exists(self):
        assert Path("app/models/__init__.py").exists()

    def test_utils_init_exists(self):
        assert Path("app/utils/__init__.py").exists()
