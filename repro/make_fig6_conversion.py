#!/usr/bin/env python3
"""Fig. 6 - post-hoc decomposition of the gain error (conversion gap).

Data from conversion_gap_diagnostic.json only. Key values are asserted
against the manuscript so the figure cannot drift from the text.

Run: python make_fig6_conversion.py
Output: figs/fig6_conversion_gap.png
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FIGS = os.path.join(os.path.dirname(HERE), "figs") if os.path.basename(HERE) == "repro" else os.path.join(HERE, "figs")
os.makedirs(FIGS, exist_ok=True)
plt.rcParams.update({"font.size": 10, "axes.labelsize": 11, "axes.titlesize": 11,
                     "figure.dpi": 300, "savefig.dpi": 300,
                     "axes.spines.top": False, "axes.spines.right": False})
SHORT = ["Jun-19", "Jul-19", "Aug-19", "Sep-19", "Oct-19", "Mar-20", "Apr-20", "May-20", "Jun-20", "Jul-20"]

# Methods:
# 1. Measured monthly gain and Qrear are the printed labels digitised from Pike et al. (+/-0.5 pp).
# 2. Ideal gain is BF*Q/(BF-Q) with BF = 0.94 (uniform rear, no thermal or clipping effect).
# 3. Conversion term = (ideal gain of measured Qrear - measured gain) - (ideal gain of modelled Qrear - modelled gain), by month.
# 4. Three runs at h = 0.70 m: SRVF with NASA POWER, SRVF with PVGIS-ERA5, hourly ray tracing with NASA POWER.


def main():
    d = json.load(open(os.path.join(HERE, "conversion_gap_diagnostic.json")))
    m = d["measured"]
    dec = d["decomposition"]
    assert round(m["deficit_mean_pp"], 2) == 5.96
    assert dec["nasa_power_h0.70"]["conversion_pp"] == 3.02
    assert dec["pvgis_era5_h0.70"]["conversion_pp"] == 4.75
    assert dec["raytrace_nasa_h0.70"]["conversion_pp"] == 3.19
    x = np.arange(10)
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4.2))
    a.bar(x - 0.2, m["gain_lin_of_qrear_pct"], 0.4, color="#BBBBBB", label="Ideal gain from measured Q$_{rear}$")
    a.bar(x + 0.2, m["gain_pct"], 0.4, color="#1F5FA8", label="Measured gain")
    a.set_xticks(x); a.set_xticklabels(SHORT, rotation=45, ha="right")
    a.set_ylabel("Bifacial gain (%)"); a.set_ylim(0, 46)
    a.legend(frameon=False, loc="upper left")
    a.set_title("(a) Measured gain is below the ideal conversion", loc="left")
    w = 0.26
    for k, (key, lab, col, hat) in enumerate([
            ("nasa_power_h0.70", "SRVF, NASA POWER", "#1F5FA8", None),
            ("raytrace_nasa_h0.70", "Ray tracing, NASA POWER", "#7FA8D6", "//"),
            ("pvgis_era5_h0.70", "SRVF, PVGIS-ERA5", "#D9822B", None)]):
        b.bar(x + (k - 1) * w, dec[key]["conversion_by_month_pp"], w, color=col, hatch=hat,
              edgecolor="white" if hat else col, linewidth=0.5, label=lab)
    b.axhline(0, color="k", lw=0.8)
    b.set_xticks(x); b.set_xticklabels(SHORT, rotation=45, ha="right")
    b.set_ylabel("Conversion term (pp)"); b.set_ylim(-2, 11)
    b.legend(frameon=False, loc="upper left")
    b.set_title("(b) Conversion term by month, h = 0.70 m", loc="left")
    fig.tight_layout()
    out = os.path.join(FIGS, "fig6_conversion_gap.png")
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    print(out)


if __name__ == "__main__":
    main()
