"""Compare Palmer penguin bill measurements by species with marginal densities.

Run with:  python figure.py
Reads only files in ./data and writes before.png next to this script.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import gaussian_kde

HERE = Path(__file__).resolve().parent
SPECIES = ("Adelie", "Chinstrap", "Gentoo")
COLORS = {
    "Adelie": "#0072B2",
    "Chinstrap": "#E69F00",
    "Gentoo": "#009E73",
}

penguins = pd.read_csv(HERE / "data" / "penguins.csv")
complete = penguins.dropna(subset=["species", "bill_length_mm", "bill_depth_mm"])

bill_length = complete["bill_length_mm"]
bill_depth = complete["bill_depth_mm"]
length_grid = np.linspace(bill_length.min() - 2, bill_length.max() + 2, 300)
depth_grid = np.linspace(bill_depth.min() - 1.5, bill_depth.max() + 1.5, 300)

fig = plt.figure(figsize=(8.5, 7.0))
grid = fig.add_gridspec(
    2,
    2,
    height_ratios=(1.2, 4),
    width_ratios=(4, 1.2),
    left=0.11,
    right=0.90,
    bottom=0.12,
    top=0.82,
    hspace=0.04,
    wspace=0.05,
)
ax_top = fig.add_subplot(grid[0, 0])
ax = fig.add_subplot(grid[1, 0], sharex=ax_top)
ax_right = fig.add_subplot(grid[1, 1], sharey=ax)

legend_handles = []
legend_labels = []
for species in SPECIES:
    group = complete.loc[complete["species"] == species]
    color = COLORS[species]
    ax.scatter(
        group["bill_length_mm"],
        group["bill_depth_mm"],
        color=color,
        edgecolors="white",
        linewidths=0.4,
        alpha=0.8,
        s=28,
        zorder=3,
    )

    length_density = gaussian_kde(group["bill_length_mm"])(length_grid)
    depth_density = gaussian_kde(group["bill_depth_mm"])(depth_grid)
    ax_top.fill_between(length_grid, length_density, color=color, alpha=0.22)
    ax_top.plot(length_grid, length_density, color=color, linewidth=1.5)
    ax_right.fill_betweenx(depth_grid, depth_density, color=color, alpha=0.22)
    ax_right.plot(depth_density, depth_grid, color=color, linewidth=1.5)

    legend_handles.append(plt.Line2D([], [], color=color, marker="o", linestyle=""))
    legend_labels.append(f"{species} (n={len(group)})")

ax.set_xlabel("Bill length (mm)")
ax.set_ylabel("Bill depth (mm)")
ax_top.set_ylabel("Density")
ax_right.set_xlabel("Density")
ax_top.tick_params(axis="x", labelbottom=False)
ax_right.tick_params(axis="y", labelleft=False)
ax.set_axisbelow(True)
ax.grid(alpha=0.25, linewidth=0.7)
ax_top.grid(axis="y", alpha=0.2, linewidth=0.6)
ax_right.grid(axis="x", alpha=0.2, linewidth=0.6)

fig.suptitle("Bill measurements by penguin species", y=0.98, fontsize=15)
fig.legend(
    legend_handles,
    legend_labels,
    title="Species",
    loc="upper center",
    bbox_to_anchor=(0.51, 0.925),
    ncol=3,
    frameon=False,
)
fig.text(
    0.11,
    0.045,
    f"n = {len(complete)} penguins with both bill measurements",
    fontsize=9,
)
fig.savefig(HERE / "before.png", dpi=150, facecolor="white")
