import json
from pathlib import Path
from core.config import AppConfig
from core.dto import Storage
from core.models import Preferences
from helpers.logger import log_message
from pipeline import run_pipeline

def _load_preferences(file_path: str) -> Preferences:
    raw = json.loads(Path(file_path).read_text(encoding="utf-8"))
    return Preferences.model_validate(raw)

def main() -> None:
    config = AppConfig.load()
    if not config.litellm_api_key:
        raise ValueError("Missing LITELLM_API_KEY in environment or .env file")
    preferences = _load_preferences("data/input.json")
    storage = Storage("data/db.json")
    state = run_pipeline("data/resume.pdf", preferences, storage)
    for job in state.jobs:
        log_message(Path(__file__).name, "main", json.dumps(job.model_dump(), ensure_ascii=True))


if __name__ == "__main__":
    main()