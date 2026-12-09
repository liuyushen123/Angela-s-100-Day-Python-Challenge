"""Load the Boston dataset and split it into features and targets."""

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from src.config import RANDOM_STATE, RAW_DATA, TARGET, TEST_SIZE


def load_raw(path: Path = RAW_DATA) -> pd.DataFrame:
    """Read the CSV; its first column is just the row number, used as the index."""
    return pd.read_csv(path, index_col=0)


def features_and_target(df: pd.DataFrame, log: bool = False) -> tuple[pd.DataFrame, pd.Series]:
    """Return ``(features, target)``. With ``log=True`` the target is log(PRICE).

    The log target is a separate Series, never a column of ``df``, so it can't
    leak into the features.
    """
    features = df.drop(TARGET, axis=1)
    target = np.log(df[TARGET]) if log else df[TARGET]
    return features, target


def split(df: pd.DataFrame, log: bool = False):
    """80/20 train/test split with the course's random state.

    Returns ``X_train, X_test, y_train, y_test``.
    """
    features, target = features_and_target(df, log=log)
    return train_test_split(features, target, test_size=TEST_SIZE, random_state=RANDOM_STATE)
