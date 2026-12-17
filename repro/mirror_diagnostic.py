"""Mirror-geometry diagnostic (finding of 2026-12-10, NOT part of the
registered pipeline).

Finding: SRVFGeometry builds module rectangles with the upper edge at
x = -L*cos(theta) (plane z = h - x*tan(theta)), while its normals
n_front = (-sin, 0, cos) (south-up) and n_rear = (sin, 0, -cos)
(north-down) are those of a true south-facing panel (plane
z = h + x*tan(theta), upper edge at x = +L*cos(theta)). The normals are
NOT perpendicular to the rectangle: n_rear . slope_dir = -sin(2*theta)/...
= -0.866 at 60 deg (should be 0). A1 registered the mirrored rectangle
verbatim ("upper edge at (x = -L*cos theta, z = h + L*sin theta)"), so the
registered pipeline keeps it; this script only QUANTIFIES the impact.

The corrected geometry is built by subclassing SRVFGeometry and flipping
the sign of the upper-edge / slope-point x-coordinate; everything else
(normals, beam formula, shadow projection, W kernel, F_sky) is untouched.
Comparison: June 2019 Fairbanks, 3D row, h = 0.70 m, tilt 60 deg,
albedo 0.21, shadow ON (the Pike-validation configuration), stretched grid.

Run: ./venv/bin/python repro/mirror_diagnostic.py
Outputs: repro/mirror_diagnostic.json, repro/mirror_diagnostic.md
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from srvf import (SRVFGeometry, STRETCHED_GRID_BANDS,
                  prepare_weather_nasa_power, solar_position)

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
REPRO = os.path.join(BASE, 'repro')


class FixedGeometry(SRVFGeometry):
    """SRVFGeometry with the rectangle mirrored to a true south-facing
    panel: upper edge at x = +L*cos(theta). Only _rect_corners and
    _slope_points change (sign flip); all other machinery is inherited."""

    def _rect_corners(self, ya, yb):
        h, ct, st, L = self.h, self.cos_t, self.sin_t, self.L
        return np.array([
            [0.0, ya, h],
            [0.0, yb, h],
            [L * ct, yb, h + L * st],
            [L * ct, ya, h + L * st],
        ])

    def _slope_points(self):
        fracs = (np.arange(self.n_slope) + 0.5) / self.n_slope
        pts = []
        if self.mode_2d:
            ycs = [0.0]
        else:
            total_w = self.n_modules * self.W + (self.n_modules - 1) * self.gap
            y0 = -total_w / 2.0
            mid = self.n_modules // 2
            ycs = []
            for m in (mid - 1, mid):
                ya = y0 + m * (self.W + self.gap)
                ycs.append(ya + self.W / 2.0)
        for yc in ycs:
            for f in fracs:
                pts.append(np.array([f * self.L * self.cos_t, yc,
                                     self.h + f * self.L * self.sin_t]))
        return np.array(pts)


def main():
    w = prepare_weather_nasa_power(os.path.join(REPRO, 'nasa_power_fairbanks_hourly_2019-2020.csv'))
    june = w[(w.index.month == 6) & (w.index.year == 2019)]
    zen, azm = solar_position(june.index, 64.8, -147.7)
    ghi, dhi, dni = june['ghi'].values, june['dhi'].values, june['dni'].values
    alb = 0.21
    out = {}
    for label, cls in [("registered_mirrored", SRVFGeometry),
                       ("corrected_south_facing", FixedGeometry)]:
        g = cls(h=0.70, tilt_deg=60, cell=0.25, n_slope=8,
                grid_bands=STRETCHED_GRID_BANDS)
        gu, sb = g.rear_parts(ghi, dhi, dni, zen, azm)
        rear = alb * gu + sb
        i = int(np.argmin(zen))
        m = g.shadow_mask(math.tan(zen[i]) * math.cos(azm[i]),
                          math.tan(zen[i]) * math.sin(azm[i]))
        xs = g.gx[m]
        # n_rear . slope direction (0 = perpendicular, correct)
        slope_dir = np.array([g.cos_t, 0.0, g.sin_t])  # lower->upper, corrected
        if label == "registered_mirrored":
            slope_dir = np.array([-g.cos_t, 0.0, g.sin_t])
        out[label] = {
            "monthly_rear_sum_wh_m2": round(float(rear.sum()), 1),
            "monthly_ground_unit_sum_wh_m2": round(float(gu.sum()), 1),
            "monthly_sky_beam_sum_wh_m2": round(float(sb.sum()), 1),
            "w_rowsum_mean": round(float(g.W.sum(axis=1).mean()), 4),
            "slope_points_x_range": [round(float(g.slope_points[:, 0].min()), 3),
                                     round(float(g.slope_points[:, 0].max()), 3)],
            "noon_shadow_cells": int(m.sum()),
            "noon_shadow_x_range": [round(float(xs.min()), 2), round(float(xs.max()), 2)],
            "n_rear_dot_slope_dir": round(float(g.n_rear @ slope_dir), 4),
        }
        print(label, out[label], flush=True)
    reg, fix = out["registered_mirrored"], out["corrected_south_facing"]
    out["rear_diff_registered_minus_corrected_pct"] = round(
        (reg["monthly_rear_sum_wh_m2"] - fix["monthly_rear_sum_wh_m2"])
        / fix["monthly_rear_sum_wh_m2"] * 100, 2)
    out["ground_unit_diff_pct"] = round(
        (reg["monthly_ground_unit_sum_wh_m2"] - fix["monthly_ground_unit_sum_wh_m2"])
        / fix["monthly_ground_unit_sum_wh_m2"] * 100, 2)
    out["verdict"] = ("CONFIRMED: registered geometry overestimates June rear "
                      "irradiance by "
                      f"{out['rear_diff_registered_minus_corrected_pct']:+.2f}% "
                      "vs the corrected south-facing rectangle; "
                      "n_rear is not perpendicular to the registered rectangle "
                      f"({reg['n_rear_dot_slope_dir']:.3f} at 60 deg, should be 0). "
                      "Registered pipeline keeps the A1 geometry; a fix needs "
                      "an amendment + domain review (A10).")
    with open(os.path.join(REPRO, "mirror_diagnostic.json"), "w") as f:
        json.dump(out, f, indent=2)
    print(out["verdict"])


if __name__ == "__main__":
    main()
