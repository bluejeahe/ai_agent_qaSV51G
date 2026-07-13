import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[1]
APP_DIR = BASE_DIR / "app"
QUALITY_DIR = BASE_DIR / "quality"
DATA_DIR = QUALITY_DIR
REPORT_DIR = QUALITY_DIR / "reports"
DOCS_DIR = BASE_DIR / "docs"

load_dotenv(BASE_DIR / ".env")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
USE_OPENAI = os.getenv("USE_OPENAI", "false").lower() == "true"
APP_VERSION = os.getenv("APP_VERSION", "2.0.0")


def ensure_directories() -> None:
    for path in [QUALITY_DIR, REPORT_DIR, DOCS_DIR]:
        path.mkdir(parents=True, exist_ok=True)
