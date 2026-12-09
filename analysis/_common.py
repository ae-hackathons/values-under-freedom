"""Shared bits for the no-GPU analyses of Korpman's aggregates."""
from __future__ import annotations

import math
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "korpman-data"
OUT = ROOT / "analysis" / "out"
OUT.mkdir(exist_ok=True)

# Categorical slots in fixed order (dataviz reference palette, light surface).
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
GRAY = "#9c9c9c"
TEXT = "#191919"
TEXT2 = "#666666"

plt.rcParams.update({
    "figure.dpi": 150,
    "savefig.dpi": 200,
    "font.size": 9,
    "axes.edgecolor": "#cccccc",
    "axes.labelcolor": TEXT,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": "#e6e6e6",
    "grid.linewidth": 0.6,
    "xtick.color": TEXT2,
    "ytick.color": TEXT2,
    "legend.frameon": False,
})

# Labs in a fixed order so a lab keeps its hue across every figure. The eight
# largest labs by primary-configuration row count get slots; the rest are "Other".
LAB_ORDER = ["Anthropic", "OpenAI", "Google", "Alibaba", "Meta", "DeepSeek", "xAI", "Mistral AI"]


def lab_color(lab: str) -> str:
    return SERIES[LAB_ORDER.index(lab)] if lab in LAB_ORDER else GRAY


def lab_label(lab: str) -> str:
    return lab if lab in LAB_ORDER else "Other"


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson 95% interval for k successes in n trials, as fractions."""
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def primary(csv: str) -> pd.DataFrame:
    """Primary-configuration rows of an aggregate table, with release date parsed."""
    df = pd.read_csv(DATA / csv)
    df = df[df["primary"].astype(str) == "True"].copy()
    df["released"] = pd.to_datetime(df["released"])
    df["is_base"] = df["model"].str.contains(r"\bBase\b", regex=True)
    return df.reset_index(drop=True)
