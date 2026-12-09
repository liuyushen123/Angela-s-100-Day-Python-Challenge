"""Run the full analysis: fit both models, save tables, render charts.

Usage (from the project root):

    python -m src.pipeline
"""

import json

import matplotlib

matplotlib.use("Agg")  # render to files, no window needed

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from src import analysis, plots  # noqa: E402
from src.config import FIGURES_DIR, PROCESSED_DIR  # noqa: E402
from src.data import load_raw  # noqa: E402


def save_tables(df, original, log) -> dict:
    """Write every processed table to data/processed/ and return them."""
    tables = {
        "river_access": analysis.river_access(df),
        "rad_counts": analysis.rad_counts(df),
        "price_correlations": analysis.price_correlations(df),
        "coefficients": analysis.coefficients(original, log),
        "model_comparison": analysis.model_comparison(original, log),
        "average_property": analysis.average_property(df),
        "custom_property": analysis.custom_property(df),
    }
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(PROCESSED_DIR / f"{name}.csv", index=False)
    return tables


def save_figures(df, original, log, t: dict) -> list[str]:
    """Render every chart to outputs/figures/ and return the file names."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    interactive = {"river_access": plots.river_bar(t["river_access"])}
    static = {
        "price_distribution": plots.distribution(
            df["PRICE"], "Distribution of Home Prices in 1970s Boston", "Price (000s)"
        ),
        "log_price_distribution": plots.distribution(
            np.log(df["PRICE"]), "Distribution of Log Home Prices", "Log price"
        ),
        "rooms_distribution": plots.distribution(
            df["RM"], "Distribution of Rooms per Dwelling", "Average rooms per dwelling"
        ),
        "distance_distribution": plots.distribution(
            df["DIS"], "Distribution of Distances to Employment Centres", "Weighted distance", bins=50
        ),
        "highway_access_distribution": plots.distribution(
            df["RAD"], "Distribution of Accessibility to Radial Highways", "RAD index", bins=50
        ),
        "dis_vs_nox": plots.joint(df, "DIS", "NOX"),
        "indus_vs_nox": plots.joint(df, "INDUS", "NOX"),
        "lstat_vs_rm": plots.joint(df, "LSTAT", "RM"),
        "lstat_vs_price": plots.joint(df, "LSTAT", "PRICE"),
        "rm_vs_price": plots.joint(df, "RM", "PRICE"),
        "price_to_log_price": plots.log_mapping(df),
        "original_actual_vs_predicted": plots.actual_vs_predicted(original),
        "original_residuals_vs_predicted": plots.residuals_vs_predicted(original),
        "original_residual_distribution": plots.residual_distribution(original),
        "log_actual_vs_predicted": plots.actual_vs_predicted(log, log=True),
        "log_residuals_vs_predicted": plots.residuals_vs_predicted(log, log=True),
        "log_residual_distribution": plots.residual_distribution(log, log=True),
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
    df = load_raw()
    original = analysis.fit_model(df)
    log = analysis.fit_model(df, log=True)

    tables = save_tables(df, original, log)
    facts = analysis.summary(df, original, log)
    (PROCESSED_DIR / "summary.json").write_text(json.dumps(facts, indent=2, ensure_ascii=False))
    figures = save_figures(df, original, log, tables)

    print(f"Saved {len(tables)} tables + summary.json to {PROCESSED_DIR}")
    print(f"Saved {len(figures)} charts to {FIGURES_DIR}")
    print(json.dumps(facts, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
