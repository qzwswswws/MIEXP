"""
Plot raw per-round accuracy and volatility summaries for the Sub9 LOSO
online-adaptation analysis.

Output:
- visualization/bci2b_sub9_loso_raw_analysis.png

Usage:
    python visualization/plot_bci2b_sub9_loso_raw_analysis.py
"""

from __future__ import annotations

import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib")
os.environ.setdefault("XDG_CACHE_HOME", "/tmp")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PNG = ROOT / "visualization" / "bci2b_sub9_loso_raw_analysis.png"

ROUNDS = np.arange(1, 70)
SCRATCH_CAPTURED = np.array(
    [
        0.5,
        0.5,
        0.6,
        0.7,
        0.7,
        0.6,
        0.8,
        0.6,
        0.8,
        0.7,
        0.7,
        0.3,
        0.6,
        0.6,
        0.7,
        0.6,
        0.6,
        0.6,
        0.8,
        0.6,
        0.7,
        0.6,
        0.5,
        0.7,
        0.7,
        0.9,
        1.0,
        0.7,
        0.7,
        0.9,
        1.0,
        1.0,
        0.7,
        0.9,
        0.8,
        0.9,
        0.9,
        0.8,
        0.9,
        0.8,
        1.0,
        1.0,
        0.9,
        0.8,
        1.0,
        0.9,
        0.9,
        0.8,
        0.9,
        0.9,
        1.0,
        1.0,
        0.9,
        0.9,
        0.9,
        0.9,
        0.8,
        0.9,
        0.7,
        0.8,
        0.7,
        0.9,
        0.9,
        0.9,
        0.6,
        1.0,
        0.6,
        0.9,
    ]
)
SCRATCH_PLOT = np.insert(SCRATCH_CAPTURED, 64, np.nan)

PRETRAINED_FULL = np.array(
    [
        0.8,
        0.8,
        0.6,
        0.5,
        0.6,
        0.6,
        0.8,
        0.6,
        0.7,
        0.6,
        0.8,
        0.3,
        0.6,
        0.5,
        0.7,
        0.6,
        0.9,
        0.8,
        0.8,
        0.7,
        0.7,
        0.7,
        0.6,
        0.7,
        0.8,
        0.8,
        0.9,
        0.7,
        0.8,
        0.8,
        1.0,
        0.7,
        0.5,
        1.0,
        0.9,
        0.9,
        0.8,
        0.8,
        0.9,
        0.9,
        1.0,
        1.0,
        0.7,
        0.8,
        1.0,
        1.0,
        1.0,
        0.9,
        0.8,
        0.9,
        1.0,
        1.0,
        0.9,
        0.9,
        0.8,
        0.8,
        0.9,
        0.9,
        0.8,
        0.8,
        0.8,
        0.9,
        1.0,
        0.7,
        0.9,
        0.8,
        0.9,
        0.6,
        0.9,
    ]
)

FROZEN_HEAD = np.array(
    [
        0.8,
        0.7,
        0.5,
        0.6,
        0.7,
        0.4,
        0.6,
        0.6,
        0.8,
        0.6,
        0.9,
        0.3,
        0.6,
        0.6,
        0.7,
        0.6,
        0.9,
        0.6,
        0.8,
        0.6,
        0.6,
        0.6,
        0.6,
        0.8,
        0.8,
        0.7,
        1.0,
        0.7,
        0.7,
        0.9,
        1.0,
        0.7,
        0.8,
        0.8,
        0.9,
        0.9,
        0.8,
        0.7,
        0.9,
        0.9,
        0.9,
        0.6,
        0.8,
        0.9,
        0.8,
        0.9,
        0.9,
        0.9,
        0.8,
        0.8,
        0.9,
        0.9,
        0.9,
        0.7,
        0.8,
        0.9,
        0.7,
        0.9,
        0.7,
        0.7,
        0.8,
        0.9,
        0.9,
        0.7,
        0.9,
        0.7,
        0.8,
        0.6,
        1.0,
    ]
)

