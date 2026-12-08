"""Project paths and analysis settings."""

from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_DIR = PROJECT_ROOT / "data" / "raw"
YEARLY_DATA = RAW_DIR / "annual_deaths_by_clinic.csv"
MONTHLY_DATA = RAW_DIR / "monthly_deaths.csv"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
FIGURES_DIR = PROJECT_ROOT / "outputs" / "figures"

HANDWASHING_START = pd.Timestamp("1847-06-01")  # chlorine handwashing made mandatory
ROLLING_WINDOW = 6  # months, for the moving average death rate
SIGNIFICANCE_LEVEL = 0.01  # t-test threshold (99% confidence)
