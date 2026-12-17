"""New benchmark, A4 E2 as replaced by A5 F2/F3 + A6 G2/G3 + A7/A8.

Part A (A5 F3 + A6 G3): front POA with the ground-reflected component
excluded on both sides (beam + sky diffuse only, pre-IAM incident
components), SRVF (pvlib Perez) vs bifacialvf (Marion perezComp), within
+/-2% on the 54-cell grid. The front ground-reflected component is
reported separately per cell (diagnostic, not pass/fail).

A9 J1: 60-deg Part B cells are read from repro/d0_rerun.json (stretched
grid); 10/30-deg Part B cells are computed here with the same stretched
grid (srvf.STRETCHED_GRID_BANDS, +/-3200 m). bifacialvf 0.2.0, low-level
getBackSurfaceIrradiances, NEVER GTIbackBroadBand.

Part B (A5 F2 + A6 G2): harmonized common-component rear irradiance —
SRVF with the G1 segment-wise AOI treatment (harmonized.py) vs bifacialvf
called at low level with identical unshaded ground arrays — monthly Qrear
within +/-5% on the 54-cell grid. Components: (i) ground-reflected beam +
diffuse, shadow OFF, F_sky = 1; (ii) rear sky diffuse (Perez iso + horizon);
(iii) rear beam (+ circumsolar), all with the same AOI treatment.
Front-reflected term excluded on both sides (zero on this grid, D0a).
E5 is DISABLED during Part B (front treatment is the benchmark's; Part B
compares rear only, which does not depend on the front ground term).

60 deg cells are read from repro/d0_isolation.json (same code path);
10/30 deg cells are computed here. If any cell fails either part, the
benchmark fails and the pipeline stops.

Run: ./venv/bin/python repro/benchmark_new.py
Outputs: repro/benchmark_new.json, repro/benchmark_new.md
"""
import json
import math
import os
import sys

import numpy as np
import pvlib

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from srvf import SRVFGeometry, solar_position, STRETCHED_GRID_BANDS
from harmonized import harmonized_rear, bvf_shade_factors, bvf_back_hourly
from bifacialvf.sun import perezComp, sunIncident
import benchmark as bm

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
REPRO = os.path.join(BASE, 'repro')
L = 1.65


def front_preiam_srvf(weather, lat, lon, tilt):
    """pvlib Perez front POA, beam + sky diffuse only (ground excluded)."""
    zen, azm = solar_position(weather.index, lat, lon)
    dni_extra = pvlib.irradiance.get_extra_radiation(weather.index)
    res = pvlib.irradiance.get_total_irradiance(
        surface_tilt=tilt, surface_azimuth=180.0,
        solar_zenith=np.degrees(zen), solar_azimuth=np.degrees(azm),
        dni=weather['dni'].values, ghi=weather['ghi'].values,
        dhi=weather['dhi'].values, dni_extra=dni_extra, model='perez')
    # pvlib 0.16.1 returns a dict here; poa_direct/poa_sky_diffuse are
    # ndarrays while poa_global is a Series — np.asarray handles both.
    poa = np.asarray(res['poa_direct']) + np.asarray(res['poa_sky_diffuse'])
    night_nan = np.isnan(poa) & (weather['ghi'].values <= 0)
    day_nan = np.isnan(poa) & (weather['ghi'].values > 0)
    if day_nan.any():
        raise ValueError('Perez NaN at daytime hours (SRVF front)')
    poa = np.where(night_nan, 0.0, poa)
    ground = np.asarray(res['poa_ground_diffuse'])  # pvlib default albedo 0.25
    return np.clip(poa, 0.0, None), np.clip(np.where(night_nan, 0.0, ground), 0.0, None), zen, azm


def front_preiam_bvf2(weather, lat, lon, tilt, albedo):
    zen, azm = solar_position(weather.index, lat, lon)
    dni = weather['dni'].values
    dhi = weather['dhi'].values
    out = np.zeros(len(weather))
    grd = np.zeros(len(weather))
    for t in range(len(weather)):
        if np.cos(zen[t]) <= 0 and dhi[t] <= 0:
            continue
        inc, tiltr, _ = sunIncident(0, float(tilt), 180.0, 45.0, zen[t], azm[t])
        poa, iso, circ, horiz, grd_dif, beam = perezComp(
            float(dni[t]), float(dhi[t]), float(albedo), inc, tiltr, zen[t])
        out[t] = beam + iso + circ + horiz
        grd[t] = grd_dif
    return out, grd


