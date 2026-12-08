"""Template: replace this docstring with one line saying what the figure shows.

Run with:  python figure.py
Reads only files in ./data and writes before.png next to this script.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent

# Load your openly licensed data from ./data (see SOURCE.md).
df = pd.read_csv(HERE / "data" / "example.csv")

fig, ax = plt.subplots()
ax.plot(df["x"], df["y"], label="y")
ax.set_xlabel("x")
ax.set_ylabel("y")
ax.legend()

fig.savefig(HERE / "before.png", dpi=150)
