"""Exploration, model fitting, and valuation behind each notebook section.

Functions take the raw DataFrame from ``src.data.load_raw`` (or fitted
models) and return tidy DataFrames or dicts without modifying their input.
Prices are in $000s unless a key says otherwise.
"""

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

from src.config import (
    CUSTOM_LSTAT_QUANTILE,
    CUSTOM_NOX_QUANTILE,
    CUSTOM_PROPERTY,
    TARGET,
)
from src.data import split


# --- Exploration ------------------------------------------------------------


def overview(df: pd.DataFrame) -> dict:
    return {
        "rows": int(df.shape[0]),
        "features": int(df.shape[1] - 1),
        "nan_values": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "avg_ptratio": round(float(df["PTRATIO"].mean()), 2),
        "avg_price_dollars": round(float(df[TARGET].mean() * 1000), 2),
        "min_rooms": round(float(df["RM"].min()), 2),
        "max_rooms": round(float(df["RM"].max()), 2),
        "areas_next_to_river": int(df["CHAS"].sum()),
        "price_skew": round(float(df[TARGET].skew()), 3),
        "log_price_skew": round(float(np.log(df[TARGET]).skew()), 3),
        "areas_at_price_cap": int((df[TARGET] == df[TARGET].max()).sum()),
        "price_cap_dollars": int(df[TARGET].max() * 1000),
        "areas_rad_24": int((df["RAD"] == 24).sum()),
        "areas_rad_24_and_indus_18_1": int(((df["RAD"] == 24) & (df["INDUS"] == 18.1)).sum()),
    }


def river_access(df: pd.DataFrame) -> pd.DataFrame:
    counts = df["CHAS"].value_counts().sort_index()
    out = pd.DataFrame({"next_to_river": ["No", "Yes"], "areas": counts.values})
    out["pct"] = out["areas"] / out["areas"].sum() * 100
    return out


def rad_counts(df: pd.DataFrame) -> pd.DataFrame:
    return df["RAD"].value_counts().sort_index().rename_axis("RAD").reset_index(name="areas")


def price_correlations(df: pd.DataFrame) -> pd.DataFrame:
    """Correlation of every feature with PRICE, strongest first."""
    corr = df.corr()[TARGET].drop(TARGET)
    out = corr.rename("correlation").rename_axis("feature").reset_index()
    return out.reindex(out["correlation"].abs().sort_values(ascending=False).index)


# --- Models -----------------------------------------------------------------


def fit_model(df: pd.DataFrame, log: bool = False) -> dict:
    """Split, fit a linear regression, and collect its training residuals."""
    X_train, X_test, y_train, y_test = split(df, log=log)
    model = LinearRegression().fit(X_train, y_train)
    predicted = model.predict(X_train)
    return {
        "model": model,
        "X_train": X_train,
        "X_test": X_test,
        "y_train": y_train,
        "y_test": y_test,
        "predicted": pd.Series(predicted, index=y_train.index),
        "residuals": y_train - predicted,
    }


def evaluate(fit: dict) -> dict:
    model, residuals = fit["model"], fit["residuals"]
    return {
        "train_r2": round(float(model.score(fit["X_train"], fit["y_train"])), 3),
        "test_r2": round(float(model.score(fit["X_test"], fit["y_test"])), 3),
        "residual_mean": round(float(residuals.mean()), 2),
        "residual_skew": round(float(residuals.skew()), 2),
    }


def coefficients(original: dict, log: dict) -> pd.DataFrame:
    """Coefficients of both models side by side."""
    return pd.DataFrame(
        {
            "original": original["model"].coef_,
            "log": log["model"].coef_,
        },
        index=original["X_train"].columns,
    ).rename_axis("feature").reset_index()


def model_comparison(original: dict, log: dict) -> pd.DataFrame:
    rows = [{"model": "Original prices", **evaluate(original)}, {"model": "Log prices", **evaluate(log)}]
    return pd.DataFrame(rows)


# --- Valuation --------------------------------------------------------------


def average_property(df: pd.DataFrame) -> pd.DataFrame:
    """A one-row DataFrame holding the mean of every feature."""
    features = df.drop(TARGET, axis=1)
    return features.mean().to_frame().T


def custom_property(df: pd.DataFrame) -> pd.DataFrame:
    """The notebook's custom property: averages plus the overrides in config."""
    stats = average_property(df)
    for column, value in CUSTOM_PROPERTY.items():
        stats[column] = value
    stats["NOX"] = df["NOX"].quantile(CUSTOM_NOX_QUANTILE)
    stats["LSTAT"] = df["LSTAT"].quantile(CUSTOM_LSTAT_QUANTILE)
    return stats


def valuation(property_stats: pd.DataFrame, original: dict, log: dict) -> dict:
    original_est = original["model"].predict(property_stats)[0]
    log_est = log["model"].predict(property_stats)[0]
    return {
        "original_model_dollars": round(float(original_est * 1000), 2),
        "log_model_log_price": round(float(log_est), 3),
        "log_model_dollars": round(float(np.exp(log_est) * 1000), 2),
    }


# --- Headline facts -----------------------------------------------------------


def summary(df: pd.DataFrame, original: dict, log: dict) -> dict:
    corr = price_correlations(df).set_index("feature")["correlation"]
    return {
        **overview(df),
        "strongest_positive_feature": corr.idxmax(),
        "strongest_negative_feature": corr.idxmin(),
        "extra_room_premium_dollars": round(
            float(original["model"].coef_[list(original["X_train"].columns).index("RM")] * 1000), 2
        ),
        "original_model": evaluate(original),
        "log_model": evaluate(log),
        "average_property": valuation(average_property(df), original, log),
        "custom_property": valuation(custom_property(df), original, log),
    }
