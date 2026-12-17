"""D0b RE-RUN under A9 J1 (stretched production grid).

Same D0b design as d0_isolation.py (A5 F1 + A6 G1 + A7 H1 + A8 I1), but
every SRVFGeometry is built with grid_bands=STRETCHED_GRID_BANDS
(+/-3200 m, srvf.py A9 J1) instead of the production +/-12 m grid.
Adds: domain/refinement sensitivity (A9 residual risk) — the key D0b
cells re-run on +/-1600 m and +/-6400 m stretched grids; a production-grid
contrast (same cells, old grid) to show the J1 effect; capture of the
bifacialvf tan(0) RuntimeWarning count and finite-value checks.
No post-hoc rescaling of any component anywhere.

Run: ./venv/bin/python repro/d0_rerun.py
Outputs: repro/d0_rerun.json, repro/d0_rerun.md

D0a: front-reflected term — established zero on this grid (benchmark
interior vs single identical, max diff 0.00 pp; rowType single has no
PV-reflected loop in vf.py). No further work.
D0b: SRVF rear at the 60 deg cells with bifacialvf's segment-by-segment AOI
treatment applied (harmonized.py) vs bifacialvf low-level rear with
identical unshaded ground arrays. If the 60 deg gap closes to within +/-5%,
AOI is the identified source.
D0c: if after D0b more than 5% remains unexplained at any 60 deg cell,
Part B fails and the pipeline stops.

Also: identity checks (A6 G1 i, A7 H1 ii/iii, A8 I1 horizon), the A6 G1
component check at the three probe cells, and a stretched-grid control
that quantifies the production-grid ground truncation (W row sum vs
unobstructed F_ground,rear) as a diagnostic.

Run: ./venv/bin/python repro/d0_rerun.py
Outputs: repro/d0_rerun.json, repro/d0_isolation.md
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from srvf import SRVFGeometry, solar_position, STRETCHED_GRID_BANDS, stretched_bands
from harmonized import (SEG_AOI_GLASS, harmonized_rear, harmonized_rear_noaoi,
                        bvf_shade_factors, bvf_back_hourly, sky_factors,
                        perez_sky_beam, seg_weight)
import benchmark as bm

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
REPRO = os.path.join(BASE, 'repro')
L = 1.65


def uncorrected_rear_limit(geom, ghi, dhi, dni, zen, azm, albedo):
    """SRVF rear in the Part B limit (shadow OFF, F_sky=1), no AOI.

    ground = albedo*(DNI*cos(zen)+DHI) * mean W row sum;
    sky = DHI*F_sky,rear; beam = DNI*max(0, cos AOI_rear).
    """
    wsum = geom.W.sum(axis=1).mean()
    cos_aoi = (np.sin(zen) * np.cos(azm) * geom.n_rear[0]
               + np.cos(zen) * geom.n_rear[2])
    day = (ghi > 0) & (np.cos(zen) > 0)
    ground = np.where(day, albedo * (dni * np.cos(zen) + dhi) * wsum, 0.0)
    sky = np.where(day, dhi * geom.F_sky_rear, 0.0)
    beam = np.where(day, dni * np.clip(cos_aoi, 0.0, None), 0.0)
    return {"ground": ground, "sky": sky, "beam": beam,
            "total": ground + sky + beam, "w_row_sum_mean": float(wsum)}


def cell_run(site, hL, tilt, alb, weather, lat, lon, bands=None):
    if bands is None:
        bands = STRETCHED_GRID_BANDS  # A9 J1 production grid
    zen, azm = solar_position(weather.index, lat, lon)
    ghi = weather['ghi'].values
    dhi = weather['dhi'].values
    dni = weather['dni'].values
    geom = SRVFGeometry(h=hL * L, tilt_deg=tilt, mode_2d=True, row_half=38.0,
                        ground_half=12.0, ground_y_half=38.0, cell=0.25, n_slope=8,
                        grid_bands=bands)
    psh, msh = bvf_shade_factors(tilt, hL, zen, azm)
    harm = harmonized_rear(geom, ghi, dhi, dni, zen, azm, alb, pvbacksh=psh)
    unco = uncorrected_rear_limit(geom, ghi, dhi, dni, zen, azm, alb)
    bvf = bvf_back_hourly(tilt, hL, dni, dhi, alb, zen, azm, psh, msh)
    q_harm = float(harm["total"].sum())
    q_unco = float(unco["total"].sum())
    q_bvf = float(bvf.sum())
    return {
        "site": site, "h_over_L": hL, "tilt": tilt, "albedo": alb,
        "qrear_srvf_harmonized": round(q_harm, 3),
        "qrear_srvf_uncorrected_limit": round(q_unco, 3),
        "qrear_bvf_lowlevel": round(q_bvf, 3),
        "diff_harmonized_pct": round((q_harm - q_bvf) / q_bvf * 100, 2),
        "diff_uncorrected_pct": round((q_unco - q_bvf) / q_bvf * 100, 2),
        "pass_5pct": bool(abs((q_harm - q_bvf) / q_bvf * 100) <= 5.0),
        "pvbacksh_max": round(float(psh.max()), 4),
        "w_row_sum_mean": round(unco["w_row_sum_mean"], 4),
        "f_ground_rear": round(float(geom.F_ground_rear), 4),
        "w_rowsum_deficit_pct": round((unco["w_row_sum_mean"] / geom.F_ground_rear - 1) * 100, 2),
        "harm_ground": round(float(harm["ground"].sum()), 3),
        "harm_sky": round(float(harm["sky"].sum()), 3),
        "harm_beam": round(float(harm["beam"].sum()), 3),
        "bvf_ground_share_note": "see component check",
    }


def component_check(weather, lat, lon, tilt):
    """A6 G1 component check at one probe cell (Fairbanks June, h/L 0.42,
    albedo 0.20) via the registered input-zeroing protocol."""
    hL, alb = 0.42, 0.20
    zen, azm = solar_position(weather.index, lat, lon)
    ghi = weather['ghi'].values
    dhi = weather['dhi'].values
    dni = weather['dni'].values
    geom = SRVFGeometry(h=hL * L, tilt_deg=tilt, mode_2d=True, row_half=38.0,
                        ground_half=12.0, ground_y_half=38.0, cell=0.25, n_slope=8,
                        grid_bands=STRETCHED_GRID_BANDS)
    psh, msh = bvf_shade_factors(tilt, hL, zen, azm)
    out = {}
    for label, (dni_z, dhi_z, alb_z) in {
        "DNI=0_sky+ground-diffuse": (np.zeros_like(dni), dhi, alb),
        "albedo=0_sky+beam": (dni, dhi, 0.0),
        "DHI=0_beam+ground-beam": (dni, np.zeros_like(dhi), alb),
    }.items():
        ghi_z = dni_z * np.cos(zen) + dhi_z
        harm = harmonized_rear(geom, ghi_z, dhi_z, dni_z, zen, azm, alb_z,
                               pvbacksh=psh)
        bvf = bvf_back_hourly(tilt, hL, dni_z, dhi_z, alb_z, zen, azm, psh, msh)
        qh, qb = float(harm["total"].sum()), float(bvf.sum())
        out[label] = {
            "srvf_harmonized": round(qh, 3), "bvf_lowlevel": round(qb, 3),
            "diff_pct": round((qh - qb) / qb * 100, 2) if qb > 0 else None,
            "srvf_ground": round(float(harm["ground"].sum()), 3),
            "srvf_sky": round(float(harm["sky"].sum()), 3),
            "srvf_beam": round(float(harm["beam"].sum()), 3),
        }
    return out


def identity_checks(weather, lat, lon):
    """A6 G1 (i), A7 H1 (ii)/(iii), A8 I1 horizon identities."""
    zen, azm = solar_position(weather.index, lat, lon)
    ghi = weather['ghi'].values
    dhi = weather['dhi'].values
    dni = weather['dni'].values
    res = {}
    # (i-ground) segment partition: W_seg sums = W row sums, per slope point.
    for tilt in (10, 30, 60):
        geom = SRVFGeometry(h=0.70, tilt_deg=tilt, mode_2d=True, row_half=38.0,
                            ground_half=12.0, ground_y_half=38.0, cell=0.25, n_slope=8,
                        grid_bands=STRETCHED_GRID_BANDS)
        w_seg, w_seg_3d = geom.ground_segments()
        dev = np.abs(w_seg.sum(axis=1) - geom.W.sum(axis=1))
        dev3 = np.abs(w_seg_3d.sum(axis=1) - geom.W.sum(axis=1))
        res[f"partition_tilt{tilt}"] = {
            "max_abs_dev": float(dev.max()),
            "max_abs_dev_3d_variant": float(dev3.max()),
            "w_rowsum_mean": float(geom.W.sum(axis=1).mean()),
            "f_ground_rear": float(geom.F_ground_rear),
            "rowsum_deficit_pct": round((geom.W.sum(axis=1).mean() / geom.F_ground_rear - 1) * 100, 2),
        }
        # sky telescoping identity (ii): sum w_j = F_sky,rear
        sf = sky_factors(tilt)
        res[f"sky_identity_tilt{tilt}"] = {
            "sum_w": sf["f_sky"], "F_sky_rear": float(geom.F_sky_rear),
            "dev": abs(sf["f_sky"] - float(geom.F_sky_rear)),
            "hor_frac_F2DHI": round(sf["hor_frac"], 4),
            "hor_segments": list(sf["hor_segments"]),
        }
    # (i-full) AOI=1 segment sum vs SRVF uncorrected rear (Perez redistribution)
    # and (iii) beam identity via DHI=0/albedo=0 at probe cells.
    full = {}
    for tilt in (10, 30, 60):
        geom = SRVFGeometry(h=0.42 * L, tilt_deg=tilt, mode_2d=True, row_half=38.0,
                            ground_half=12.0, ground_y_half=38.0, cell=0.25, n_slope=8,
                        grid_bands=STRETCHED_GRID_BANDS)
        psh, msh = bvf_shade_factors(tilt, 0.42, zen, azm)
        alb = 0.20
        noaoi = harmonized_rear_noaoi(geom, ghi, dhi, dni, zen, azm, alb)
        unco = uncorrected_rear_limit(geom, ghi, dhi, dni, zen, azm, alb)
        q_noaoi = float(noaoi["total"].sum())
        q_unco = float(unco["total"].sum())
        # ground-only identity (AOI=1 ground vs uncorrected ground)
        g_noaoi = float(noaoi["ground"].sum())
        g_unco = float(unco["ground"].sum())
        # (iii): DHI=0, albedo=0 -> beam only, both sides
        harm_b = harmonized_rear(geom, dni * np.cos(zen), np.zeros_like(dhi),
                                 dni, zen, azm, 0.0, pvbacksh=psh)
        bvf_b = bvf_back_hourly(tilt, 0.42, dni, np.zeros_like(dhi), 0.0,
                                zen, azm, psh, msh)
        qb_h, qb_b = float(harm_b["total"].sum()), float(bvf_b.sum())
        full[f"tilt{tilt}"] = {
            "aoi1_segment_total": round(q_noaoi, 3),
            "uncorrected_total": round(q_unco, 3),
            "aoi1_minus_uncorrected_pct": round((q_noaoi - q_unco) / q_unco * 100, 2),
            "aoi1_ground": round(g_noaoi, 3), "uncorrected_ground": round(g_unco, 3),
            "ground_identity_diff_pct": round((g_noaoi - g_unco) / g_unco * 100, 3),
            "beam_only_srvf": round(qb_h, 3), "beam_only_bvf": round(qb_b, 3),
            "beam_identity_diff_pct": round((qb_h - qb_b) / qb_b * 100, 3) if qb_b > 0 else None,
        }
    res["full_rear_and_beam"] = full
    return res


def stretched_grid_control():
    """Diagnostic control: W row sums on the stretched grid (A3 D1 h->inf
    grid) at the D0 geometries — quantifies production-grid truncation."""
    bands = [(12, 0.25), (50, 1.0), (200, 4.0), (800, 16.0), (3200, 64.0)]
    out = {}
    for tilt, h in [(60, 0.40), (60, 0.70), (60, 1.00), (30, 0.70), (10, 0.70)]:
        g = SRVFGeometry(h=h, tilt_deg=tilt, mode_2d=True, row_half=38.0,
                         ground_half=12.0, ground_y_half=38.0, cell=0.25,
                         n_slope=8, grid_bands=bands)  # control already stretched
        rs = float(g.W.sum(axis=1).mean())
        out[f"tilt{tilt}_h{h}"] = {
            "w_rowsum_mean": round(rs, 4), "f_ground_rear": float(g.F_ground_rear),
            "deficit_pct": round((rs / g.F_ground_rear - 1) * 100, 2),
        }
    return out


def production_grid_contrast():
    """W row sums on the OLD production grid (+/-12 m x / +/-38 m y) at the
    same geometries — the J1 contrast: shows what the stretched grid fixed."""
    out = {}
    for tilt, h in [(60, 0.40), (60, 0.70), (60, 1.00), (30, 0.70), (10, 0.70)]:
        g = SRVFGeometry(h=h, tilt_deg=tilt, mode_2d=True, row_half=38.0,
                         ground_half=12.0, ground_y_half=38.0, cell=0.25,
                         n_slope=8)
        rs = float(g.W.sum(axis=1).mean())
        out[f"tilt{tilt}_h{h}"] = {
            "w_rowsum_mean": round(rs, 4), "f_ground_rear": float(g.F_ground_rear),
            "deficit_pct": round((rs / g.F_ground_rear - 1) * 100, 2),
        }
    return out


TAN0_COUNT = 0


def main():
    global TAN0_COUNT
    import warnings as _warnings
    _warnings.simplefilter("always")
    with _warnings.catch_warnings(record=True) as _w:
        _run_main()
        TAN0_COUNT = sum(1 for x in _w if "divide by zero" in str(x.message))
        print(f"tan(0) divide-by-zero warnings captured (vf.py:300): {TAN0_COUNT}")
        # _run_main() wrote the JSON before this count existed; patch it in.
        _p = os.path.join(REPRO, "d0_rerun.json")
        _d = json.load(open(_p))
        _d["tan0_warning_count"] = TAN0_COUNT
        json.dump(_d, open(_p, "w"), indent=2)


def _run_main():
    fb_weather, fb_lat, fb_lon, _, _ = bm.load_fairbanks_june()
    sg_weather, sg_lat, sg_lon, _, _ = bm.load_singapore_june()
    sites = {"fairbanks": (fb_weather, fb_lat, fb_lon),
             "singapore": (sg_weather, sg_lat, sg_lon)}
    cells = []
    for site, (weather, lat, lon) in sites.items():
        for hL in (0.24, 0.42, 0.61):
            for alb in (0.20, 0.50, 0.85):
                rec = cell_run(site, hL, 60, alb, weather, lat, lon)
                cells.append(rec)
                print(f"D0b {site} h/L={hL} alb={alb}: harm {rec['qrear_srvf_harmonized']:.1f} "
                      f"vs bvf {rec['qrear_bvf_lowlevel']:.1f} "
                      f"({rec['diff_harmonized_pct']:+.2f}%) unco {rec['diff_uncorrected_pct']:+.2f}% "
                      f"{'PASS' if rec['pass_5pct'] else 'FAIL'}", flush=True)
    n_pass = sum(c["pass_5pct"] for c in cells)
    print(f"D0b 60deg: {n_pass}/{len(cells)} within +/-5%")
    max_rowsum_def = max(abs(c["w_rowsum_deficit_pct"]) for c in cells)
    print(f"row-sum check (A9 J1, <=0.5%): max |deficit| = {max_rowsum_def:.2f}%")
    # --- Domain / refinement sensitivity (A9 residual risk) ---
    # Key cells: worst D0 cell (SG 0.61/0.85), worst Fairbanks cell
    # (FB 0.61/0.85), reference cell (FB 0.42/0.20), mildest cell (SG 0.24/0.20).
    # Each re-run on +/-1600 m and +/-6400 m stretched grids; the diff must
    # stay within +/-5% AND move little vs the +/-3200 m value (grid-independent).
    print("domain sensitivity ...", flush=True)
    sens = []
    for site, hL, alb in [("singapore", 0.61, 0.85), ("fairbanks", 0.61, 0.85),
                          ("fairbanks", 0.42, 0.20), ("singapore", 0.24, 0.20)]:
        weather, lat, lon = sites[site]
        base = next(c for c in cells if c["site"] == site and c["h_over_L"] == hL
                    and c["albedo"] == alb)
        for half in (1600, 6400):
            rec = cell_run(site, hL, 60, alb, weather, lat, lon,
                           bands=stretched_bands(half))
            rec["grid_half_m"] = half
            rec["diff_vs_3200m_pp"] = round(rec["diff_harmonized_pct"] - base["diff_harmonized_pct"], 2)
            sens.append(rec)
            print(f"sens {site} h/L={hL} alb={alb} +-{half}m: "
                  f"{rec['diff_harmonized_pct']:+.2f}% (vs 3200m {rec['diff_vs_3200m_pp']:+.2f} pp) "
                  f"{'PASS' if rec['pass_5pct'] else 'FAIL'}", flush=True)
    print("production-grid contrast ...", flush=True)
    prod = production_grid_contrast()
    print("identity checks ...", flush=True)
    ident = identity_checks(fb_weather, fb_lat, fb_lon)
    print("component checks ...", flush=True)
    comp = {}
    for tilt in (10, 30, 60):
        comp[f"tilt{tilt}"] = component_check(fb_weather, fb_lat, fb_lon, tilt)
        print(f"component tilt {tilt}: " +
              "; ".join(f"{k}: {v['diff_pct']:+.2f}%" for k, v in comp[f"tilt{tilt}"].items()),
              flush=True)
    print("stretched-grid control ...", flush=True)
    stretch = stretched_grid_control()
    result = {
        "d0a_front_reflected": "zero on this grid (benchmark interior vs single identical, max diff 0.00 pp; rowType single has no PV-reflected loop in vf.py)",
        "seg_aoi_glass_first5": [round(float(x), 6) for x in SEG_AOI_GLASS[:5]],
        "seg_aoi_glass_len": int(len(SEG_AOI_GLASS)),
        "cells_60deg": cells,
        "n_pass_60deg": n_pass, "n_cells_60deg": len(cells),
        "d0_verdict": "PASS" if n_pass == len(cells) else "FAIL",
        "d0c": ("Part B proceeds" if n_pass == len(cells)
                else "STOP: >5% remains unexplained at a 60deg cell; Part B fails, pipeline stops"),
        "identity_checks": ident,
        "component_checks_probe": comp,
        "stretched_grid_control": stretch,
        "production_grid_contrast": prod,
        "domain_sensitivity": sens,
        "domain_sensitivity_verdict": ("PASS" if all(r["pass_5pct"] and abs(r["diff_vs_3200m_pp"]) <= 0.5 for r in sens) else "FAIL"),
        "rowsum_check_max_abs_deficit_pct": max_rowsum_def,
        "rowsum_check_pass_0p5pct": bool(max_rowsum_def <= 0.5),
        "tan0_warning_count": TAN0_COUNT,
        "finite_value_check": "all monthly Qrear values finite" if all(np.isfinite(c["qrear_srvf_harmonized"]) and np.isfinite(c["qrear_bvf_lowlevel"]) for c in cells) else "NON-FINITE VALUE FOUND",
        "bifacialvf_version": "0.2.0",
        "bvf_output_source": "low-level getBackSurfaceIrradiances (rowType single, glass, frontReflected=0); NEVER GTIbackBroadBand",
        "grid": "A9 J1 stretched grid, bands to +/-3200 m (srvf.STRETCHED_GRID_BANDS); explicit integration, no post-hoc ground rescaling",
    }
    with open(os.path.join(REPRO, "d0_rerun.json"), "w") as f:
        json.dump(result, f, indent=2)
    print("D0 verdict:", result["d0_verdict"], "|", result["d0c"])


if __name__ == "__main__":
    main()
