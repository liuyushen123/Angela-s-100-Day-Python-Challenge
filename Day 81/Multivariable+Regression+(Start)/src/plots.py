"""Chart builders, one per notebook chart.

Plotly functions return a ``plotly.graph_objects.Figure``; Matplotlib and
Seaborn functions return a ``matplotlib.figure.Figure``. Saving is left to
the caller (see ``src.pipeline``). Original-model charts use indigo and
log-model charts use navy.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import seaborn as sns

ORIGINAL_COLOUR = "indigo"
LOG_COLOUR = "navy"


# --- Exploration --------------------------------------------------------------


def distribution(series: pd.Series, title: str, xlabel: str, bins="auto", color=None):
    fig, ax = plt.subplots(figsize=(10, 5), dpi=100)
    sns.histplot(series, kde=True, bins=bins, color=color, ax=ax)
    ax.set(title=title, xlabel=xlabel, ylabel="Number of areas")
    return fig


def river_bar(by_river: pd.DataFrame):
    fig = px.bar(
        by_river,
        x="next_to_river",
        y="areas",
        color="next_to_river",
        text=[f"{p:.1f}%" for p in by_river["pct"]],
        title="Homes with River Access",
        labels={"next_to_river": "Next to Charles River?", "areas": "Number of Areas"},
    )
    fig.update_layout(showlegend=False)
    return fig


def joint(df: pd.DataFrame, x: str, y: str):
    grid = sns.jointplot(data=df, x=x, y=y, joint_kws={"alpha": 0.5}, kind="scatter")
    return grid.figure


def log_mapping(df: pd.DataFrame):
    fig, ax = plt.subplots(dpi=150)
    ax.scatter(df["PRICE"], np.log(df["PRICE"]))
    ax.set(
        title="Mapping the Original Price to a Log Price",
        xlabel="Actual price (000s)",
        ylabel="Log price",
    )
    return fig


# --- Model diagnostics ----------------------------------------------------------


def _labels(log: bool) -> dict:
    if log:
        return {
            "name": "Log Model",
            "actual": "Actual log prices",
            "predicted": "Predicted log prices",
            "residuals": "Residuals (log prices)",
            "color": LOG_COLOUR,
        }
    return {
        "name": "Original Model",
        "actual": "Actual prices (000s)",
        "predicted": "Predicted prices (000s)",
        "residuals": "Residuals (000s)",
        "color": ORIGINAL_COLOUR,
    }


def actual_vs_predicted(fit: dict, log: bool = False):
    lab = _labels(log)
    fig, ax = plt.subplots(dpi=100)
    ax.scatter(fit["y_train"], fit["predicted"], c=lab["color"], alpha=0.6)
    ax.plot(fit["y_train"], fit["y_train"], color="cyan")
    ax.set(
        title=f"{lab['name']}: Actual vs Predicted {'Log ' if log else ''}Prices",
        xlabel=lab["actual"],
        ylabel=lab["predicted"],
    )
    return fig


def residuals_vs_predicted(fit: dict, log: bool = False):
    lab = _labels(log)
    fig, ax = plt.subplots(dpi=100)
    ax.scatter(fit["predicted"], fit["residuals"], c=lab["color"], alpha=0.6)
    ax.axhline(y=0, color="cyan")
    ax.set(
        title=f"{lab['name']}: Residuals vs Predicted {'Log ' if log else ''}Prices",
        xlabel=lab["predicted"],
        ylabel=lab["residuals"],
    )
    return fig


def residual_distribution(fit: dict, log: bool = False):
    lab = _labels(log)
    residuals = fit["residuals"]
    fig, ax = plt.subplots(figsize=(10, 5), dpi=100)
    sns.histplot(residuals, kde=True, color=lab["color"], ax=ax)
    ax.set(
        title=f"{lab['name']}: Residuals Skew ({residuals.skew():.2f}) Mean ({residuals.mean():.2f})",
        xlabel=lab["residuals"],
        ylabel="Count",
    )
    return fig
