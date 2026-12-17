#!/usr/bin/env python3
"""Figures 1-4 and 6 for the SRVF bifacial paper.

Fig 1 — SRVF geometry schematic (labelled schematic, not to scale).
Fig 2 — Pike Qrear validation scatter with y=x (validation figure).
Fig 3 — Pike gain failure: scatter with y=x + monthly gain-error bars.
Fig 4 — Gain-gap diagnostic: +3 K / +5 K sizings + clipping bars.
Fig 6 — Singapore Qrear bounds vs tilt (model predictions, labelled).

All data from the recorded result JSONs only (pike_validation.json,
gain_gap_diagnostic.json, singapore_qrear.json). No invented numbers.
Every statistic printed in a title or annotation is computed from those
JSONs at run time, so titles cannot silently go stale when the results
change; the few values taken from the manuscript or from Pike et al.
are guarded by assertions against the JSONs. Fig 6 is skipped with a
warning if singapore_qrear.json is absent.

Run: python make_figs.py
Outputs: figs/fig1_schematic.png, fig2_qrear_validation.png,
  fig3_gain_failure.png, fig4_gain_gap.png, fig6_singapore_qrear.png
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
# Layouts: (a) script inside repro/, JSONs beside it, figs/ in the parent
# directory; (b) flat package, JSONs beside the script, figs/ below it.
REPRO = HERE if os.path.exists(os.path.join(HERE, "pike_validation.json")) \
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


def fig1_schematic():
    """Cross-section schematic of the SRVF geometry (60 deg Pike case).

    Coordinates follow srvf.py: x increases to the NORTH (rear normal
    (+sin tilt, 0, -cos tilt) points north-down; front normal points
    south-up). Lower edge at x = 0, upper edge at x = +L cos tilt.
    At solar noon the sun is in the SOUTH (left), so the module shadow
    falls to the NORTH (right) of the row.
    """
    fig, ax = plt.subplots(figsize=(7.0, 4.4))
    ax.set_aspect("equal")
    ax.set_xlim(-2.4, 3.8)
    ax.set_ylim(-0.45, 3.3)
    ax.axis("off")
    # ground
    ax.plot([-2.4, 3.8], [0, 0], color="saddlebrown", lw=2)
    ax.text(3.7, -0.32, "ground (albedo $\\rho$)", ha="right", fontsize=9)
    # compass
    ax.annotate("", xy=(-2.2, -0.05), xytext=(-1.4, -0.05),
                arrowprops=dict(arrowstyle="->", lw=1, color="black"))
    ax.text(-1.8, 0.12, "S", ha="center", fontsize=9)
    ax.annotate("", xy=(3.6, -0.05), xytext=(2.8, -0.05),
                arrowprops=dict(arrowstyle="->", lw=1, color="black"))
    ax.text(3.2, 0.12, "N", ha="center", fontsize=9)
    # tilted module: lower edge (south) at x=0, upper edge (north) at +L cos60
    L, h, th = 1.65, 0.70, np.radians(60)
    x0, y0 = 0.0, h
    x1, y1 = L * np.cos(th), h + L * np.sin(th)
    ax.plot([x0, x1], [y0, y1], color="navy", lw=5, solid_capstyle="butt")
    ax.plot([x0, x1], [y0, y1], color="white", lw=1.2, ls=(0, (4, 3)))
    ax.annotate("", xy=(x0, 0), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="<->", lw=1))
    ax.text(x0 - 0.12, y0 - 0.08, "$h$ = 0.70 m", ha="right", fontsize=9)
    ax.text(x1 + 0.15, y1 + 0.28, "module, 60° tilt,\nsouth-facing",
            fontsize=9, ha="left", va="bottom")
    # sun from the south (left), ~48 deg elevation at June noon, Fairbanks
    for sx, sy, tx, ty in [(-2.0, 3.05, 0.10, 1.05), (-1.2, 3.05, 0.55, 1.45)]:
        ax.annotate("", xy=(tx, ty), xytext=(sx, sy),
                    arrowprops=dict(arrowstyle="->", color="darkorange", lw=1.5))
    ax.text(-2.3, 3.15, "sun (DNI + DHI)", color="darkorange", fontsize=9)
    ax.text(-0.75, 2.05, "front POA", color="darkorange", fontsize=9,
            rotation=-48)
    # module shadow on the ground, north side (noon, June): x ~0.6 to ~2.7
    ax.plot([0.6, 2.7], [0, 0], color="grey", lw=6, alpha=0.45,
            solid_capstyle="butt")
    ax.text(1.65, -0.32, "module shadow (noon)", ha="center", fontsize=9,
            color="grey")
    # ground-reflected to the rear face (right/down side of the module):
    # from sunlit ground north of the shadow and from ground under the row
    ax.annotate("", xy=(0.62, 1.35), xytext=(3.05, 0.03),
                arrowprops=dict(arrowstyle="->", color="seagreen", lw=1.2))
    ax.annotate("", xy=(0.45, 1.05), xytext=(0.45, 0.03),
                arrowprops=dict(arrowstyle="->", color="seagreen", lw=1.2))
    ax.text(2.6, 0.75, "ground-reflected\nto rear ($G_{rear}$)", color="seagreen",
            fontsize=9, ha="left")
    # sky diffuse to the rear face, from the northern sky
    ax.annotate("", xy=(0.72, 1.75), xytext=(2.9, 2.9),
                arrowprops=dict(arrowstyle="->", color="steelblue", lw=1.2))
    ax.text(2.95, 2.95, "sky diffuse\nto rear", color="steelblue", fontsize=9,
            ha="left", va="bottom")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "fig1_schematic.png"))
    plt.close(fig)
    print("fig1 done")


def load_pike():
    with open(os.path.join(REPRO, "pike_validation.json")) as f:
        return json.load(f)


def per_h_range(pv, key):
    """(min, max) of a per-clearance statistic over all clearances."""
    vals = [v[key] for v in pv["per_h"].values()]
    return min(vals), max(vals)


def uniform_coverage(pv, key):
    covs = {v[key] for v in pv["per_h"].values()}
    assert len(covs) == 1, f"{key} not uniform across clearances: {covs}"
    return covs.pop()


def fig2_qrear_validation(pv):
    labels = pv["measured"]["months"]
    meas = np.array(pv["measured"]["qrear_meas_pct"])
    pred = np.array(pv["per_h"]["0.7"]["qrear_pred"])
    lo = np.array([pv["predictive_interval"][lb]["qrear"][0] for lb in labels])
    hi = np.array([pv["predictive_interval"][lb]["qrear"][1] for lb in labels])
    rmse_lo, rmse_hi = per_h_range(pv, "qrear_rmse_pp")
    bias_lo, bias_hi = per_h_range(pv, "qrear_bias_pp")
    cov = uniform_coverage(pv, "qrear_coverage")
    fig, ax = plt.subplots(figsize=(5.6, 4.6))
    lim = [10, 30]
    ax.plot(lim, lim, "k--", lw=1, label="$y = x$")
    ax.errorbar(meas, pred, yerr=[pred - lo, hi - pred], fmt="o",
                color="seagreen", ecolor="seagreen", elinewidth=1,
                capsize=3, label="modelled, $h$ = 0.70 m (bars: parameter range)")
    # Each label is joined to its point by a thin leader line, so that
    # labels moved apart to avoid overlap cannot be read against a
    # neighbouring point.
    label_offsets = {
        "2019-06": ((14, -22), "left"), "2019-07": ((-14, 26), "right"),
        "2019-08": ((-14, 12), "right"), "2019-09": ((14, 10), "left"),
        "2019-10": ((14, -6), "left"), "2020-03": ((-10, -30), "right"),
        "2020-04": ((-14, 18), "right"), "2020-05": ((14, -10), "left"),
        "2020-06": ((-16, -24), "right"), "2020-07": ((-34, -6), "right"),
    }
    for x, y, lb in zip(meas, pred, labels):
        offset, ha = label_offsets[lb]
        ax.annotate(MONTH_SHORT[lb], (x, y), textcoords="offset points",
                    xytext=offset, fontsize=8, ha=ha, va="center",
                    arrowprops=dict(arrowstyle="-", lw=0.5, color="0.35",
                                    shrinkA=0, shrinkB=4))
    ax.set_xlim(lim)
    ax.set_ylim(lim)
    ax.set_xlabel("Measured $Q_{rear}$ (%)")
    ax.set_ylabel("Modelled $Q_{rear}$ (%)")
    bias_txt = f"bias {bias_lo:+.2f} to {bias_hi:+.2f} pp".replace("-", "\u2212")
    ax.set_title("Qrear validation (H2)\n"
                 f"RMSE {rmse_lo:.2f}–{rmse_hi:.2f} pp, {bias_txt},\n"
                 f"coverage {cov}/10 at all 7 clearances", fontsize=10)
    ax.legend(fontsize=8, loc="upper left")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "fig2_qrear_validation.png"))
    plt.close(fig)
    print("fig2 done")


def fig3_gain_failure(pv):
    labels = pv["measured"]["months"]
    meas = np.array(pv["measured"]["gain_meas_pct"])
    pred = np.array(pv["per_h"]["0.7"]["gain_pred"])
    lo = np.array([pv["predictive_interval"][lb]["gain"][0] for lb in labels])
    hi = np.array([pv["predictive_interval"][lb]["gain"][1] for lb in labels])
    err = pred - meas
    rmse_lo, rmse_hi = per_h_range(pv, "gain_rmse_pp")
    bias_lo, bias_hi = per_h_range(pv, "gain_bias_pp")
    cov = uniform_coverage(pv, "gain_coverage")
    n_over = int(np.sum(err > 0))
    assert n_over == 9, f"gain over-predicted in {n_over}/10 months, manuscript says 9/10"
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.5, 3.6))
    lim = [10, 38]
    ax1.plot(lim, lim, "k--", lw=1, label="$y = x$")
    ax1.errorbar(meas, pred, yerr=[pred - lo, hi - pred], fmt="o",
                 color="firebrick", ecolor="firebrick", elinewidth=1,
                 capsize=3, label="modelled, $h$ = 0.70 m (bars: parameter range)")
    # Month labels are omitted in panel (a): the points are too crowded
    # to label unambiguously, and panel (b) identifies each month.
    ax1.set_xlim(lim)
    # Extend below the y=x range so Oct-19's full parameter-range bar
    # (lower end 9.13%) is visible rather than clipped at 10%.
    ax1.set_ylim(8, lim[1])
    ax1.set_xlabel("Measured gain (%)")
    ax1.set_ylabel("Modelled gain (%)")
    ax1.set_title("(a) Gain: modelled vs measured", fontsize=10)
    ax1.legend(fontsize=6.5, loc="lower right")
    ax1.grid(alpha=0.3)
    x = np.arange(len(labels))
    ax2.bar(x, err, color="firebrick", alpha=0.8)
    ax2.axhline(0, color="k", lw=0.8)
    ax2.axhspan(-2, 2, color="seagreen", alpha=0.15, label="±2 pp reference band")
    ax2.set_xticks(x)
    ax2.set_xticklabels([MONTH_SHORT[lb] for lb in labels], rotation=45,
                        ha="right", fontsize=8)
    ax2.set_ylabel("Modelled $-$ measured gain (pp)")
    ax2.set_title(f"(b) Monthly gain error\n"
                  f"bias {bias_lo:+.2f} to {bias_hi:+.2f} pp across $h$\n"
                  f"RMSE {rmse_lo:.2f}–{rmse_hi:.2f} pp, coverage {cov}/10\n"
                  f"(H1 fails at all 7 $h$)", fontsize=9.5)
    ax2.legend(fontsize=8)
    ax2.grid(alpha=0.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "fig3_gain_failure.png"))
    plt.close(fig)
    print("fig3 done")


def fig6_singapore():
    path = os.path.join(REPRO, "singapore_qrear.json")
    if not os.path.exists(path):
        print("fig4 SKIPPED: singapore_qrear.json not ready yet")
        return False
    with open(path) as f:
        sg = json.load(f)
    grid = sg["grid"]
    # Manuscript bounds over the swept grid (h >= 0.40 m): guard the data
    # behind the figure against silent drift from the reported values.
    swept = [v["qrear_eq4_bf0p94_pct"] for k, v in grid.items()
             if float(k.split("_h")[1].split("_")[0]) >= 0.40]
    assert round(min(swept), 2) == 6.84 and round(max(swept), 2) == 27.84, \
        f"Singapore swept bounds {min(swept)}-{max(swept)} != manuscript " \
        "6.84-27.84%"
    assert round(grid["tilt10_h0.70_alb0.20"]["qrear_eq4_bf0p94_pct"], 2) \
        == 10.34, "Singapore benchmark case != manuscript 10.34%"
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.5, 3.6))
    for alb, color in ((0.20, "steelblue"), (0.50, "darkorange")):
        for h, ls in ((0.40, "--"), (0.70, "-"), (1.00, ":")):
            xs, ys = [], []
            for tilt in (0, 10, 20, 30):
                key = f"tilt{tilt}_h{h:.2f}_alb{alb:.2f}"
                xs.append(tilt)
                ys.append(grid[key]["qrear_eq4_bf0p94_pct"])
            ax1.plot(xs, ys, marker="o", ls=ls, color=color,
                     label=f"albedo {alb:.2f}, $h$ = {h:.2f} m")
    ax1.set_xlabel("Tilt (deg)")
    ax1.set_ylabel("$Q_{rear}$ (%), Eq. (1) with BF = 0.94")
    ax1.set_title("(a) Qrear vs tilt", fontsize=10)
    ax1.set_ylim(0, 42)
    ax1.legend(fontsize=6.5, loc="upper left", ncol=2)
    ax1.grid(alpha=0.3)
    for alb, color in ((0.20, "steelblue"), (0.50, "darkorange")):
        xs, ys, xs_c, ys_c = [], [], [], []
        for h in (0.10, 0.20, 0.30, 0.40, 0.70, 1.00):
            key = f"tilt10_h{h:.2f}_alb{alb:.2f}"
            if h < 0.40:
                xs_c.append(h)
                ys_c.append(grid[key]["qrear_eq4_bf0p94_pct"])
            else:
                xs.append(h)
                ys.append(grid[key]["qrear_eq4_bf0p94_pct"])
        ax2.plot(xs, ys, marker="o", color=color,
                 label=f"albedo {alb:.2f}, swept range")
        ax2.plot(xs_c, ys_c, marker="x", ls="--", color=color,
                 label=f"albedo {alb:.2f}, close-mounted (extrapolation)")
    ax2.axvspan(0.05, 0.35, color="grey", alpha=0.12)
    ax2.set_xlabel("Clearance $h$ (m), tilt 10 deg")
    ax2.set_ylabel("$Q_{rear}$ (%), Eq. (1) with BF = 0.94")
    ax2.set_title("(b) Qrear vs clearance at tilt 10 deg\n"
                  "shaded band: outside the swept range", fontsize=10)
    ax2.set_ylim(0, 42)
    ax2.legend(fontsize=6.5, loc="upper left", ncol=1)
    ax2.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "fig6_singapore_qrear.png"))
    plt.close(fig)
    print("fig4 done")
    return True


def fig4_gain_gap(pv):
    with open(os.path.join(REPRO, "gain_gap_diagnostic.json")) as f:
        dg = json.load(f)
    rows = dg["rows"]
    labels = [MONTH_SHORT[r["month"]] for r in rows]
    meas = np.array([r["gain_meas_pct"] for r in rows])
    pred = np.array([r["gain_pred_pct"] for r in rows])
    p3 = np.array([r["gain_with_t_bi_plus_3K_pct"] for r in rows])
    p5 = np.array([r["gain_with_t_bi_plus_5K_pct"] for r in rows])
    err0 = pred - meas
    err3 = p3 - meas
    err5 = p5 - meas
    clip = np.array([r["clip_bi_kwh_per_module"] for r in rows])
    # Title statistics, computed from the diagnostic rows; the mean bias
    # must agree with the validation record at the same clearance.
    mean_bias = float(err0.mean())
    assert dg["h_m"] == 0.7
    assert round(mean_bias, 2) == pv["per_h"]["0.7"]["gain_bias_pp"], \
        f"diagnostic mean bias {mean_bias:.2f} != validation bias " \
        f"{pv['per_h']['0.7']['gain_bias_pp']}"
    close3 = err0 - err3
    close5 = err0 - err5
    # Pike's modelled clipping loss (Mar/Apr 2020), from Pike et al.;
    # guarded against the diagnostic record's own note.
    pike_clip = {"2020-03": 1.3, "2020-04": 1.4}
    assert "1.3/1.4" in dg["note"], "Pike clipping values not in record note"
    clip_by_month = {r["month"]: r["clip_bi_kwh_per_module"] for r in rows}
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.5, 3.6))
    x = np.arange(len(labels))
    w = 0.26
    ax1.bar(x - w, err0, w, label="base model", color="firebrick")
    ax1.bar(x, err3, w, label="bifacial cell +3 K", color="darkorange")
    ax1.bar(x + w, err5, w, label="bifacial cell +5 K", color="gold")
    ax1.axhline(0, color="k", lw=0.8)
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, rotation=45, ha="right", fontsize=8)
    ax1.set_ylabel("Modelled $-$ measured gain (pp)")
    ax1.set_title(f"(a) Temperature sizing\n"
                  f"+3 K closes {close3.min():.2f}–{close3.max():.2f} pp,\n"
                  f"+5 K closes {close5.min():.2f}–{close5.max():.2f} pp\n"
                  f"mean bias: base {mean_bias:+.2f}, +3 K {err3.mean():+.2f}, "
                  f"+5 K {err5.mean():+.2f} pp", fontsize=9.5)
    ax1.legend(fontsize=8)
    ax1.grid(alpha=0.3, axis="y")
    ax2.bar(x, clip, color="steelblue", alpha=0.85, label="model clipping")
    # Labels offset outward: centred labels on adjacent months overlap.
    label_dx = {"2020-03": -0.42, "2020-04": 0.42}
    for lb, val in pike_clip.items():
        i = [r["month"] for r in rows].index(lb)
        ax2.plot([i - 0.4, i + 0.4], [val, val], "r-", lw=2.5)
        ax2.text(i + label_dx[lb], val + 0.18, f"Pike {val}",
                 ha="center", fontsize=8, color="red")
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, rotation=45, ha="right", fontsize=8)
    ax2.set_ylabel("Clipping loss (kWh per bifacial module)")
    ax2.set_title("(b) Clipping: model over-clips\nMar/Apr 2020 by factors "
                  f"{clip_by_month['2020-03'] / pike_clip['2020-03']:.1f} / "
                  f"{clip_by_month['2020-04'] / pike_clip['2020-04']:.1f}\n"
                  f"({clip_by_month['2020-03']:.2f} / "
                  f"{clip_by_month['2020-04']:.2f} vs Pike modelled "
                  "1.3 / 1.4 kWh)\nfull-period effect undetermined",
                  fontsize=9.5)
    ax2.grid(alpha=0.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "fig4_gain_gap.png"))
    plt.close(fig)
    print("fig5 done")


def main():
    fig1_schematic()
    pv = load_pike()
    fig2_qrear_validation(pv)
    fig3_gain_failure(pv)
    fig4_gain_gap(pv)
    fig6_singapore()
    print("figs in", FIGS)


if __name__ == "__main__":
    main()