SERIES = {
    "Scratch": {
        "plot": SCRATCH_PLOT,
        "stats": SCRATCH_CAPTURED,
        "color": "#8A8A8A",
        "marker": "o",
    },
    "Pretrained Full": {
        "plot": PRETRAINED_FULL,
        "stats": PRETRAINED_FULL,
        "color": "#2E7D32",
        "marker": "s",
    },
    "Frozen Head": {
        "plot": FROZEN_HEAD,
        "stats": FROZEN_HEAD,
        "color": "#C62828",
        "marker": "^",
    },
}


def mean_abs_jump(values: np.ndarray) -> float:
    return float(np.abs(np.diff(values)).mean())


def build_metrics() -> dict[str, dict[str, float]]:
    metrics: dict[str, dict[str, float]] = {}
    for label, config in SERIES.items():
        values = config["stats"]
        metrics[label] = {
            "mean": float(values.mean()),
            "std": float(values.std(ddof=0)),
            "jump": mean_abs_jump(values),
        }
    return metrics


def plot() -> None:
    OUTPUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    metrics = build_metrics()

    fig = plt.figure(figsize=(13.5, 8.0), dpi=220, constrained_layout=True)
    grid = fig.add_gridspec(2, 3, height_ratios=[2.3, 1.1], hspace=0.38, wspace=0.28)

    ax_curve = fig.add_subplot(grid[0, :])
    ax_mean = fig.add_subplot(grid[1, 0])
    ax_std = fig.add_subplot(grid[1, 1])
    ax_jump = fig.add_subplot(grid[1, 2])

    for label, config in SERIES.items():
        ax_curve.plot(
            ROUNDS,
            config["plot"],
            color=config["color"],
            lw=1.8,
            marker=config["marker"],
            markersize=3.2,
            alpha=0.9,
            label=label,
        )

    ax_curve.axhline(0.5, color="#666666", linestyle=":", linewidth=1.0, alpha=0.8)
    ax_curve.axvline(65, color="#BBBBBB", linestyle="--", linewidth=1.0, alpha=0.9)
    ax_curve.text(
        65.4,
        0.36,
        "Scratch round 65\nmissing in captured\nconsole output",
        fontsize=8,
        color="#555555",
        va="bottom",
    )
    ax_curve.set_title(
        "BCI 2b Sub9 LOSO Online Adaptation\nRaw Per-Round Accuracy (10 trials / round)",
        fontsize=14,
        pad=12,
    )
    ax_curve.set_xlabel("Round")
    ax_curve.set_ylabel("Raw Test Accuracy")
    ax_curve.set_xlim(1, 69)
    ax_curve.set_ylim(0.25, 1.03)
    ax_curve.set_xticks([1, 10, 20, 30, 40, 50, 60, 69])
    ax_curve.grid(axis="y", linestyle="--", alpha=0.35)
    ax_curve.legend(frameon=False, ncol=3, loc="upper left")

    labels = list(SERIES.keys())
    colors = [SERIES[label]["color"] for label in labels]

    def bar_panel(ax: plt.Axes, metric_key: str, title: str, ylabel: str, ylim: tuple[float, float]) -> None:
        values = [metrics[label][metric_key] for label in labels]
        bars = ax.bar(labels, values, color=colors, edgecolor="#222222", linewidth=0.7)
        ax.set_title(title, fontsize=11)
        ax.set_ylabel(ylabel)
        ax.set_ylim(*ylim)
        ax.grid(axis="y", linestyle="--", alpha=0.3)
        ax.set_axisbelow(True)
        ax.tick_params(axis="x", rotation=12)
        for bar, value in zip(bars, values):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                value + (ylim[1] - ylim[0]) * 0.03,
                f"{value:.3f}",
                ha="center",
                va="bottom",
                fontsize=8,
            )

    bar_panel(ax_mean, "mean", "Raw Mean Accuracy", "Accuracy", (0.68, 0.84))
    bar_panel(ax_std, "std", "Raw Std", "Std", (0.10, 0.18))
    bar_panel(ax_jump, "jump", "Mean |Δacc|", "Mean abs jump", (0.09, 0.16))

    fig.text(
        0.012,
        0.015,
        "Note: summary bars use the captured raw console outputs. "
        "Scratch is based on 68 captured rounds; Pretrained Full and Frozen Head use 69 rounds.",
        fontsize=9,
        color="#444444",
    )
    fig.savefig(OUTPUT_PNG, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    plot()
    print(f"Saved: {OUTPUT_PNG}")


if __name__ == "__main__":
    main()
