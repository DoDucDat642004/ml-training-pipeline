from functools import lru_cache
import math
import os
import sys
from pathlib import Path

import pandas as pd

from src.exception import CustomException
from src.utils import load_object

REPO_ROOT = Path(__file__).resolve().parents[2]

ALLOWED_CATEGORIES = {
    "gender": {"male", "female"},
    "race_ethnicity": {"group A", "group B", "group C", "group D", "group E"},
    "parental_level_of_education": {
        "associate's degree",
        "bachelor's degree",
        "high school",
        "master's degree",
        "some college",
        "some high school",
    },
    "lunch": {"free/reduced", "standard"},
    "test_preparation_course": {"none", "completed"},
}


@lru_cache(maxsize=4)
def _load_cached_artifacts(model_path: str, model_mtime: float, preprocessor_path: str, preprocessor_mtime: float):
    del model_mtime, preprocessor_mtime
    model = load_object(file_path=model_path)
    preprocessor = load_object(file_path=preprocessor_path)
    return model, preprocessor


def parse_score(raw_value: str | float | None, field_name: str) -> float:
    if raw_value is None or (isinstance(raw_value, str) and not raw_value.strip()):
        raise ValueError(f"{field_name} is required.")
    try:
        value = float(raw_value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field_name} must be a valid number between 0 and 100.") from exc
    if not math.isfinite(value) or value < 0.0 or value > 100.0:
        raise ValueError(f"{field_name} must be between 0 and 100.")
    return value


class PredictPipeline:
    def __init__(self, artifacts_dir: str | Path | None = None):
        self.artifacts_dir = Path(artifacts_dir) if artifacts_dir is not None else REPO_ROOT / "artifacts"

    def predict(self, features):
        try:
            model_path = self.artifacts_dir / "model.pkl"
            preprocessor_path = self.artifacts_dir / "preprocessor.pkl"
            if not model_path.exists():
                model_path = Path(os.path.join("artifacts", "model.pkl"))
            if not preprocessor_path.exists():
                preprocessor_path = Path(os.path.join("artifacts", "preprocessor.pkl"))

            model, preprocessor = _load_cached_artifacts(
                str(model_path),
                model_path.stat().st_mtime,
                str(preprocessor_path),
                preprocessor_path.stat().st_mtime,
            )
            data_scaled = preprocessor.transform(features)
            return model.predict(data_scaled)
        except Exception as e:
            raise CustomException(e, sys) from e


class CustomData:
    def __init__(
        self,
        gender: str,
        race_ethnicity: str,
        parental_level_of_education: str,
        lunch: str,
        test_preparation_course: str,
        reading_score: float,
        writing_score: float,
    ):
        self.gender = gender
        self.race_ethnicity = race_ethnicity
        self.parental_level_of_education = parental_level_of_education
        self.lunch = lunch
        self.test_preparation_course = test_preparation_course
        self.reading_score = parse_score(reading_score, "reading_score")
        self.writing_score = parse_score(writing_score, "writing_score")
        self._validate_categories()

    def _validate_categories(self) -> None:
        values = {
            "gender": self.gender,
            "race_ethnicity": self.race_ethnicity,
            "parental_level_of_education": self.parental_level_of_education,
            "lunch": self.lunch,
            "test_preparation_course": self.test_preparation_course,
        }
        for field_name, val in values.items():
            if not isinstance(val, str) or val not in ALLOWED_CATEGORIES[field_name]:
                raise ValueError(f"Invalid value for {field_name}.")

    def get_data_as_data_frame(self):
        try:
            custom_data_input_dict = {
                "gender": [self.gender],
                "race_ethnicity": [self.race_ethnicity],
                "parental_level_of_education": [self.parental_level_of_education],
                "lunch": [self.lunch],
                "test_preparation_course": [self.test_preparation_course],
                "reading_score": [self.reading_score],
                "writing_score": [self.writing_score],
            }
            return pd.DataFrame(custom_data_input_dict)
        except Exception as e:
            raise CustomException(e, sys) from e
