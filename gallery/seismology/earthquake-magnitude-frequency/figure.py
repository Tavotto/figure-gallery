"""Worldwide earthquakes, 2016-2025: how the number of events falls with magnitude.

Run with:  python figure.py
Reads data/magnitude_counts.csv and writes before.png next to this script.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
BIN = 0.1  # width of a magnitude bin in the data file
CUTOFF = 5.0  # smallest magnitude used in the fit (see "Three decisions" in README.md)

df = pd.read_csv(HERE / "data" / "magnitude_counts.csv")
mag = df["magnitude"].to_numpy()
count = df["count"].to_numpy()

# Number of events at or above each magnitude: add up from the largest event down.
at_least = count[::-1].cumsum()[::-1]

# Maximum-likelihood b-value (Aki 1965). A bin labelled 5.0 starts at 4.95, so
# the lower edge of the first bin is half a bin below the cutoff.
used = mag > CUTOFF - BIN / 2
n = count[used].sum()
mean_mag = (mag[used] * count[used]).sum() / n
b = np.log10(np.e) / (mean_mag - (CUTOFF - BIN / 2))
fit = n * 10 ** (-b * (mag[used] - CUTOFF))
print(f"{n} events with M >= {CUTOFF}, b = {b:.2f}")

fig, ax = plt.subplots()
has_events = count > 0  # a log axis cannot show zero
ax.plot(mag[has_events], count[has_events], "o", mfc="none", color="gray", label="Events in each 0.1 bin")
ax.plot(mag, at_least, "o", color="tab:blue", label="Events at or above M")
ax.plot(mag[used], fit, color="tab:red", label=f"Fit for M ≥ {CUTOFF}: b = {b:.2f}")
ax.axvline(CUTOFF, color="black", linestyle=":", label="Fit cutoff")
ax.set_yscale("log")
ax.set_xlabel("Magnitude, M")
ax.set_ylabel("Number of earthquakes, 2016–2025")
ax.legend()

fig.savefig(HERE / "before.png", dpi=150)
