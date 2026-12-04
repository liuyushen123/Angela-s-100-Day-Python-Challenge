"""Load and clean the raw Nobel Prize dataset."""

from pathlib import Path

import pandas as pd

from src.config import RAW_DATA


def load_raw(path: Path = RAW_DATA) -> pd.DataFrame:
    """Read the raw CSV exactly as provided."""
    return pd.read_csv(path)


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Return a cleaned copy of the raw data.

    - ``birth_date`` becomes a datetime column (organisations stay NaT).
    - ``share_pct`` is the laureate's share of the prize as a float,
      e.g. "1/4" -> 0.25. The original ``prize_share`` text is kept.
    - ``winning_age`` is the laureate's age in the year of the award.
    """
    df = df.copy()
    df["birth_date"] = pd.to_datetime(df["birth_date"])

    parts = df["prize_share"].str.split("/", expand=True)
    df["share_pct"] = pd.to_numeric(parts[0]) / pd.to_numeric(parts[1])

    df["winning_age"] = df["year"] - df["birth_date"].dt.year
    return df


def load_clean(path: Path = RAW_DATA) -> pd.DataFrame:
    """Load the raw CSV and clean it in one step."""
    return clean(load_raw(path))
