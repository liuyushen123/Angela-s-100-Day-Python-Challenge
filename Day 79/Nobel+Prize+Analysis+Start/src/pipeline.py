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


def save_tables(df) -> dict:
    """Write every processed table to data/processed/ and return them."""
    tables = {
        "nobel_prizes_clean": df,
        "missing_values": analysis.missing_values(df),
        "prizes_by_sex": analysis.prizes_by_sex(df),
        "first_women": analysis.first_women(df),
        "repeat_winners": analysis.repeat_winners(df),
        "prizes_by_category": analysis.prizes_by_category(df),
        "prizes_by_category_and_sex": analysis.prizes_by_category_and_sex(df),
        "prizes_per_year": analysis.prizes_per_year(df),
        "top20_countries": analysis.top_countries(df),
        "prizes_by_iso": analysis.prizes_by_iso(df),
        "prizes_by_country_and_category": analysis.prizes_by_country_and_category(df),
        "cumulative_prizes_by_country": analysis.cumulative_prizes_by_country(df),
        "top20_organizations": analysis.top_organizations(df),
        "top20_organization_cities": analysis.top_organization_cities(df),
        "top20_birth_cities": analysis.top_birth_cities(df),
        "prizes_by_country_city_org": analysis.prizes_by_country_city_org(df),
        "age_by_category": analysis.age_by_category(df),
    }
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(PROCESSED_DIR / f"{name}.csv", index=False)
    return tables


def save_figures(df, t: dict) -> list[str]:
    """Render every chart to outputs/figures/ and return the file names."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    interactive = {
        "gender_donut": plots.gender_donut(t["prizes_by_sex"]),
        "prizes_by_category": plots.category_bar(t["prizes_by_category"]),
        "prizes_by_category_and_sex": plots.category_sex_bar(t["prizes_by_category_and_sex"]),
        "top20_countries": plots.top_countries_bar(t["top20_countries"]),
        "world_map": plots.world_map(t["prizes_by_iso"]),
        "prizes_by_country_and_category": plots.country_category_bar(
            t["prizes_by_country_and_category"]
        ),
        "cumulative_prizes_by_country": plots.cumulative_country_line(
            t["cumulative_prizes_by_country"]
        ),
        "top20_organizations": plots.top_organizations_bar(t["top20_organizations"]),
        "top20_organization_cities": plots.top_org_cities_bar(t["top20_organization_cities"]),
        "top20_birth_cities": plots.top_birth_cities_bar(t["top20_birth_cities"]),
        "discoveries_sunburst": plots.discoveries_sunburst(t["prizes_by_country_city_org"]),
    }
    static = {
        "prizes_per_year": plots.prizes_per_year_chart(t["prizes_per_year"]),
        "prizes_vs_share": plots.prizes_vs_share_chart(t["prizes_per_year"]),
        "age_histogram": plots.age_histogram(df),
        "age_over_time": plots.age_over_time(df),
        "age_by_category": plots.age_by_category_box(df),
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
    df = load_clean()
    tables = save_tables(df)
    facts = analysis.summary(df)
    (PROCESSED_DIR / "summary.json").write_text(json.dumps(facts, indent=2, ensure_ascii=False))
    figures = save_figures(df, tables)

    print(f"Saved {len(tables)} tables + summary.json to {PROCESSED_DIR}")
    print(f"Saved {len(figures)} charts to {FIGURES_DIR}")
    print(json.dumps(facts, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
