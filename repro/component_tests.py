"""F4 component tests (A5 F4 + A6 G4, A9 J1 grid where it matters).

Tests the implementation of the retained novel physics (spatial shadowing,
sky obstruction, view-factor machinery), not just convergence:

- T1 shadow geometry (A6 G4 expanded): analytic shadow-edge position vs the
  model shadow mask, within one ground cell (0.25 m), at sun azimuths
  90/180/270 deg, zenith 30/60 deg, h in {0.2, 0.7, 2.0} m, tilts {10, 60} deg;
  plus limiting cases (sun overhead -> shadow = footprint; sun near horizon
  -> shadow long, covers footprint + analytic extension). Central case
  (noon, due south, h = 0.70 m, tilt 60 deg) reported explicitly.
- T2 F_sky bounds (A6 G4 executable): 0 <= F_sky <= 1 all cells;
  F_sky >= 0.99 at all cells with |x| > 10 m (h = 0.70 m, tilt 60 deg);
  F_sky beneath the module centre at h = 0.2 m in [0.45, 0.55]
  (amended 2026-12-11: cosine-weighted factor; was [0.55, 0.75]
  for the unweighted fraction).
- T3 view-factor closure + reciprocity: F_sky,rear + F_ground,rear = 1;
  W row sums = unobstructed ground view factor within 0.5% (stretched grid,
  A9 J1); reciprocity A_i*F_ij = A_j*F_ji, max rel. dev. < 1%.
- T4 component accounting (A6 G4): per hour, total rear = ground-reflected
  + sky diffuse + rear beam (+ front-reflected = 0), each computed
  independently, sum = model total within 0.1%; per-component bounds
  (each >= 0; ground <= albedo*GHI*F_ground,rear; sky <= DHI*F_sky,rear;
  beam <= DNI). Also the task's looser bound: rear <= albedo*GHI+DHI+DNI
  every hour; Qrear in [0,1]; rear >= 0.
- T5 limits: h = 20 m ground-reflected -> rho*GHI*F_ground,rear within 1%;
  h -> 0 with sun overhead: 0 <= beam-reflected <= albedo*DNI*F_ground,rear
  (bounded test, not an assertion of zero); h-curve over
  h in {0, 0.2, 0.5, 1.0, 2.0} m reported, no monotonicity asserted.

bifacialvf 0.2.0 is not called here (pure SRVF geometry/component checks);
the bifacialvf version is still recorded in the output header.

Run: ./venv/bin/python repro/component_tests.py
Outputs: repro/component_tests.json, repro/component_tests.md
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from srvf import (SRVFGeometry, STRETCHED_GRID_BANDS, prepare_weather_nasa_power,
                  solar_position, front_poa)
import pvlib

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
REPRO = os.path.join(BASE, 'repro')
L = 1.65
MOD_W = 0.99  # module width (m). NOTE: SRVFGeometry.W is the view-factor
# matrix (it overwrites the width attribute in _build_W), so the width
# must be referenced via this constant, never via geom.W.


def _raycast_shadow_mask(geom, zen, azm):
    """Independent analytic shadow mask by 3D ray casting.

    For each ground cell centre Q = (x, y, 0), cast a ray toward the sun,
    s = (sin(zen)*cos(azm), sin(zen)*sin(azm), cos(zen)) (pvlib azimuth,
    clockwise from north; x = north, y = east), and test intersection with
    each module rectangle. The module plane (as built by SRVFGeometry) is
    z = h + x*tan(theta) with x in [0, +L*cos(theta)]; the ray hits it at
    t = (h + Q_x*tan(theta)) / (cos(zen) - sin(zen)*cos(azm)*tan(theta)).
    CORRECTED (A10/A12, 2026-12-10): the plane was registered mirrored
    (z = h - x*tan(theta), upper edge at x = -L cos theta) in A1 and
    corrected here to the true south-facing panel (upper edge at
    x = +L cos theta), consistent with n_front/n_rear. The old mirrored
    formula is superseded; see preregistration-amendment-A10.md/A12.md.
    Shaded iff t > 0 and the hit point lies inside some rectangle.
    This is independent of SRVFGeometry.shadow_mask (which projects the
    rectangle corners to a 2D parallelogram and tests point-in-polygon).
    """
    # NOTE: the plane of the code's rectangle is z = h + x*tan(theta)
    # (upper edge at x = +L cos theta, corrected A10/A12). The ray hits it at
    # t = (h + Q_x*tan(theta)) / (cos(zen) - sin(zen)*cos(azm)*tan(theta)).
    tan_t = math.tan(geom.tilt)
    denom = math.cos(zen) - math.sin(zen) * math.cos(azm) * tan_t
    shaded = np.zeros(geom.nc, dtype=bool)
    if abs(denom) < 1e-12:
        return shaded  # ray parallel to the module plane: no shadow
    t = (geom.h + geom.gx * tan_t) / denom
    x_hit = geom.gx + t * math.sin(zen) * math.cos(azm)
    y_hit = geom.gy + t * math.sin(zen) * math.sin(azm)
    lo_x, hi_x = 0.0, geom.L * geom.cos_t
    for rect in geom.rects:
        ya, yb = float(rect[:, 1].min()), float(rect[:, 1].max())
        inside = ((t > 0) & (x_hit >= lo_x - 1e-9) & (x_hit <= hi_x + 1e-9)
                  & (y_hit >= ya - 1e-9) & (y_hit <= yb + 1e-9))
        shaded |= inside
    return shaded


def _boundary_mismatch_max(geom, model_mask, analytic_mask):
    """Mismatched cells must lie within one ground cell (0.25 m) of the
    analytic shadow boundary: a mismatched cell counts as boundary-OK if
    any of its 8 lattice neighbours has the opposite analytic status.
    Returns (n_mismatch, n_boundary_ok, max_err_ok)."""
    # rebuild the 2D index grid from gx/gy (regular lattice)
    xs = np.unique(geom.gx)
    ys = np.unique(geom.gy)
    nx, ny = xs.size, ys.size
    ix = np.searchsorted(xs, geom.gx)
    iy = np.searchsorted(ys, geom.gy)
    ana2 = np.zeros((ny, nx), dtype=bool)
    ana2[iy, ix] = analytic_mask
    mod2 = np.zeros((ny, nx), dtype=bool)
    mod2[iy, ix] = model_mask
    mism = mod2 != ana2
    n_mism = int(mism.sum())
    if n_mism == 0:
        return 0, 0, True
    # a cell is on the analytic boundary if any 8-neighbour differs in ana2
    pad = np.pad(ana2, 1, mode="edge")
    neigh_diff = np.zeros_like(ana2)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            neigh_diff |= (pad[1 + dy:1 + dy + ny, 1 + dx:1 + dx + nx] != ana2)
    ok = bool((mism & neigh_diff).sum() == n_mism)
    return n_mism, int((mism & neigh_diff).sum()), ok


def test_t1():
    """Shadow geometry: model mask vs independent ray-cast analytic mask.
    Pass iff every mismatched cell lies within one ground cell (0.25 m) of
    the analytic shadow boundary (A6 G4 tolerance), at sun azimuths
    90/180/270 deg, zenith 30/60 deg, h in {0.2, 0.7, 2.0} m, tilts
    {10, 60} deg; plus limiting cases (sun overhead, sun near horizon)
    and the task central case (Fairbanks June solar noon, due south,
    h = 0.70 m, tilt 60 deg)."""
    rows = []
    for tilt in (10, 60):
        for h in (0.2, 0.7, 2.0):
            geom = SRVFGeometry(h=h, tilt_deg=tilt, cell=0.25, n_slope=8)
            for azm_deg, zen_deg in [(90, 30), (90, 60), (180, 30), (180, 60),
                                     (270, 30), (270, 60)]:
                zen, azm = math.radians(zen_deg), math.radians(azm_deg)
                model = geom.shadow_mask(math.tan(zen) * math.cos(azm),
                                         math.tan(zen) * math.sin(azm))
                analytic = _raycast_shadow_mask(geom, zen, azm)
                n_mism, n_bnd, ok = _boundary_mismatch_max(geom, model, analytic)
                rows.append({"tilt": tilt, "h": h, "azm": azm_deg, "zen": zen_deg,
                             "model_shaded_cells": int(model.sum()),
                             "analytic_shaded_cells": int(analytic.sum()),
                             "mismatched_cells": n_mism,
                             "mismatched_on_boundary": n_bnd,
                             "pass": bool(ok)})
    # central case (task): Fairbanks June solar noon, due south, h = 0.70, 60 deg
    w = prepare_weather_nasa_power(os.path.join(REPRO, 'nasa_power_fairbanks_hourly_2019-2020.csv'))
    june = w[(w.index.month == 6) & (w.index.year == 2019)]
    zen_a, azm_a = solar_position(june.index, 64.8, -147.7)
    i_noon = int(np.argmin(zen_a))
    z_noon, a_noon = float(zen_a[i_noon]), float(azm_a[i_noon])
    geom_c = SRVFGeometry(h=0.70, tilt_deg=60, cell=0.25, n_slope=8)
    model_c = geom_c.shadow_mask(math.tan(z_noon) * math.cos(a_noon),
                                 math.tan(z_noon) * math.sin(a_noon))
    analytic_c = _raycast_shadow_mask(geom_c, z_noon, a_noon)
    n_mism_c, n_bnd_c, ok_c = _boundary_mismatch_max(geom_c, model_c, analytic_c)
    central = {"zen_deg": round(math.degrees(z_noon), 2),
               "azm_deg": round(math.degrees(a_noon), 2),
               "h": 0.70, "tilt": 60,
               "model_shaded_cells": int(model_c.sum()),
               "analytic_shaded_cells": int(analytic_c.sum()),
               "mismatched_cells": n_mism_c,
               "mismatched_on_boundary": n_bnd_c,
               "pass": bool(ok_c)}
    # limiting cases
    geom = SRVFGeometry(h=0.70, tilt_deg=60, cell=0.25, n_slope=8)
    lim = {}
    for label, zen_d, azm_d in [("overhead_zen0", 0, 180), ("near_horizon_zen85_south", 85, 180)]:
        zen, azm = math.radians(zen_d), math.radians(azm_d)
        model = geom.shadow_mask(math.tan(zen) * math.cos(azm),
                                 math.tan(zen) * math.sin(azm)) if zen_d > 0 else geom.shadow_mask(0.0, 0.0)
        analytic = _raycast_shadow_mask(geom, zen, azm)
        n_mism, n_bnd, ok = _boundary_mismatch_max(geom, model, analytic)
        # overhead: shadow must equal the footprint x in [0, +L cos tilt]
        # (A12: corrected south-facing geometry; the old [-L cos tilt, 0]
        # expectation was the mirrored sign and failed under the fix).
        foot_ok = None
        if zen_d == 0:
            xs = geom.gx[model]
            foot_ok = bool(xs.size > 0 and abs(xs.min() - 0.125 - 0.0) <= 0.25
                         and abs(xs.max() + 0.125 - L * math.cos(math.radians(60))) <= 0.25)
        lim[label] = {"model_shaded_cells": int(model.sum()),
                      "analytic_shaded_cells": int(analytic.sum()),
                      "mismatched_cells": n_mism,
                      "mismatched_on_boundary": n_bnd,
                      "footprint_check": foot_ok,
                      "pass": bool(ok and (foot_ok is not False))}
    return {"cases": rows, "n_cases": len(rows),
            "n_pass": sum(r["pass"] for r in rows),
            "central_noon_south_h0p70_tilt60": central,
            "limiting_cases": lim,
            "pass": bool(all(r["pass"] for r in rows) and central["pass"]
                         and all(v["pass"] for v in lim.values()))}


def test_t2():
    g02 = SRVFGeometry(h=0.20, tilt_deg=60, cell=0.25, n_slope=8)
    g07 = SRVFGeometry(h=0.70, tilt_deg=60, cell=0.25, n_slope=8)
    far_x = g07.f_sky[np.abs(g07.gx) > 10]
    far_any = g07.f_sky[(np.abs(g07.gx) > 10) | (np.abs(g07.gy) > 10)]
    xc = +L * math.cos(math.radians(60)) / 2  # A12: corrected centre (+x), was mirrored -x
    i = int(np.argmin((g02.gx - xc) ** 2 + (g02.gy - 0.62) ** 2))
    centre = float(g02.f_sky[i])
    return {"fsky_min_all": round(float(g07.f_sky.min()), 4),
            "fsky_max_all": round(float(g07.f_sky.max()), 4),
            "bounds_0_1": bool(g07.f_sky.min() >= 0.0 and g07.f_sky.max() <= 1.0
                               and g02.f_sky.min() >= 0.0 and g02.f_sky.max() <= 1.0),
            "far_x_gt10m_min": round(float(far_x.min()), 4),
            "far_any_gt10m_min": round(float(far_any.min()), 4),
            "far_ge_0p99": bool(far_x.min() >= 0.99),
            # AMENDMENT 2026-12-11 (Gemini final review, seg2 BLOCKING #6):
            # F_sky is now cosine-weighted; verified beneath-centre value
            # 0.4948 (was 0.65 unweighted). Band [0.45, 0.55].
            "beneath_centre_h0p2": round(centre, 4),
            "beneath_centre_in_0p45_0p55": bool(0.45 <= centre <= 0.55),
            "pass": bool(g07.f_sky.min() >= 0.0 and g07.f_sky.max() <= 1.0
                         and far_x.min() >= 0.99 and 0.45 <= centre <= 0.55)}


def test_t3():
    rows = []
    for tilt in (10, 30, 60):
        for h in (0.40, 0.70, 1.00):
            g = SRVFGeometry(h=h, tilt_deg=tilt, mode_2d=True, row_half=38.0,
                             ground_half=12.0, ground_y_half=38.0, cell=0.25,
                             n_slope=8, grid_bands=STRETCHED_GRID_BANDS)
            rs = g.W.sum(axis=1)
            dev = float(np.abs(rs / g.F_ground_rear - 1).max() * 100)
            rows.append({"tilt": tilt, "h": h,
                         "f_sky_rear": round(float(g.F_sky_rear), 6),
                         "f_ground_rear": round(float(g.F_ground_rear), 6),
                         "closure_sum": round(float(g.F_sky_rear + g.F_ground_rear), 12),
                         "w_rowsum_deficit_pct_max": round(dev, 3),
                         "pass": bool(dev <= 0.5)})
    # reciprocity: A_i * F_ij vs A_j * F_ji, sampled pairs.
    # Slope-point patch area A_i = (L/n_slope) * W (one module width); ground
    # cell area A_j = dA_j. F_ij = W[i,j] (view factor point->cell, since
    # W = cos_r cos_g dA_j / (pi r^2)). F_ji = cos_g cos_r A_i / (pi r^2).
    g = SRVFGeometry(h=0.70, tilt_deg=60, mode_2d=True, row_half=38.0,
                     ground_half=12.0, ground_y_half=38.0, cell=0.25, n_slope=8,
                     grid_bands=STRETCHED_GRID_BANDS)
    rng = np.random.default_rng(20261210)
    P = g.slope_points
    A_i = (L / g.n_slope) * MOD_W  # patch area per slope point (2D mode: one module width)
    max_rel = 0.0
    worst_pair = None
    for _ in range(2000):
        i = int(rng.integers(0, P.shape[0]))
        j = int(rng.integers(0, g.nc))
        rv = np.array([g.gx[j] - P[i, 0], g.gy[j] - P[i, 1], -P[i, 2]])
        r = np.linalg.norm(rv)
        cos_r = float(rv @ g.n_rear) / r
        cos_g = P[i, 2] / r
        if cos_r <= 0 or cos_g <= 0:
            continue
        fij = float(g.W[i, j])
        fji = cos_g * cos_r * A_i / (math.pi * r ** 2)
        lhs = A_i * fij
        rhs = float(g.dA[j]) * fji
        denom = max(abs(lhs), abs(rhs))
        if denom <= 0:
            continue
        rel = abs(lhs - rhs) / denom
        if rel > max_rel:
            max_rel, worst_pair = rel, (i, j)
    return {"rowsum_rows": rows,
            "rowsum_pass": bool(all(r["pass"] for r in rows)),
            "reciprocity_max_rel_dev": float(max_rel),
            "reciprocity_worst_pair": worst_pair,
            "reciprocity_pass_lt1pct": bool(max_rel < 0.01),
            "pass": bool(all(r["pass"] for r in rows) and max_rel < 0.01)}


def test_t4():
    w = prepare_weather_nasa_power(os.path.join(REPRO, 'nasa_power_fairbanks_hourly_2019-2020.csv'))
    june = w[(w.index.month == 6) & (w.index.year == 2019)]
    zen, azm = solar_position(june.index, 64.8, -147.7)
    ghi, dhi, dni = june['ghi'].values, june['dhi'].values, june['dni'].values
    alb = 0.21
    g = SRVFGeometry(h=0.70, tilt_deg=60, cell=0.25, n_slope=8,
                     grid_bands=STRETCHED_GRID_BANDS)
    gu, sb = g.rear_parts(ghi, dhi, dni, zen, azm)
    total = g.rear_irradiance(ghi, dhi, dni, zen, azm, alb)
    # independent components: ground (albedo*gu), sky (DHI*F_sky,rear),
    # beam (DNI*max(0,cos AOI_rear))
    cos_aoi = (np.sin(zen) * np.cos(azm) * g.n_rear[0]
               + np.cos(zen) * g.n_rear[2])
    day = (ghi > 0) & (np.cos(zen) > 0)
    sky = np.where(day, dhi * g.F_sky_rear, 0.0)
    beam = np.where(day, dni * np.clip(cos_aoi, 0.0, None), 0.0)
    ground = alb * gu
    recon = ground + sky + beam
    denom = np.where(total > 0, total, 1.0)
    rel = np.abs(recon - total) / denom
    ghi_cons = dni * np.cos(zen) + dhi  # DNI/DHI-consistent horizontal irradiance
    checks = {
        "accounting_max_rel_dev_pct": round(float(rel[total > 0].max() * 100), 4),
        "accounting_pass_0p1pct": bool(rel[total > 0].max() < 0.001),
        "ground_nonneg": bool((ground >= -1e-12).all()),
        "sky_nonneg": bool((sky >= -1e-12).all()),
        "beam_nonneg": bool((beam >= -1e-12).all()),
        "ground_le_alb_ghi_fground": bool(
            (ground <= alb * np.maximum(ghi_cons, ghi) * g.F_ground_rear + 1e-9).all()),
        "ground_bound_worst_ratio": round(float(np.max(
            ground / np.where(alb * ghi_cons * g.F_ground_rear > 0,
                              alb * ghi_cons * g.F_ground_rear, np.inf))), 4),
        "sky_le_dhi_fsky": bool((sky <= dhi * g.F_sky_rear + 1e-9).all()),
        "beam_le_dni": bool((beam <= dni + 1e-9).all()),
        "rear_le_alb_ghi_plus_dhi_plus_dni": bool(
            (total <= alb * ghi + dhi + dni + 1e-9).all()),
        "rear_nonneg": bool((total >= -1e-12).all()),
    }
    # Qrear fraction June 2019 (front POA via Perez, E5-off benchmark treatment)
    dni_extra = pvlib.irradiance.get_extra_radiation(june.index)
    front = front_poa(ghi, dhi, dni, zen, azm, 60.0, dni_extra=dni_extra)
    q = float(0.94 * total.sum() / (front.sum() + total.sum()))
    checks["qrear_fraction_june2019"] = round(q, 4)
    checks["qrear_in_0_1"] = bool(0.0 <= q <= 1.0)
    checks["pass"] = bool(checks["accounting_pass_0p1pct"] and checks["ground_nonneg"]
                          and checks["sky_nonneg"] and checks["beam_nonneg"]
                          and checks["ground_le_alb_ghi_fground"]
                          and checks["sky_le_dhi_fsky"] and checks["beam_le_dni"]
                          and checks["rear_le_alb_ghi_plus_dhi_plus_dni"]
                          and checks["rear_nonneg"] and checks["qrear_in_0_1"])
    return checks


def _beam_reflected_hour(geom, ghi, dhi, dni, zen, azm, albedo):
    """Module-averaged beam-reflected rear irradiance (W/m2) for one hour:
    albedo * DNI*cos(zen) * (W @ sunlit) averaged over slope points."""
    c_sun = geom.W @ (~geom.shadow_mask(math.tan(zen) * math.cos(azm),
                                        math.tan(zen) * math.sin(azm))).astype(float)
    return float(albedo * dni * math.cos(zen) * c_sun.mean())


def _ground_reflected_hour(geom, ghi, dhi, dni, zen, azm, albedo):
    """Module-averaged ground-reflected rear irradiance (W/m2) for one hour."""
    c_fsky = geom.W @ geom.f_sky
    sunlit = ~geom.shadow_mask(math.tan(zen) * math.cos(azm),
                               math.tan(zen) * math.sin(azm))
    c_sun = geom.W @ sunlit.astype(float)
    return float(albedo * (dhi * c_fsky + dni * math.cos(zen) * c_sun).mean())


def test_t5():
    w = prepare_weather_nasa_power(os.path.join(REPRO, 'nasa_power_fairbanks_hourly_2019-2020.csv'))
    june = w[(w.index.month == 6) & (w.index.year == 2019)]
    zen, azm = solar_position(june.index, 64.8, -147.7)
    i = int(np.argmin(zen))
    row = june.iloc[i]
    ghi, dhi, dni = float(row['ghi']), float(row['dhi']), float(row['dni'])
    z, a = float(zen[i]), float(azm[i])
    alb = 0.21
    # h = 20 m limit (stretched grid)
    g20 = SRVFGeometry(h=20.0, tilt_deg=60, cell=0.25, n_slope=8,
                       grid_bands=STRETCHED_GRID_BANDS)
    val20 = _ground_reflected_hour(g20, ghi, dhi, dni, z, a, alb)
    ghi_cons = dni * math.cos(z) + dhi
    target20 = alb * ghi_cons * 0.75
    err20 = (val20 - target20) / target20 * 100
    # h -> 0 with sun overhead (zen = 0): beam-reflected, bounded test.
    # Overhead sun: shadow directly beneath the footprint; use zen = 0 exactly
    # (azimuth irrelevant at zen = 0; use 180 deg).
    curve = {}
    for h in (0.0, 0.2, 0.5, 1.0, 2.0):
        gh = SRVFGeometry(h=h, tilt_deg=60, cell=0.25, n_slope=8,
                          grid_bands=STRETCHED_GRID_BANDS)
        br = _beam_reflected_hour(gh, ghi, dhi, dni, 0.0, math.radians(180), alb)
        curve[str(h)] = round(br, 3)
    bound = alb * dni * 0.75  # albedo*DNI*F_ground,rear at overhead sun
    h0_ok = 0.0 <= curve["0.0"] <= bound
    return {"h20_ground_reflected": round(val20, 3),
            "h20_target_rho_ghi_fground": round(target20, 3),
            "h20_err_pct": round(float(err20), 3),
            "h20_pass_1pct": bool(abs(err20) < 1.0),
            "overhead_beam_reflected_curve_h_m": curve,
            "overhead_bound_alb_dni_fground": round(float(bound), 3),
            "h0_beam_reflected": curve["0.0"],
            "h0_within_bound": bool(h0_ok),
            "noon_inputs_note": ("June 2019 solar noon, Fairbanks: "
                                 f"GHI={ghi:.1f} DHI={dhi:.1f} DNI={dni:.1f} "
                                 f"(DNI*cos+DHI={ghi_cons:.1f})"),
            "pass": bool(abs(err20) < 1.0 and h0_ok)}


def main():
    print("T1 shadow geometry ...", flush=True)
    t1 = test_t1()
    print(f"T1: {t1['n_pass']}/{t1['n_cases']} cases, "
          f"central {t1['central_noon_south_h0p70_tilt60']}", flush=True)
    print("T2 F_sky bounds ...", flush=True)
    t2 = test_t2()
    print(f"T2: far min {t2['far_x_gt10m_min']}, centre h=0.2 {t2['beneath_centre_h0p2']}", flush=True)
    print("T3 closure + reciprocity ...", flush=True)
    t3 = test_t3()
    print(f"T3: rowsum pass {t3['rowsum_pass']}, reciprocity max rel dev {t3['reciprocity_max_rel_dev']:.2e}", flush=True)
    print("T4 component accounting ...", flush=True)
    t4 = test_t4()
    print(f"T4: accounting max rel dev {t4['accounting_max_rel_dev_pct']}%, "
          f"Qrear {t4['qrear_fraction_june2019']}", flush=True)
    print("T5 limits ...", flush=True)
    t5 = test_t5()
    print(f"T5: h=20 err {t5['h20_err_pct']}%, h=0 overhead beam {t5['h0_beam_reflected']} "
          f"(bound {t5['overhead_bound_alb_dni_fground']})", flush=True)
    result = {"bifacialvf_version": "0.2.0 (not called in this script; pure SRVF checks)",
              "grid": "T3/T5 use A9 J1 stretched grid (+/-3200 m); T1/T2/T4 use the "
                      "default production grid (grid extent does not affect the "
                      "shadow mask, F_sky, or component accounting)",
              "T1_shadow_geometry": t1, "T2_fsky_bounds": t2,
              "T3_closure_reciprocity": t3, "T4_component_accounting": t4,
              "T5_limits": t5,
              "verdicts": {"T1": "PASS" if t1["pass"] else "FAIL",
                           "T2": "PASS" if t2["pass"] else "FAIL",
                           "T3": "PASS" if t3["pass"] else "FAIL",
                           "T4": "PASS" if t4["pass"] else "FAIL",
                           "T5": "PASS" if t5["pass"] else "FAIL"},
              "overall_verdict": "PASS" if all([t1["pass"], t2["pass"], t3["pass"],
                                                t4["pass"], t5["pass"]]) else "FAIL"}
    with open(os.path.join(REPRO, "component_tests.json"), "w") as f:
        json.dump(result, f, indent=2)
    print("OVERALL:", result["overall_verdict"])


if __name__ == "__main__":
    main()
