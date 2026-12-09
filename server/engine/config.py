"""Load game config from JSON and merge one level on top of it."""
import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_config(path=None):
    path = path or DATA_DIR / "config.json"
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def apply_level(cfg, index):
    """Mengambil konfigurasi sesuai level."""

    level = cfg["levels"][index]
    merged = dict(cfg)
    merged["waves"] = level["waves"]
    merged["start_gold"] = level["start_gold"]
    merged["field_hp"] = level["field_hp"]
    merged["weather_factor"] = level["weather_factor"]
    merged["level_index"] = index
    merged["level_name"] = level["name"]
    merged["new_pests"] = level["new_pests"]
    merged["hint"] = level.get("hint", "")
    # Mengambil jalur khusus level.
    merged["path_cells"] = level.get(
        "path_cells",
        cfg.get("path_cells")
    )

    return merged

