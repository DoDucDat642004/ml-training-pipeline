import logging
import os
from datetime import datetime
from pathlib import Path

LOG_FILE = f"{datetime.now().strftime('%m_%d_%Y_%H_%M_%S')}.log"
REPO_ROOT = Path(__file__).resolve().parents[1]
LOGS_DIR = Path(os.environ.get("MLPROJECT_LOG_DIR", str(REPO_ROOT / "logs")))
LOGS_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE_PATH = str(LOGS_DIR / LOG_FILE)

logging.basicConfig(
    filename=LOG_FILE_PATH,
    format="[ %(asctime)s ] %(lineno)d %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

if __name__ == "__main__":
    logging.info("Logging has started")
