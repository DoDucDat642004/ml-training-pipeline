"""Runtime regression tests for MLProject input validation, logger directory fix, requirements hygiene, and zero-score rendering."""

import sys
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


class MLProjectRuntimeRegressionTests(unittest.TestCase):
    def test_setup_requirements_has_no_empty_or_duplicate_entries_or_unused_fastapi(self):
        import setup as ml_setup

        reqs = ml_setup.get_requirements(str(REPO_ROOT / "requirements.txt"))
        self.assertNotIn("", reqs)
        self.assertNotIn("-e .", reqs)
        self.assertNotIn("FastAPI", reqs)
        self.assertEqual(len(reqs), len(set(reqs)), f"Duplicate requirements found: {reqs}")

    def test_logger_creates_logs_directory_not_directory_named_dot_log(self):
        from src import logger as ml_logger

        log_path = Path(ml_logger.LOG_FILE_PATH)
        self.assertEqual(log_path.parent.name, "logs", f"Expected parent dir 'logs', got {log_path.parent}")
        self.assertFalse(log_path.is_dir(), "LOG_FILE_PATH must be a file path, not a directory")

    def test_flask_predict_rejects_invalid_inputs_with_400_and_renders_zero_score(self):
        import app as flask_app

        client = flask_app.app.test_client()

        # Invalid non-numeric score -> 400 instead of 500 ValueError
        bad_num = client.post("/predictdata", data={
            "gender": "female",
            "ethnicity": "group B",
            "parental_level_of_education": "bachelor's degree",
            "lunch": "standard",
            "test_preparation_course": "none",
            "reading_score": "not-a-number",
            "writing_score": "75",
        })
        self.assertEqual(bad_num.status_code, 400)

        # Out-of-range score (>100) -> 400
        out_of_range = client.post("/predictdata", data={
            "gender": "female",
            "ethnicity": "group B",
            "parental_level_of_education": "bachelor's degree",
            "lunch": "standard",
            "test_preparation_course": "none",
            "reading_score": "150",
            "writing_score": "75",
        })
        self.assertEqual(out_of_range.status_code, 400)

        # Predicted 0.0 score must still render in template ({% if results is not none %})
        with mock.patch("app.PredictPipeline.predict", return_value=[0.0]):
            ok_zero = client.post("/predictdata", data={
                "gender": "female",
                "ethnicity": "group B",
                "parental_level_of_education": "bachelor's degree",
                "lunch": "standard",
                "test_preparation_course": "none",
                "reading_score": "0",
                "writing_score": "0",
            })
            self.assertEqual(ok_zero.status_code, 200)
            self.assertIn(b"Predicted Score:", ok_zero.data)