def part_b_cell(site, hL, tilt, alb, weather, lat, lon):
    zen, azm = solar_position(weather.index, lat, lon)
    ghi = weather['ghi'].values
    dhi = weather['dhi'].values
    dni = weather['dni'].values
    geom = SRVFGeometry(h=hL * L, tilt_deg=tilt, mode_2d=True, row_half=38.0,
                        ground_half=12.0, ground_y_half=38.0, cell=0.25, n_slope=8,
                        grid_bands=STRETCHED_GRID_BANDS)  # A9 J1
    psh, msh = bvf_shade_factors(tilt, hL, zen, azm)
    harm = harmonized_rear(geom, ghi, dhi, dni, zen, azm, alb, pvbacksh=psh)
    bvf = bvf_back_hourly(tilt, hL, dni, dhi, alb, zen, azm, psh, msh)
    q_h, q_b = float(harm["total"].sum()), float(bvf.sum())
    return {"site": site, "h_over_L": hL, "tilt": tilt, "albedo": alb,
            "qrear_srvf_harmonized": round(q_h, 3),
            "qrear_bvf_lowlevel": round(q_b, 3),
            "diff_pct": round((q_h - q_b) / q_b * 100, 2),
            "pass": bool(abs((q_h - q_b) / q_b * 100) <= 5.0)}


def main():
    fb_weather, fb_lat, fb_lon, _, _ = bm.load_fairbanks_june()
    sg_weather, sg_lat, sg_lon, _, _ = bm.load_singapore_june()
    sites = {"fairbanks": (fb_weather, fb_lat, fb_lon),
             "singapore": (sg_weather, sg_lat, sg_lon)}
    # ---- Part A ----
    part_a = []
    for site, (weather, lat, lon) in sites.items():
        for hL in (0.24, 0.42, 0.61):
            for tilt in (10, 30, 60):
                for alb in (0.20, 0.50, 0.85):
                    f_s, g_s, _, _ = front_preiam_srvf(weather, lat, lon, tilt)
                    f_b, g_b = front_preiam_bvf2(weather, lat, lon, tilt, alb)
                    qs, qb = float(f_s.sum()), float(f_b.sum())
                    d = (qs - qb) / qb * 100
                    part_a.append({
                        "site": site, "h_over_L": hL, "tilt": tilt, "albedo": alb,
                        "front_preiam_srvf": round(qs, 3),
                        "front_preiam_bvf": round(qb, 3),
                        "diff_pct": round(d, 2),
                        "pass_2pct": bool(abs(d) <= 2.0),
                        "front_ground_srvf_pvlib_alb025": round(float(g_s.sum()), 3),
                        "front_ground_bvf_perez": round(float(g_b.sum()), 3),
                    })
                    print(f"PartA {site} h/L={hL} t={tilt} a={alb}: "
                          f"{qs:.1f} vs {qb:.1f} ({d:+.2f}%) "
                          f"{'PASS' if abs(d) <= 2.0 else 'FAIL'}", flush=True)
    n_a = sum(r["pass_2pct"] for r in part_a)
    print(f"Part A: {n_a}/{len(part_a)} within +/-2%")
    # ---- Part B ----
    # 60-deg cells from the A9 D0b re-run (stretched grid); fall back to the
    # original D0 file only if the re-run has not been written (never the case
    # in the approved pipeline order — D0b re-run precedes this script).
    _d0_path = os.path.join(REPRO, "d0_rerun.json")
    if not os.path.exists(_d0_path):
        _d0_path = os.path.join(REPRO, "d0_isolation.json")
    d0 = json.load(open(_d0_path))
    d0_source = os.path.basename(_d0_path)
    part_b = []
    for c in d0["cells_60deg"]:
        part_b.append({"site": c["site"], "h_over_L": c["h_over_L"], "tilt": 60,
                       "albedo": c["albedo"],
                       "qrear_srvf_harmonized": c["qrear_srvf_harmonized"],
                       "qrear_bvf_lowlevel": c["qrear_bvf_lowlevel"],
                       "diff_pct": c["diff_harmonized_pct"],
                       "pass": c["pass_5pct"]})
    for site, (weather, lat, lon) in sites.items():
        for hL in (0.24, 0.42, 0.61):
            for tilt in (10, 30):
                for alb in (0.20, 0.50, 0.85):
                    rec = part_b_cell(site, hL, tilt, alb, weather, lat, lon)
                    part_b.append(rec)
                    print(f"PartB {site} h/L={hL} t={tilt} a={alb}: "
                          f"{rec['qrear_srvf_harmonized']:.1f} vs {rec['qrear_bvf_lowlevel']:.1f} "
                          f"({rec['diff_pct']:+.2f}%) {'PASS' if rec['pass'] else 'FAIL'}",
                          flush=True)
    n_b = sum(r["pass"] for r in part_b)
    print(f"Part B: {n_b}/{len(part_b)} within +/-5%")
    result = {"bifacialvf_version": "0.2.0",
              "bvf_output_source": "Part B: low-level getBackSurfaceIrradiances (rowType single, glass, frontReflected=0); Part A: Marion perezComp via bifacialvf.sun; NEVER GTIbackBroadBand",
              "grid": "A9 J1 stretched grid, bands to +/-3200 m (srvf.STRETCHED_GRID_BANDS); explicit integration, no post-hoc ground rescaling",
              "d0_60deg_source": d0_source,
              "part_a": part_a, "part_a_pass": n_a, "part_a_n": len(part_a),
              "part_a_verdict": "PASS" if n_a == len(part_a) else "FAIL",
              "part_b": part_b, "part_b_pass": n_b, "part_b_n": len(part_b),
              "part_b_verdict": "PASS" if n_b == len(part_b) else "FAIL",
              "overall_verdict": "PASS" if (n_a == len(part_a) and n_b == len(part_b)) else "FAIL"}
    with open(os.path.join(REPRO, "benchmark_new.json"), "w") as f:
        json.dump(result, f, indent=2)
    _write_md(result)
    print("OVERALL:", result["overall_verdict"])


