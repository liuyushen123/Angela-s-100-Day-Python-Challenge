"""Aggregations and statistics behind each section of the notebook.

Every function takes the cleaned DataFrames from ``src.data`` and returns a
tidy DataFrame (or a dict of facts) without modifying its input.
Death rates are percentages (deaths per 100 births).
"""

import pandas as pd
from scipy import stats

from src.config import HANDWASHING_START, ROLLING_WINDOW, SIGNIFICANCE_LEVEL


# --- Preliminary exploration ----------------------------------------------


def overview(df_yearly: pd.DataFrame, df_monthly: pd.DataFrame) -> dict:
    """Shape, coverage, data quality, and monthly averages of both datasets."""
    return {
        "yearly_rows": int(len(df_yearly)),
        "monthly_rows": int(len(df_monthly)),
        "years": sorted(df_yearly["year"].unique().tolist()),
        "monthly_first": df_monthly["date"].min().strftime("%Y-%m"),
        "monthly_last": df_monthly["date"].max().strftime("%Y-%m"),
        "nan_values": int(df_yearly.isna().sum().sum() + df_monthly.isna().sum().sum()),
        "duplicate_rows": int(df_yearly.duplicated().sum() + df_monthly.duplicated().sum()),
        "avg_monthly_births": round(float(df_monthly["births"].mean()), 1),
        "avg_monthly_deaths": round(float(df_monthly["deaths"].mean()), 1),
    }


def overall_death_rate(df_yearly: pd.DataFrame) -> float:
    """Share of women giving birth at the hospital who died, 1841-1846."""
    return df_yearly["deaths"].sum() / df_yearly["births"].sum() * 100


# --- Yearly data split by clinic ------------------------------------------


def clinic_summary(df_yearly: pd.DataFrame) -> pd.DataFrame:
    """Totals, worst year, and overall death rate for each clinic."""
    out = df_yearly.groupby("clinic").agg(
        births=("births", "sum"),
        deaths=("deaths", "sum"),
        max_yearly_deaths=("deaths", "max"),
        min_yearly_deaths=("deaths", "min"),
        max_yearly_pct_deaths=("pct_deaths", "max"),
    )
    out["pct_deaths"] = out["deaths"] / out["births"] * 100
    return out.reset_index()


# --- The effect of handwashing --------------------------------------------


def split_by_handwashing(
    df_monthly: pd.DataFrame, start: pd.Timestamp = HANDWASHING_START
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return ``(before, after)`` subsets of the monthly data."""
    before = df_monthly[df_monthly["date"] < start]
    after = df_monthly[df_monthly["date"] >= start]
    return before, after


def rolling_death_rate(before: pd.DataFrame, window: int = ROLLING_WINDOW) -> pd.DataFrame:
    """Moving average of the monthly death rate before handwashing."""
    rolled = before.set_index("date")[["births", "deaths", "pct_deaths"]].rolling(window).mean()
    return rolled.dropna().reset_index()


def handwashing_stats(df_monthly: pd.DataFrame) -> pd.DataFrame:
    """Descriptive statistics of the monthly death rate, before vs. after."""
    stats_df = df_monthly.groupby("washing_hands")["pct_deaths"].describe()
    return stats_df.reset_index()


def handwashing_effect(df_monthly: pd.DataFrame) -> dict:
    """Average monthly death rate before/after handwashing plus a t-test."""
    before, after = split_by_handwashing(df_monthly)
    avg_before = before["pct_deaths"].mean()
    avg_after = after["pct_deaths"].mean()
    weighted_before = before["deaths"].sum() / before["births"].sum() * 100
    weighted_after = after["deaths"].sum() / after["births"].sum() * 100
    t_stat, p_value = stats.ttest_ind(a=before["pct_deaths"], b=after["pct_deaths"])

    return {
        "months_before": int(len(before)),
        "months_after": int(len(after)),
        "avg_monthly_pct_deaths_before": round(float(avg_before), 2),
        "avg_monthly_pct_deaths_after": round(float(avg_after), 2),
        "reduction_percentage_points": round(float(avg_before - avg_after), 2),
        "times_lower": round(float(avg_before / avg_after), 1),
        "total_pct_deaths_before": round(float(weighted_before), 2),
        "total_pct_deaths_after": round(float(weighted_after), 2),
        "t_statistic": round(float(t_stat), 3),
        "p_value": float(p_value),
        "significant_at_99pct": bool(p_value < SIGNIFICANCE_LEVEL),
    }


# --- Headline facts --------------------------------------------------------


def summary(df_yearly: pd.DataFrame, df_monthly: pd.DataFrame) -> dict:
    """Key answers from the notebook's challenges, as plain Python values."""
    clinics = clinic_summary(df_yearly).set_index("clinic")
    return {
        **overview(df_yearly, df_monthly),
        "overall_pct_deaths": round(float(overall_death_rate(df_yearly)), 2),
        "clinic_births": {k: int(v) for k, v in clinics["births"].items()},
        "clinic_max_yearly_deaths": {k: int(v) for k, v in clinics["max_yearly_deaths"].items()},
        "clinic_pct_deaths": {k: round(float(v), 2) for k, v in clinics["pct_deaths"].items()},
        "handwashing_start": HANDWASHING_START.strftime("%Y-%m-%d"),
        **handwashing_effect(df_monthly),
    }
