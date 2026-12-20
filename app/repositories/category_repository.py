import json
from pathlib import Path


DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "categories.json"


def load_categories() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def save_categories(categories) -> None:
    text = json.dumps(categories, indent=2, ensure_ascii=False)
    DATA_FILE.write_text(text, encoding="utf-8")
