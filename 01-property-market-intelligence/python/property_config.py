"""Project paths and validated reporting defaults. No network access on import."""

from pathlib import Path
import tomllib

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW = DATA / "raw"
STAGING = DATA / "staging"
PROCESSED = DATA / "processed"
LOOKUPS = DATA / "lookups"
METADATA = DATA / "metadata"
SETTINGS = Path(__file__).with_name("settings.toml")
FACTORS = {"growth", "affordability", "activity", "stability", "momentum"}


def load_settings(path: Path = SETTINGS) -> dict:
    with path.open("rb") as source:
        config = tomllib.load(source)
    screening = config["screening"]
    if screening["default_strategy"] not in config["weights"]:
        raise ValueError("Unknown default strategy")
    if screening["warn_below_annual_sales"] <= 0:
        raise ValueError("Expected a positive annual sales threshold")
    for name, weights in config["weights"].items():
        if (set(weights) != FACTORS or sum(weights.values()) != 100
                or min(weights.values()) < 0):
            raise ValueError(f"Invalid weights for {name}")
    return config
