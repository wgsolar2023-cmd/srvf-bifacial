"""Shadow-range reconciliation + shadow-ON grid convergence (diagnostic for
Amendment A12, 2026-12-10). NOT part of the registered pipeline.

Questions from the A10 domain review (Opus 5.5, REVISE, defect 3):
(a) Do the reported noon shadow x-ranges ([0.62, 0.88] mirrored,
[0.62, 2.62] corrected) fit one sun vector and one module length?
(b) Is the +5.34% June rear difference geometry, or shadow-edge
discretization? Grid convergence was only demonstrated shadow-OFF (D0b).

Method:
1. Noon timestep = argmin zenith in June 2019 (same as mirror_diagnostic).
   Report zen/azm and the tan components actually passed to shadow_mask.
2. Analytic shadow: project the 4 rectangle corners along the sun vector
   onto z=0 (px = x - z*tan_z*cos_az), take the x-range of the projected
   polygon. L = 1.65 m (registered default; Suniva 1652 mm slope length).
3. Grid explanation: report the stretched-grid cell centers/edges bracketing
   the analytic far edges, showing the reported maxima are cell-center
   maxima on the 0.25 m near-row grid.
4. Shadow-ON convergence: June rear sum (shadow ON, both geometries) on the
   standard stretched grid vs a doubled near-band grid (0.25 -> 0.125 m in
   the +/-12 m band, outer bands unchanged). |delta| <= 0.5% is the
   registered D0b tolerance, adopted here for the A12 check.
5. Regression-test quantities for the A12 unit tests: |n.e| for both
   in-plane edge vectors at tilts {10, 30, 60, 90} deg, and the upper-edge
   side vs the front-normal horizontal component.

Run: ./venv/bin/python repro/shadow_reconcile.py
Outputs: repro/shadow_reconcile.json, repro/shadow_reconcile.md
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from srvf import (SRVFGeometry, STRETCHED_GRID_BANDS,
                  prepare_weather_nasa_power, solar_position)
from mirror_diagnostic import FixedGeometry

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
REPRO = os.path.join(BASE, 'repro')

DOUBLED_BANDS = [(12, 0.125), (50, 1.0), (200, 4.0), (800, 16.0), (3200, 64.0)]


def analytic_shadow_xrange(geom, tan_z_cos_az, tan_z_sin_az):
    """x-range of the shadow polygon: project all rect corners to z=0."""
    lo, hi = math.inf, -math.inf
    for rect in geom.rects:
        px = rect[:, 0] - rect[:, 2] * tan_z_cos_az
        lo = min(lo, float(px.min()))
        hi = max(hi, float(px.max()))
    return lo, hi


def main():
    w = prepare_weather_nasa_power(os.path.join(REPRO, 'nasa_power_fairbanks_hourly_2019-2020.csv'))
    june = w[(w.index.month == 6) & (w.index.year == 2019)]
    zen, azm = solar_position(june.index, 64.8, -147.7)
    ghi, dhi, dni = june['ghi'].values, june['dhi'].values, june['dni'].values
    i = int(np.argmin(zen))
    tzc = float(math.tan(zen[i]) * math.cos(azm[i]))
    tzs = float(math.tan(zen[i]) * math.sin(azm[i]))
    out = {
        "noon_timestep": str(june.index[i]),
        "noon_zen_deg": round(float(np.degrees(zen[i])), 3),
        "noon_azm_deg": round(float(np.degrees(azm[i])), 3),
        "tan_z_cos_az": round(tzc, 4),
        "tan_z_sin_az": round(tzs, 4),
        "module_L_m": 1.65,
        "module_W_m": 0.99,
    }
    print("noon:", out["noon_timestep"], "zen", out["noon_zen_deg"],
          "azm", out["noon_azm_deg"], "tzc", tzc, "tzs", tzs, flush=True)

    alb = 0.21
    for label, cls in [("registered_mirrored", SRVFGeometry),
                       ("corrected_south_facing", FixedGeometry)]:
        g = cls(h=0.70, tilt_deg=60, cell=0.25, n_slope=8,
                grid_bands=STRETCHED_GRID_BANDS)
        # analytic shadow x-range at noon
        alo, ahi = analytic_shadow_xrange(g, tzc, tzs)
        m = g.shadow_mask(tzc, tzs)
        xs = g.gx[m]
        # grid cell centres near the analytic far edge (0.25 m near band)
        centres = np.unique(g.gx)
        near = centres[(centres > ahi - 0.6) & (centres < ahi + 0.6)]
        # regression-test quantities at several tilts
        n_dot_e = {}
        for td in (10, 30, 60, 90):
            gg = cls(h=0.70, tilt_deg=td, cell=0.25, n_slope=8,
                     grid_bands=STRETCHED_GRID_BANDS)
            rect = gg.rects[0]
            e1 = rect[1] - rect[0]  # along width (y)
            e2 = rect[3] - rect[0]  # along slope
            n_dot_e[str(td)] = {
                "n_front_dot_e_width": round(float(gg.n_front @ (e1 / np.linalg.norm(e1))), 12),
                "n_front_dot_e_slope": round(float(gg.n_front @ (e2 / np.linalg.norm(e2))), 12),
                "n_rear_dot_e_slope": round(float(gg.n_rear @ (e2 / np.linalg.norm(e2))), 12),
                "upper_edge_x": round(float(rect[2][0]), 4),
                "front_normal_x": round(float(gg.n_front[0]), 4),
            }
        # June rear sum, shadow ON, standard grid
        gu, sb = g.rear_parts(ghi, dhi, dni, zen, azm)
        rear_std = float((alb * gu + sb).sum())
        # June rear sum, shadow ON, doubled near-band grid
        g2 = cls(h=0.70, tilt_deg=60, cell=0.25, n_slope=8,
                 grid_bands=DOUBLED_BANDS)
        gu2, sb2 = g2.rear_parts(ghi, dhi, dni, zen, azm)
        rear_dbl = float((alb * gu2 + sb2).sum())
        out[label] = {
            "analytic_noon_shadow_x_range": [round(alo, 3), round(ahi, 3)],
            "analytic_noon_shadow_width_m": round(ahi - alo, 3),
            "reported_noon_shadow_x_range_cells": [round(float(xs.min()), 2),
                                                   round(float(xs.max()), 2)],
            "noon_shadow_cells": int(m.sum()),
            "grid_centres_near_analytic_far_edge": [round(float(v), 3) for v in near],
            "june_rear_sum_standard_grid_wh_m2": round(rear_std, 1),
            "june_rear_sum_doubled_grid_wh_m2": round(rear_dbl, 1),
            "doubled_minus_standard_pct": round((rear_dbl - rear_std) / rear_std * 100, 3),
            "n_dot_e_by_tilt": n_dot_e,
        }
        print(label, out[label], flush=True)
    reg, fix = out["registered_mirrored"], out["corrected_south_facing"]
    out["rear_diff_registered_minus_corrected_pct_standard"] = round(
        (reg["june_rear_sum_standard_grid_wh_m2"] - fix["june_rear_sum_standard_grid_wh_m2"])
        / fix["june_rear_sum_standard_grid_wh_m2"] * 100, 2)
    out["rear_diff_registered_minus_corrected_pct_doubled"] = round(
        (reg["june_rear_sum_doubled_grid_wh_m2"] - fix["june_rear_sum_doubled_grid_wh_m2"])
        / fix["june_rear_sum_doubled_grid_wh_m2"] * 100, 2)
    out["analytic_width_ratio_corrected_over_mirrored"] = round(
        fix["analytic_noon_shadow_width_m"] / reg["analytic_noon_shadow_width_m"], 2)
    out["cell_count_ratio_corrected_over_mirrored"] = round(
        fix["noon_shadow_cells"] / reg["noon_shadow_cells"], 2)
    with open(os.path.join(REPRO, "shadow_reconcile.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("rear diff % standard:", out["rear_diff_registered_minus_corrected_pct_standard"],
          "doubled:", out["rear_diff_registered_minus_corrected_pct_doubled"], flush=True)


if __name__ == "__main__":
    main()
