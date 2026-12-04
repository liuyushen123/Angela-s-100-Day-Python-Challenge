"""Aggregations behind each section of the notebook.

Every function takes the cleaned DataFrame from ``src.data.clean`` and
returns a tidy DataFrame (or a dict of facts) without modifying its input.
Counts are of laureate rows, so a prize shared by three people counts 3.
"""

import pandas as pd

from src.config import ROLLING_WINDOW, TOP_N


# --- Data exploration (notebook section 2) -------------------------------


def missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """Number of NaN values per column, largest first."""
    counts = df.isna().sum().sort_values(ascending=False)
    return counts.rename_axis("column").reset_index(name="missing")


# --- Laureates (sections 3-7) --------------------------------------------


def prizes_by_sex(df: pd.DataFrame) -> pd.DataFrame:
    counts = df["sex"].value_counts()
    out = counts.rename_axis("sex").reset_index(name="prizes")
    out["pct"] = out["prizes"] / out["prizes"].sum() * 100
    return out


def first_women(df: pd.DataFrame, n: int = 3) -> pd.DataFrame:
    women = df[df["sex"] == "Female"].sort_values("year")
    return women.head(n)[["year", "category", "full_name", "birth_country", "motivation"]]


def repeat_winners(df: pd.DataFrame) -> pd.DataFrame:
    repeats = df[df.duplicated(subset=["full_name"], keep=False)]
    return repeats.sort_values(["full_name", "year"])[["full_name", "year", "category"]]


def prizes_by_category(df: pd.DataFrame) -> pd.DataFrame:
    counts = df["category"].value_counts()
    return counts.rename_axis("category").reset_index(name="prizes")


def first_economics_prizes(df: pd.DataFrame) -> pd.DataFrame:
    econ = df[df["category"] == "Economics"]
    first_year = econ["year"].min()
    return econ[econ["year"] == first_year][["year", "full_name", "birth_country"]]


def prizes_by_category_and_sex(df: pd.DataFrame) -> pd.DataFrame:
    out = df.groupby(["category", "sex"]).size().reset_index(name="prizes")
    return out.sort_values("prizes", ascending=False)


# --- Trends over time (sections 8-9) -------------------------------------


def prizes_per_year(df: pd.DataFrame, window: int = ROLLING_WINDOW) -> pd.DataFrame:
    """Prizes and average prize share per year, with rolling averages."""
    yearly = df.groupby("year").agg(
        prizes=("prize", "count"),
        avg_share=("share_pct", "mean"),
    )
    yearly["prizes_rolling_avg"] = yearly["prizes"].rolling(window).mean()
    yearly["share_rolling_avg"] = yearly["avg_share"].rolling(window).mean()
    return yearly.reset_index()


# --- Countries (sections 10-13) ------------------------------------------


def top_countries(df: pd.DataFrame, n: int = TOP_N) -> pd.DataFrame:
    """Top countries by prizes, using the laureate's present-day birth country."""
    counts = df.groupby("birth_country_current")["prize"].count().nlargest(n)
    return counts.reset_index()


def prizes_by_iso(df: pd.DataFrame) -> pd.DataFrame:
    """Prizes per ISO country code (used by the choropleth map)."""
    counts = df.groupby("ISO", as_index=False).agg(prize=("prize", "count"))
    return counts.sort_values("prize", ascending=False)


def prizes_by_country_and_category(df: pd.DataFrame) -> pd.DataFrame:
    out = df.groupby(["birth_country_current", "category"], as_index=False).agg(
        prize=("prize", "count")
    )
    out["country_total"] = out.groupby("birth_country_current")["prize"].transform("sum")
    return out.sort_values(["country_total", "prize"], ascending=False)


def cumulative_prizes_by_country(df: pd.DataFrame) -> pd.DataFrame:
    per_year = (
        df.groupby(["birth_country_current", "year"], as_index=False)
        .agg(prize=("prize", "count"))
        .sort_values("year")
    )
    per_year["prize"] = per_year.groupby("birth_country_current")["prize"].cumsum()
    return per_year


# --- Organisations and cities (sections 14-17) ---------------------------


def _top_counts(df: pd.DataFrame, column: str, n: int = TOP_N) -> pd.DataFrame:
    return df.groupby(column)["prize"].count().nlargest(n).reset_index()


def top_organizations(df: pd.DataFrame, n: int = TOP_N) -> pd.DataFrame:
    return _top_counts(df, "organization_name", n)


def top_organization_cities(df: pd.DataFrame, n: int = TOP_N) -> pd.DataFrame:
    return _top_counts(df, "organization_city", n)


def top_birth_cities(df: pd.DataFrame, n: int = TOP_N) -> pd.DataFrame:
    return _top_counts(df, "birth_city", n)


def prizes_by_country_city_org(df: pd.DataFrame) -> pd.DataFrame:
    cols = ["organization_country", "organization_city", "organization_name"]
    out = df.groupby(cols, as_index=False)["prize"].count()
    return out.sort_values("prize", ascending=False)


# --- Laureate age (section 18) -------------------------------------------


def age_by_category(df: pd.DataFrame) -> pd.DataFrame:
    stats = df.groupby("category")["winning_age"].describe()
    return stats.sort_values("mean", ascending=False).reset_index()


def _winner_facts(row: pd.Series) -> dict:
    return {
        "name": row["full_name"],
        "age": int(row["winning_age"]),
        "category": row["category"],
        "year": int(row["year"]),
    }


# --- Headline facts --------------------------------------------------------


def summary(df: pd.DataFrame) -> dict:
    """Key answers from the notebook's challenges, as plain Python values."""
    by_sex = prizes_by_sex(df).set_index("sex")["pct"]
    by_category = prizes_by_category(df)
    ages = df["winning_age"].dropna()

    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "first_year": int(df["year"].min()),
        "last_year": int(df["year"].max()),
        "duplicate_rows": int(df.duplicated().sum()),
        "pct_female": round(float(by_sex.get("Female", 0.0)), 2),
        "repeat_winners": sorted(repeat_winners(df)["full_name"].unique().tolist()),
        "category_count": int(df["category"].nunique()),
        "most_prizes_category": by_category.iloc[0]["category"],
        "fewest_prizes_category": by_category.iloc[-1]["category"],
        "first_economics_year": int(first_economics_prizes(df)["year"].iloc[0]),
        "first_economics_winners": first_economics_prizes(df)["full_name"].tolist(),
        "oldest_winner": _winner_facts(df.loc[df["winning_age"].idxmax()]),
        "youngest_winner": _winner_facts(df.loc[df["winning_age"].idxmin()]),
        "mean_winning_age": round(float(ages.mean()), 1),
        "winning_age_75th_percentile": float(ages.quantile(0.75)),
    }
