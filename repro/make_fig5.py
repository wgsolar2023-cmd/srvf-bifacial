#!/usr/bin/env python3
"""Fig. 5 — split comparison: modelled vs measured monthly NME by module type.

Data from split_comparison.json only (h = 0.70 m, central run).
No invented numbers. All 10 months are plotted on the same footing:
no month is singled out or excluded, matching the paper text (the
digitised Oct-19 values imply 19.1% gain against the 13% printed on
the same Pike figure, within the combined reading uncertainty).
Summary statistics behind the figure are asserted against the values
reported in the manuscript so the plotted data cannot silently drift
from the paper.

Run: python make_fig5.py
Output: figs/fig5_split_comparison.png
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
# Layouts: (a) script inside repro/, JSON beside it, figs/ in the parent
# directory; (b) flat package, JSON beside the script, figs/ below it.
REPRO = HERE if os.path.exists(os.path.join(HERE, "split_comparison.json")) \
    else os.path.join(HERE, "repro")
if os.path.basename(HERE) == "repro" and \
        not os.path.isdir(os.path.join(HERE, "figs")):
    FIGS = os.path.join(os.path.dirname(HERE), "figs")
else:
    FIGS = os.path.join(HERE, "figs")
os.makedirs(FIGS, exist_ok=True)

plt.rcParams.update({
    "font.size": 10, "axes.labelsize": 11, "axes.titlesize": 11,
    "figure.dpi": 300, "savefig.dpi": 300,
})

MONTH_SHORT = {"2019-06": "Jun-19", "2019-07": "Jul-19", "2019-08": "Aug-19",
               "2019-09": "Sep-19", "2019-10": "Oct-19", "2020-03": "Mar-20",
               "2020-04": "Apr-20", "2020-05": "May-20", "2020-06": "Jun-20",
               "2020-07": "Jul-20"}


def main():
    with open(os.path.join(REPRO, 'split_comparison.json')) as f:
        data = json.load(f)
    rows = data['rows']
    # Guard the plotted data against drift from the manuscript values:
    # bifacial NME over-predicted +11.1% on average (10/10 months),
    # monofacial +8.5% (9/10 months).
    summary = data['summary']
    assert summary['h_m'] == 0.7 and summary['n_months'] == 10
    assert round(summary['nme_bi_bias_pct_mean'], 1) == 11.1, summary
    assert round(summary['nme_mo_bias_pct_mean'], 1) == 8.5, summary
    assert summary['months_bi_overpredicted'] == 10, summary
    assert summary['months_mo_overpredicted'] == 9, summary
    months = [MONTH_SHORT[r['month']] for r in rows]
    bi_meas = np.array([r['nme_bi_meas'] for r in rows])
    bi_mod = np.array([r['nme_bi_mod'] for r in rows])
    mo_meas = np.array([r['nme_mo_meas'] for r in rows])
    mo_mod = np.array([r['nme_mo_mod'] for r in rows])
    bi_err = np.array([r['nme_bi_err_pct'] for r in rows])
    mo_err = np.array([r['nme_mo_err_pct'] for r in rows])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.5, 3.6))

    # (a) modelled vs measured NME, y = x
    lo = min(bi_meas.min(), mo_meas.min(), bi_mod.min(), mo_mod.min()) - 10
    hi = max(bi_meas.max(), mo_meas.max(), bi_mod.max(), mo_mod.max()) + 10
    ax1.plot([lo, hi], [lo, hi], color='grey', lw=1, ls='--', label='y = x')
    ax1.scatter(bi_meas, bi_mod, marker='o', facecolor='black',
                edgecolor='black', s=42, label='bifacial')
    ax1.scatter(mo_meas, mo_mod, marker='o', facecolor='white',
                edgecolor='black', s=42, label='monofacial')
    ax1.set_xlabel('Measured monthly NME (kWh/kWp)')
    ax1.set_ylabel('Modelled monthly NME (kWh/kWp)')
    ax1.set_title('(a) Modelled vs measured NME')
    ax1.legend(fontsize=9, loc='upper left')
    ax1.set_xlim(lo, hi)
    ax1.set_ylim(lo, hi)
    ax1.set_aspect('equal', adjustable='box')
    ax1.grid(True, alpha=0.3)

    # (b) percentage error by month and module type
    x = np.arange(len(rows))
    w = 0.38
    ax2.bar(x - w / 2, bi_err, w, label='bifacial', color='black')
    ax2.bar(x + w / 2, mo_err, w, label='monofacial', color='white',
            edgecolor='black')
    ax2.axhline(0, color='black', lw=1)
    ax2.set_xticks(x)
    ax2.set_xticklabels(months, rotation=45, ha='right', fontsize=9)
    ax2.set_ylabel('Modelled minus measured (%)')
    ax2.set_title('(b) Percentage error by month')
    ax2.legend(fontsize=9, loc='upper left')
    ax2.grid(True, alpha=0.3, axis='y')

    fig.tight_layout()
    out = os.path.join(FIGS, 'fig5_split_comparison.png')
    fig.savefig(out)
    print('wrote', out)


if __name__ == '__main__':
    main()
