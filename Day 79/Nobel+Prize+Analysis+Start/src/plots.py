"""Chart builders, one per notebook chart.

Plotly functions return a ``plotly.graph_objects.Figure``; Matplotlib and
Seaborn functions return a ``matplotlib.figure.Figure``. Saving is left to
the caller (see ``src.pipeline``).
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import seaborn as sns

SCALE = "Viridis"


# --- Plotly charts -------------------------------------------------------


def gender_donut(by_sex: pd.DataFrame):
    fig = px.pie(
        by_sex,
        names="sex",
        values="prizes",
        title="Percentage of Male vs. Female Winners",
        hole=0.4,
    )
    fig.update_traces(textposition="inside", textfont_size=15, textinfo="percent")
    return fig


def category_bar(by_category: pd.DataFrame):
    fig = px.bar(
        by_category,
        x="category",
        y="prizes",
        color="prizes",
        color_continuous_scale="Aggrnyl",
        title="Number of Prizes Awarded per Category",
    )
    fig.update_layout(coloraxis_showscale=False)
    return fig


def category_sex_bar(by_category_sex: pd.DataFrame):
    return px.bar(
        by_category_sex,
        x="category",
        y="prizes",
        color="sex",
        title="Number of Prizes Awarded per Category Split by Sex",
    )


def _horizontal_bar(
    data: pd.DataFrame,
    label_col: str,
    value_col: str,
    title: str,
    y_title: str,
    scale: str = SCALE,
):
    fig = px.bar(
        data,
        x=value_col,
        y=label_col,
        orientation="h",
        color=value_col,
        color_continuous_scale=scale,
        title=title,
    )
    fig.update_layout(
        xaxis_title="Number of Prizes",
        yaxis_title=y_title,
        yaxis=dict(autorange="reversed"),
    )
    return fig


def top_countries_bar(top: pd.DataFrame):
    return _horizontal_bar(
        top, "birth_country_current", "prize", "Top 20 Countries by Nobel Prizes", "Country"
    )


def world_map(by_iso: pd.DataFrame):
    return px.choropleth(
        by_iso,
        locations="ISO",
        color="prize",
        hover_name="ISO",
        color_continuous_scale="matter",
        title="Number of Nobel Prizes Won by Country",
        labels={"prize": "Number of Prizes"},
    )


def country_category_bar(by_country_category: pd.DataFrame):
    order = by_country_category.drop_duplicates("birth_country_current")[
        "birth_country_current"
    ].tolist()
    fig = px.bar(
        by_country_category,
        x="prize",
        y="birth_country_current",
        color="category",
        orientation="h",
        title="Nobel Prizes by Country and Category",
        category_orders={"birth_country_current": order},
        labels={"prize": "Number of Prizes", "birth_country_current": "Country"},
    )
    fig.update_layout(height=1800, width=1000)
    return fig


def cumulative_country_line(cumulative: pd.DataFrame):
    fig = px.line(
        cumulative,
        x="year",
        y="prize",
        color="birth_country_current",
        hover_name="birth_country_current",
        title="Cumulative Nobel Prizes by Country",
    )
    fig.update_layout(xaxis_title="Year", yaxis_title="Number of Prizes")
    return fig


def top_organizations_bar(top: pd.DataFrame):
    return _horizontal_bar(
        top, "organization_name", "prize", "Top 20 Research Organisations", "Organisation"
    )


def top_org_cities_bar(top: pd.DataFrame):
    return _horizontal_bar(
        top, "organization_city", "prize", "Top 20 Cities for Discoveries", "City"
    )


def top_birth_cities_bar(top: pd.DataFrame):
    return _horizontal_bar(
        top, "birth_city", "prize", "Top 20 Birth Cities of Nobel Laureates", "City", "Plasma"
    )


def discoveries_sunburst(country_city_org: pd.DataFrame):
    return px.sunburst(
        country_city_org,
        path=["organization_country", "organization_city", "organization_name"],
        values="prize",
        title="Where do Discoveries Take Place?",
    )


# --- Matplotlib / Seaborn charts -----------------------------------------


def _year_axis(ax):
    ax.set_xlim(1900, 2020)
    ax.set_xticks(np.arange(1900, 2021, step=5))
    ax.tick_params(axis="x", labelrotation=45, labelsize=14)
    ax.tick_params(axis="y", labelsize=14)


def prizes_per_year_chart(yearly: pd.DataFrame):
    """Scatter of prizes per year with the 5-year rolling average."""
    fig, ax = plt.subplots(figsize=(16, 8), dpi=200)
    ax.set_title("Number of Nobel Prizes Awarded per Year", fontsize=18)
    ax.scatter(yearly["year"], yearly["prizes"], c="dodgerblue", alpha=0.7, s=100)
    ax.plot(yearly["year"], yearly["prizes_rolling_avg"], c="crimson", linewidth=3)
    _year_axis(ax)
    return fig


def prizes_vs_share_chart(yearly: pd.DataFrame):
    """Prizes per year against the (inverted) rolling average prize share."""
    fig, ax1 = plt.subplots(figsize=(16, 8), dpi=200)
    ax1.set_title("Number of Nobel Prizes Awarded per Year", fontsize=18)
    ax1.scatter(yearly["year"], yearly["prizes"], c="dodgerblue", alpha=0.7, s=100)
    ax1.plot(yearly["year"], yearly["prizes_rolling_avg"], c="crimson", linewidth=3)
    _year_axis(ax1)

    ax2 = ax1.twinx()
    ax2.plot(yearly["year"], yearly["share_rolling_avg"], c="grey", linewidth=3)
    ax2.invert_yaxis()
    ax2.tick_params(axis="y", labelsize=14)
    return fig


def age_histogram(df: pd.DataFrame, bins: int = 30):
    fig, ax = plt.subplots(figsize=(8, 4), dpi=200)
    sns.histplot(data=df, x="winning_age", bins=bins, kde=True, ax=ax)
    ax.set(xlabel="Age", ylabel="Count", title="Distribution of Age for Nobel Prize Winners")
    return fig


def age_over_time(df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(8, 4), dpi=200)
    with sns.axes_style("whitegrid"):
        sns.regplot(
            data=df,
            x="year",
            y="winning_age",
            lowess=True,
            scatter_kws={"alpha": 0.4},
            line_kws={"color": "black"},
            ax=ax,
        )
    ax.set(xlabel="Year", ylabel="Age", title="Winning Age over Time")
    return fig


def age_by_category_box(df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(8, 4), dpi=200)
    with sns.axes_style("whitegrid"):
        sns.boxplot(data=df, x="category", y="winning_age", hue="category", ax=ax)
    ax.set(xlabel="Category", ylabel="Age", title="Winning Age by Category")
    return fig
