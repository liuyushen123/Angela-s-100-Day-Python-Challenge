"""Run the full analysis: clean data, save processed tables, render charts.

Usage (from the project root):

    python -m src.pipeline
"""

import json

import matplotlib

matplotlib.use("Agg")  # render to files, no window needed

import matplotlib.pyplot as plt  # noqa: E402

from src import analysis, plots  # noqa: E402
from src.config import FIGURES_DIR, PROCESSED_DIR  # noqa: E402
from src.data import load_clean  # noqa: E402


def save_tables(df_yearly, df_monthly) -> dict:
    """Write every processed table to data/processed/ and return them."""
    before, after = analysis.split_by_handwashing(df_monthly)
    tables = {
        "yearly_deaths_clean": df_yearly,
        "monthly_deaths_clean": df_monthly,
        "clinic_summary": analysis.clinic_summary(df_yearly),
        "monthly_before_handwashing": before,
        "monthly_after_handwashing": after,
        "rolling_death_rate_before_handwashing": analysis.rolling_death_rate(before),
        "handwashing_stats": analysis.handwashing_stats(df_monthly),
    }
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(PROCESSED_DIR / f"{name}.csv", index=False)
    return tables


def save_figures(df_yearly, df_monthly, t: dict) -> list[str]:
    """Render every chart to outputs/figures/ and return the file names."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    before = t["monthly_before_handwashing"]
    after = t["monthly_after_handwashing"]

    interactive = {
        "yearly_births_by_clinic": plots.yearly_births(df_yearly),
        "yearly_deaths_by_clinic": plots.yearly_deaths(df_yearly),
        "yearly_pct_deaths_by_clinic": plots.yearly_pct_deaths(df_yearly),
        "handwashing_box": plots.handwashing_box(df_monthly),
        "handwashing_histogram": plots.handwashing_histogram(df_monthly),
    }
    static = {
        "monthly_births_deaths": plots.monthly_births_deaths(df_monthly),
        "monthly_death_rate": plots.monthly_death_rate(
            before, after, t["rolling_death_rate_before_handwashing"]
        ),
        "death_rate_kde": plots.death_rate_kde(before, after),
    }

    written = []
    for name, fig in interactive.items():
        fig.write_html(FIGURES_DIR / f"{name}.html", include_plotlyjs="cdn")
        written.append(f"{name}.html")
    for name, fig in static.items():
        fig.savefig(FIGURES_DIR / f"{name}.png", bbox_inches="tight")
        plt.close(fig)
        written.append(f"{name}.png")
    return written


def main() -> None:
    df_yearly, df_monthly = load_clean()
    tables = save_tables(df_yearly, df_monthly)
    facts = analysis.summary(df_yearly, df_monthly)
    (PROCESSED_DIR / "summary.json").write_text(json.dumps(facts, indent=2, ensure_ascii=False))
    figures = save_figures(df_yearly, df_monthly, tables)

    print(f"Saved {len(tables)} tables + summary.json to {PROCESSED_DIR}")
    print(f"Saved {len(figures)} charts to {FIGURES_DIR}")
    print(json.dumps(facts, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
