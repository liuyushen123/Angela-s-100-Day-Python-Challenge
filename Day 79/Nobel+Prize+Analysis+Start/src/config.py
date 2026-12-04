"""Project paths and analysis settings."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_DATA = PROJECT_ROOT / "data" / "raw" / "nobel_prize_data.csv"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
FIGURES_DIR = PROJECT_ROOT / "outputs" / "figures"

ROLLING_WINDOW = 5  # years, for moving averages
TOP_N = 20  # size of the "top" rankings
