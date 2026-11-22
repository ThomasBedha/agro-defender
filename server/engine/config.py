"""Load game config from JSON. Data-derived params + design assumptions."""
import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_config(path=None):
    path = path or DATA_DIR / "config.json"
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
