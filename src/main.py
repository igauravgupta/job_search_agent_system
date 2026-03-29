import json
from pathlib import Path
from core.models import Preferences
from core.dto import Storage

def _load_preferences(file_path: str) -> Preferences:
    raw = json.loads(Path(file_path).read_text(encoding="utf-8"))
    return Preferences.model_validate(raw)

def main() -> None:
    preferences = _load_preferences("data/input.json")
    storage = Storage("data/db.json")
    print(preferences)
    print(storage)


if __name__ == "__main__":
    main()