"""Load and clean the raw Semmelweis datasets."""

from pathlib import Path

import numpy as np
import pandas as pd

from src.config import HANDWASHING_START, MONTHLY_DATA, YEARLY_DATA


def load_raw_yearly(path: Path = YEARLY_DATA) -> pd.DataFrame:
    """Read the annual births/deaths per clinic exactly as provided."""
    return pd.read_csv(path)


def load_raw_monthly(path: Path = MONTHLY_DATA) -> pd.DataFrame:
    """Read the monthly births/deaths, parsing ``date`` as a datetime."""
    return pd.read_csv(path, parse_dates=["date"])


def clean_yearly(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy with ``pct_deaths``: deaths per birth as a percentage."""
    df = df.copy()
    df["pct_deaths"] = df["deaths"] / df["births"] * 100
    return df


def clean_monthly(df: pd.DataFrame, start: pd.Timestamp = HANDWASHING_START) -> pd.DataFrame:
    """Return a copy with ``pct_deaths`` and a ``washing_hands`` Yes/No flag."""
    df = df.copy()
    df["pct_deaths"] = df["deaths"] / df["births"] * 100
    df["washing_hands"] = np.where(df["date"] < start, "No", "Yes")
    return df


def load_clean() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load and clean both datasets: returns ``(df_yearly, df_monthly)``."""
    return clean_yearly(load_raw_yearly()), clean_monthly(load_raw_monthly())
