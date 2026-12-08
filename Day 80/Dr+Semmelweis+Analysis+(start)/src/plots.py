"""Chart builders, one per notebook chart.

Plotly functions return a ``plotly.graph_objects.Figure``; Matplotlib and
Seaborn functions return a ``matplotlib.figure.Figure``. Saving is left to
the caller (see ``src.pipeline``).
"""

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import seaborn as sns


# --- Plotly charts -------------------------------------------------------


def yearly_line(df_yearly: pd.DataFrame, column: str, title: str, y_title: str):
    fig = px.line(df_yearly, x="year", y=column, color="clinic", title=title)
    fig.update_layout(xaxis_title="Year", yaxis_title=y_title)
    return fig


def yearly_births(df_yearly: pd.DataFrame):
    return yearly_line(df_yearly, "births", "Total Yearly Births by Clinic", "Births")


def yearly_deaths(df_yearly: pd.DataFrame):
    return yearly_line(df_yearly, "deaths", "Total Yearly Deaths by Clinic", "Deaths")


def yearly_pct_deaths(df_yearly: pd.DataFrame):
    return yearly_line(
        df_yearly, "pct_deaths", "Proportion of Yearly Deaths by Clinic", "Percentage of Deaths"
    )


def handwashing_box(df_monthly: pd.DataFrame):
    fig = px.box(
        df_monthly,
        x="washing_hands",
        y="pct_deaths",
        color="washing_hands",
        title="How Have the Stats Changed with Handwashing?",
    )
    fig.update_layout(xaxis_title="Washing Hands?", yaxis_title="Percentage of Monthly Deaths")
    return fig


def handwashing_histogram(df_monthly: pd.DataFrame, bins: int = 30):
    fig = px.histogram(
        df_monthly,
        x="pct_deaths",
        color="washing_hands",
        nbins=bins,
        opacity=0.6,
        barmode="overlay",
        histnorm="percent",
        marginal="box",
        title="Distribution of Monthly Death Rates",
    )
    fig.update_layout(xaxis_title="Proportion of Monthly Deaths", yaxis_title="Percent of Months")
    return fig


# --- Matplotlib / Seaborn charts -----------------------------------------


def _date_axis(ax, dates: pd.Series):
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.xaxis.set_minor_locator(mdates.MonthLocator())
    ax.set_xlim(dates.min(), dates.max())
    ax.tick_params(axis="x", labelsize=14, labelrotation=45)
    ax.grid(color="grey", linestyle="--")


def monthly_births_deaths(df_monthly: pd.DataFrame):
    """Monthly births and deaths on twin y-axes."""
    fig, ax1 = plt.subplots(figsize=(14, 8), dpi=200)
    ax1.set_title("Total Number of Monthly Births and Deaths", fontsize=18)
    ax2 = ax1.twinx()

    ax1.plot(df_monthly["date"], df_monthly["births"], color="skyblue", linewidth=3)
    ax2.plot(
        df_monthly["date"], df_monthly["deaths"], color="crimson", linewidth=2, linestyle="--"
    )
    ax1.set_ylabel("Births", color="skyblue", fontsize=18)
    ax2.set_ylabel("Deaths", color="crimson", fontsize=18)
    _date_axis(ax1, df_monthly["date"])
    return fig


def monthly_death_rate(before: pd.DataFrame, after: pd.DataFrame, rolling: pd.DataFrame):
    """Death rate before/after handwashing with the pre-handwashing moving average."""
    fig, ax = plt.subplots(figsize=(14, 8), dpi=200)
    ax.set_title("Percentage of Monthly Deaths over Time", fontsize=18)
    ax.set_ylabel("Percentage of Deaths", color="crimson", fontsize=18)

    ax.plot(
        rolling["date"],
        rolling["pct_deaths"],
        color="crimson",
        linewidth=3,
        label="6m Moving Average",
    )
    ax.plot(
        before["date"],
        before["pct_deaths"],
        color="black",
        linewidth=1,
        linestyle="--",
        label="Before Handwashing",
    )
    ax.plot(
        after["date"],
        after["pct_deaths"],
        color="skyblue",
        linewidth=3,
        marker="o",
        label="After Handwashing",
    )
    _date_axis(ax, pd.concat([before["date"], after["date"]]))
    ax.legend(fontsize=18)
    return fig


def death_rate_kde(before: pd.DataFrame, after: pd.DataFrame):
    """Kernel density estimates of the monthly death rate, clipped at 0%."""
    fig, ax = plt.subplots(dpi=200)
    sns.kdeplot(before["pct_deaths"], fill=True, clip=(0, None), label="Before Handwashing", ax=ax)
    sns.kdeplot(after["pct_deaths"], fill=True, clip=(0, None), label="After Handwashing", ax=ax)
    ax.set(
        xlabel="Percentage of Monthly Deaths",
        title="Est. Distribution of Monthly Death Rate Before and After Handwashing",
        xlim=(0, None),
    )
    ax.legend()
    return fig
