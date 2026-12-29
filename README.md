# Student Performance ML Pipeline (`MLProject` / `ml-training-pipeline`)

Modular machine learning pipeline and **Flask** web service predicting student mathematics scores from demographic, preparation, and reading/writing exam features using **scikit-learn** preprocessing and model selection (`GridSearchCV` across Random Forest, Gradient Boosting, Linear/Ridge/Lasso, Decision Tree, XGBoost, and CatBoost).

## Project Structure

- `src/components/` — Modular training pipeline:
  - `data_ingestion.py` — Train/test split and raw snapshot persistence into `artifacts/`.
  - `data_transformation.py` — Median imputation + `StandardScaler` for numeric scores and mode imputation + `OneHotEncoder` for categorical attributes (`preprocessor.pkl`).
  - `model_trainer.py` — Multi-estimator `GridSearchCV` hyperparameter search selecting the highest held-out $R^2$ regressor (`model.pkl`).
- `src/pipeline/predict_pipeline.py` — `CustomData` schema validator, `parse_score` (`0..100` finite bounds check), `ALLOWED_CATEGORIES` whitelist, and `PredictPipeline` with `mtime`-keyed `@lru_cache` artifact loading so predictions avoid per-request disk deserialization.
- `src/logger.py` & `src/exception.py` — Timestamped file logging under `logs/` and chained `CustomException` tracebacks.
- `app.py` & `template/` — Flask web UI (`GET /`, `GET|POST /predictdata`) returning HTTP `400` with clear validation messages on out-of-range scores or invalid categories, and env-driven `HOST` (`127.0.0.1`), `PORT` (`5000`), and `FLASK_DEBUG` (`0` by default).

## Input Feature Contract (`POST /predictdata`)

| Form Field | Type / Allowed Values |
| --- | --- |
| `gender` | `male`, `female` |
| `ethnicity` (`race_ethnicity`) | `group A`, `group B`, `group C`, `group D`, `group E` |
| `parental_level_of_education` | `associate's degree`, `bachelor's degree`, `high school`, `master's degree`, `some college`, `some high school` |
| `lunch` | `standard`, `free/reduced` |
| `test_preparation_course` | `none`, `completed` |
| `reading_score` | Finite number in `0.0 .. 100.0` |
| `writing_score` | Finite number in `0.0 .. 100.0` |

## Setup, Verification & Local Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

# Run the 6-test suite (score mapping, GridSearchCV evaluation loop, HTTP 400 validation, cache & logger)
pytest -q

# Launch the Flask prediction UI on http://127.0.0.1:5000
python3 app.py
```

Continuous integration runs across all **6/6** tests in [`.github/workflows/ci.yml`](.github/workflows/ci.yml).