def _write_md(result):
    lines = []
    lines.append("# New benchmark — Parts A and B (A5 F3/F2 + A6 G3/G2, A9 J1)")
    lines.append("")
    lines.append("**bifacialvf 0.2.0.** Part B output source: low-level "
                 "`getBackSurfaceIrradiances` (rowType single, glass, "
                 "frontReflected = 0); NEVER `GTIbackBroadBand` (Marion-Perez "
                 "rear POA). Part A output source: Marion `perezComp` via "
                 "`bifacialvf.sun`. Grid: A9 J1 stretched grid, bands to "
                 "+/-3200 m; explicit integration, no post-hoc ground rescaling.")
    lines.append("")
    lines.append(f"**Overall verdict: {result['overall_verdict']}** — "
                 f"Part A {result['part_a_pass']}/{result['part_a_n']} within +/-2%; "
                 f"Part B {result['part_b_pass']}/{result['part_b_n']} within +/-5%. "
                 f"60-deg Part B cells from `{result['d0_60deg_source']}`.")
    lines.append("")
    lines.append("## Part A — front pre-IAM (beam + sky diffuse), +/-2%")
    lines.append("")
    lines.append("| site | h/L | tilt | albedo | SRVF | bifacialvf | diff | verdict |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for r in result["part_a"]:
        lines.append(f"| {r['site']} | {r['h_over_L']} | {r['tilt']} | {r['albedo']} | "
                     f"{r['front_preiam_srvf']:.1f} | {r['front_preiam_bvf']:.1f} | "
                     f"{r['diff_pct']:+.2f}% | {'PASS' if r['pass_2pct'] else 'FAIL'} |")
    lines.append("")
    lines.append("Front ground-reflected component per cell (diagnostic, not "
                 "pass/fail): SRVF column is pvlib's ground term at fixed "
                 "albedo 0.25; bifacialvf column is the Perez ground term at "
                 "the cell albedo — they intentionally differ after E5.")
    lines.append("")
    lines.append("| site | h/L | tilt | albedo | ground SRVF (alb 0.25) | ground bifacialvf |")
    lines.append("|---|---|---|---|---|---|")
    for r in result["part_a"]:
        lines.append(f"| {r['site']} | {r['h_over_L']} | {r['tilt']} | {r['albedo']} | "
                     f"{r['front_ground_srvf_pvlib_alb025']:.1f} | {r['front_ground_bvf_perez']:.1f} |")
    lines.append("")
    lines.append("## Part B — harmonized rear Qrear, +/-5%")
    lines.append("")
    lines.append("| site | h/L | tilt | albedo | SRVF harmonized | bifacialvf low-level | diff | verdict |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for r in result["part_b"]:
        lines.append(f"| {r['site']} | {r['h_over_L']} | {r['tilt']} | {r['albedo']} | "
                     f"{r['qrear_srvf_harmonized']:.1f} | {r['qrear_bvf_lowlevel']:.1f} | "
                     f"{r['diff_pct']:+.2f}% | {'PASS' if r['pass'] else 'FAIL'} |")
    lines.append("")
    lines.append("E5 was DISABLED during Part B (front treatment is the "
                 "benchmark's; Part B compares rear only). Front-reflected "
                 "term excluded on both sides (zero by construction, "
                 "rowType single).")
    lines.append("")
    with open(os.path.join(REPRO, "benchmark_new.md"), "w") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    main()
