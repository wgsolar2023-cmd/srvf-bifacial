"""Pike validation — H1 (gain) / H2 (Qrear) on the dense h grid (A1 + A2 C4
+ A3 D2), with the E5-corrected front POA.

Design (registered):
- 10 Pike months (day masks from repro/pike2021_validation_data.csv),
  NASA POWER hourly weather, tilt 60 deg, 3D row, monthly measured albedo,
  BF = 0.94 central, Faiman temperature model, measured gammas
  (-0.28 / -0.42 %/degC), P_flash 288/251 W, Enphase IQ6+ clipping 290 W AC.
- H1: monthly gain RMSE <= 3 pp, |bias| <= 2 pp, coverage >= 8/10.
  H2: same criteria for the Qrear fraction (Eq.4 as printed).
  Criteria evaluated at EVERY h in {0.40, 0.50, 0.60, 0.70, 0.80, 0.90,
  1.00} m (central other inputs). Unconditional iff all 7 h pass both
  H1 and H2; conditional on a contiguous sub-range otherwise; fail if no
  h passes. NOTHING is tuned to the validation targets.
- Predictive interval (A1): min-max over the full factorial corner runs
  (BF [0.89, 0.99] x h [0.40, 1.00] x albedo +/-0.05 x GHI scale
  [0.95, 1.05]) plus the central run (h = 0.70, BF 0.94, central albedo,
  GHI 1.0). Coverage = measured value inside the interval.
- pvBackSH check (A9 watch item): Pike is a 60-deg site with summer
  morning/evening sun in the north; examine hours with pvBackSH = 1.0
  (June 2019 + March 2020, h = 0.70 m) — how much rear-beam energy is at
  stake, and whether the beam is zero by incidence anyway.

bifacialvf 0.2.0: used ONLY for the pvBackSH diagnostic (low-level
getGroundShadeFactors / harmonized Perez beam); the validation itself is
SRVF vs measured Pike data. Grid: A9 J1 stretched grid.

Run: ./venv/bin/python repro/pike_validation.py
Outputs: repro/pike_validation.json, repro/pike_validation.md
"""
import itertools
import json
import math
import os
import sys
import warnings

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from srvf import prepare_weather_nasa_power, solar_position
from harmonized import bvf_shade_factors, harmonized_rear
from pike_model import Precompute, load_pike_months, monthly_power

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
REPRO = os.path.join(BASE, 'repro')
H_GRID = [0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 1.00]


def rmse_bias(pred, meas):
    e = np.array(pred) - np.array(meas)
    return float(np.sqrt((e ** 2).mean())), float(e.mean())


def main():
    w = prepare_weather_nasa_power(os.path.join(REPRO, 'nasa_power_fairbanks_hourly_2019-2020.csv'))
    months = load_pike_months()
    labels = [m["label"] for m in months]
    gain_meas = [m["gain_meas_pct"] for m in months]
    qrear_meas = [m["qrear_meas_pct"] for m in months]
    alb_month = {m["label"]: m["albedo"] for m in months}

    # Perez beam+sky and old-ground terms per GHI scale (geometry-independent)
    carrier = None
    fbs_cache, old_cache = {}, {}
    central = {}   # h -> {label: monthly_power row}
    stash = {}     # h -> (c_sun_rear, c_sun_front, c_fsky_rear, c_fsky_front, F_sky_rear)
    for h in H_GRID:
        print(f"precompute h = {h:.2f} m ...", flush=True)
        pre = Precompute(w, 64.8, -147.7, h=h, tilt_deg=60.0)
        if carrier is None:
            carrier = pre
            for s in (0.95, 1.0, 1.05):
                dni_s, dhi_s = pre.dni * s, pre.dhi * s
                ghi_s = pre.ghi * s
                fbs_cache[s] = pre.front_beam_sky(dni_s, dhi_s, ghi_s)
                old_cache[s] = pre.front_old_ground(dni_s, dhi_s, ghi=ghi_s)
        stash[h] = (pre.c_sun_rear, pre.c_sun_front, pre.c_fsky_rear,
                    pre.c_fsky_front, pre.geom.F_sky_rear)
        # central run: monthly albedo, BF 0.94, GHI scale 1.0
        # (hourly_parts per month because albedo differs per month)
        front_all = np.zeros(pre.ghi.size)
        rear_all = np.zeros(pre.ghi.size)
        for m in months:
            parts = pre.hourly_parts(m["albedo"], ghi_scale=1.0,
                                     fbs=fbs_cache[1.0], old_ground=old_cache[1.0])
            msk = (w.index.date >= m["start"]) & (w.index.date <= m["end"])
            front_all[msk] = parts["front_e5"][msk]
            rear_all[msk] = parts["rear"][msk]
        res = monthly_power(pre, {"front_e5": front_all, "rear": rear_all},
                            [(m["label"], m["start"], m["end"]) for m in months],
                            bf=0.94)
        central[h] = res
        g = [res[lb]["gain_pct"] for lb in labels]
        q = [res[lb]["qrear_frac_pct"] for lb in labels]
        rm_g, bi_g = rmse_bias(g, gain_meas)
        rm_q, bi_q = rmse_bias(q, qrear_meas)
        print(f"  h={h:.2f}: gain RMSE {rm_g:.2f} pp bias {bi_g:+.2f} pp | "
              f"Qrear RMSE {rm_q:.2f} pp bias {bi_q:+.2f} pp", flush=True)

    # ---- predictive interval: 16 corners + central (h=0.70) run ----
    print("predictive-interval corners ...", flush=True)
    zen, azm = carrier.zen, carrier.azm
    cos_aoi = carrier.cos_aoi_rear
    day = carrier.day
    corner_gain, corner_qrear = {lb: [] for lb in labels}, {lb: [] for lb in labels}
    for bf, h, dalb, s in itertools.product((0.89, 0.99), (0.40, 1.00),
                                            (-0.05, 0.05), (0.95, 1.05)):
        c_sun_r, c_sun_f, cf_r, cf_f, fsky_r = stash[h]
        dni_s, dhi_s = carrier.dni * s, carrier.dhi * s
        beam_h = dni_s * np.cos(zen)
        gu = np.where(day, dhi_s * cf_r + beam_h * c_sun_r, 0.0)
        fg = np.where(day, dhi_s * cf_f + beam_h * c_sun_f, 0.0)
        sb = np.where(day, dhi_s * fsky_r + dni_s * np.clip(cos_aoi, 0.0, None), 0.0)
        front_all = np.zeros(carrier.ghi.size)
        rear_all = np.zeros(carrier.ghi.size)
        for m in months:
            alb = min(1.0, max(0.0, m["albedo"] + dalb))
            msk = (w.index.date >= m["start"]) & (w.index.date <= m["end"])
            front_all[msk] = np.clip(fbs_cache[s][msk] + alb * fg[msk], 0.0, None)
            rear_all[msk] = np.clip(alb * gu[msk] + sb[msk], 0.0, None)
        res = monthly_power(carrier, {"front_e5": front_all, "rear": rear_all},
                            [(m["label"], m["start"], m["end"]) for m in months],
                            bf=bf)
        for lb in labels:
            corner_gain[lb].append(res[lb]["gain_pct"])
            corner_qrear[lb].append(res[lb]["qrear_frac_pct"])
    # interval per month (corners + central h=0.70 run)
    interval = {}
    for lb in labels:
        g_vals = corner_gain[lb] + [central[0.70][lb]["gain_pct"]]
        q_vals = corner_qrear[lb] + [central[0.70][lb]["qrear_frac_pct"]]
        interval[lb] = {"gain": [round(min(g_vals), 2), round(max(g_vals), 2)],
                        "qrear": [round(min(q_vals), 2), round(max(q_vals), 2)]}

    # ---- H1/H2 verdicts per h ----
    per_h = {}
    for h in H_GRID:
        res = central[h]
        g = [res[lb]["gain_pct"] for lb in labels]
        q = [res[lb]["qrear_frac_pct"] for lb in labels]
        rm_g, bi_g = rmse_bias(g, gain_meas)
        rm_q, bi_q = rmse_bias(q, qrear_meas)
        cov_g = sum(interval[lb]["gain"][0] - 1e-9 <= gain_meas[i] <= interval[lb]["gain"][1] + 1e-9
                    for i, lb in enumerate(labels))
        cov_q = sum(interval[lb]["qrear"][0] - 1e-9 <= qrear_meas[i] <= interval[lb]["qrear"][1] + 1e-9
                    for i, lb in enumerate(labels))
        h1 = bool(rm_g <= 3.0 and abs(bi_g) <= 2.0 and cov_g >= 8)
        h2 = bool(rm_q <= 3.0 and abs(bi_q) <= 2.0 and cov_q >= 8)
        per_h[h] = {"gain_pred": [round(v, 2) for v in g],
                    "qrear_pred": [round(v, 2) for v in q],
                    "gain_rmse_pp": round(rm_g, 2), "gain_bias_pp": round(bi_g, 2),
                    "gain_coverage": cov_g, "H1_pass": h1,
                    "qrear_rmse_pp": round(rm_q, 2), "qrear_bias_pp": round(bi_q, 2),
                    "qrear_coverage": cov_q, "H2_pass": h2,
                    "joint_pass": bool(h1 and h2)}
        print(f"h={h:.2f}: H1 {'PASS' if h1 else 'FAIL'} (RMSE {rm_g:.2f}, bias {bi_g:+.2f}, "
              f"cov {cov_g}/10) | H2 {'PASS' if h2 else 'FAIL'} (RMSE {rm_q:.2f}, "
              f"bias {bi_q:+.2f}, cov {cov_q}/10)", flush=True)
    passing = [h for h in H_GRID if per_h[h]["joint_pass"]]
    if len(passing) == len(H_GRID):
        verdict = "UNCONDITIONAL"
    elif passing:
        verdict = f"CONDITIONAL on h in [{min(passing):.2f}, {max(passing):.2f}] m"
    else:
        verdict = "FAIL"
    print("VERDICT:", verdict)

    # ---- inversion diagnostic (A1 falsification): gain vs Qrear ----
    inv = {}
    for lb in ("2019-06", "2020-03"):
        i = labels.index(lb)
        inv[lb] = {"gain_meas": gain_meas[i], "qrear_meas": qrear_meas[i],
                   "gain_minus_qrear_meas_pp": round(gain_meas[i] - qrear_meas[i], 1),
                   "gain_pred_h0p70": central[0.70][lb]["gain_pct"],
                   "qrear_pred_h0p70": central[0.70][lb]["qrear_frac_pct"],
                   "gain_minus_qrear_pred_pp": round(
                       central[0.70][lb]["gain_pct"] - central[0.70][lb]["qrear_frac_pct"], 1)}
    inv["note"] = ("Measured: gain ABOVE Qrear in Jun-19 (+4 pp) and BELOW in "
                   "Mar-20 (-11 pp). Model reproduces the inversion iff the "
                   "predicted differences have the same signs.")

    # ---- pvBackSH check (A9 watch item) ----
    pvb = pvbacksh_check(w, carrier)
    result = {"bifacialvf_version": "0.2.0 (pvBackSH diagnostic only)",
              "grid": "A9 J1 stretched grid (+/-3200 m)",
              "model": ("SRVF 3D row, tilt 60, E5 front, Faiman, gammas "
                        "-0.28/-0.42 %/degC, P_flash 288/251 W, IQ6+ 290 W AC"),
              "measured": {"months": labels, "gain_meas_pct": gain_meas,
                           "qrear_meas_pct": qrear_meas},
              "predictive_interval": interval,
              "per_h": {str(h): v for h, v in per_h.items()},
              "passing_h_joint": passing,
              "verdict": verdict,
              "inversion_diagnostic": inv,
              "pvbacksh_check": pvb,
              "token_usage_subrouter": "0 in / 0 out (local Python only)"}
    with open(os.path.join(REPRO, "pike_validation.json"), "w") as f:
        json.dump(result, f, indent=2)
    print("Wrote pike_validation.json, verdict:", verdict)


def pvbacksh_check(w, carrier):
    """Hours with pvBackSH = 1.0 (June 2019 + 15-31 Mar 2020, h = 0.70 m):
    how much rear-beam energy is at stake, and is the beam zero by
    incidence anyway? Two views: (a) direct SRVF beam DNI*max(0,cos AOI);
    (b) harmonized Perez beam (beam+circ)*aOIcorrection with vs without
    the pvBackSH cell-shade factor (harmonized_rear, 2D geometry)."""
    from srvf import SRVFGeometry, STRETCHED_GRID_BANDS
    out = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for label, start, end in [("2019-06", "2019-06-01", "2019-06-30"),
                                  ("2020-03-15-31", "2020-03-15", "2020-03-31")]:
            import datetime as _dt
            s_d, e_d = _dt.date.fromisoformat(start), _dt.date.fromisoformat(end)
            msk = (w.index.date >= s_d) & (w.index.date <= e_d)
            sub = w[msk]
            zen, azm = solar_position(sub.index, 64.8, -147.7)
            dni, dhi = sub['dni'].values, sub['dhi'].values
            ghi = sub['ghi'].values
            hL = 0.70 / 1.65
            psh, msh = bvf_shade_factors(60, hL, zen, azm)
            day = (ghi > 0) & (np.cos(zen) > 0)
            n_day = int(day.sum())
            at1 = (psh >= 1.0 - 1e-12) & day
            cos_aoi = (np.sin(zen) * np.cos(azm) * math.sin(math.radians(60))
                       + np.cos(zen) * (-math.cos(math.radians(60))))
            beam = np.where(day, dni * np.clip(cos_aoi, 0.0, None), 0.0)
            beam_at1 = float(beam[at1].sum())
            beam_tot = float(beam.sum())
            # azimuth sectors of the pvBackSH=1.0 hours
            azm_at1 = np.degrees(azm[at1])
            sectors = {"north_azm<45_or>315": int(((azm_at1 < 45) | (azm_at1 > 315)).sum()),
                       "east_45-135": int(((azm_at1 >= 45) & (azm_at1 < 135)).sum()),
                       "south_135-225": int(((azm_at1 >= 135) & (azm_at1 < 225)).sum()),
                       "west_225-315": int(((azm_at1 >= 225) & (azm_at1 < 315)).sum())}
            # (b) harmonized Perez beam with vs without the shade factor
            geom = SRVFGeometry(h=0.70, tilt_deg=60, mode_2d=True, row_half=38.0,
                                ground_half=12.0, ground_y_half=38.0, cell=0.25,
                                n_slope=8, grid_bands=STRETCHED_GRID_BANDS)
            hw = harmonized_rear(geom, ghi, dhi, dni, zen, azm, 0.21, pvbacksh=psh)
            hn = harmonized_rear(geom, ghi, dhi, dni, zen, azm, 0.21, pvbacksh=None)
            out[label] = {
                "daylight_hours": n_day,
                "pvbacksh_eq_1_hours": int(at1.sum()),
                "pvbacksh_eq_1_share_of_daylight_pct": round(float(at1.sum() / max(n_day, 1) * 100), 1),
                "azimuth_sectors_of_pvbacksh1_hours": sectors,
                "srvf_rear_beam_at_pvbacksh1_Wh_m2": round(beam_at1, 1),
                "srvf_rear_beam_total_Wh_m2": round(beam_tot, 1),
                "beam_at_pvbacksh1_share_pct": round(beam_at1 / beam_tot * 100, 2) if beam_tot > 0 else 0.0,
                "harmonized_perez_beam_with_shade_Wh_m2": round(float(hw["beam"].sum()), 1),
                "harmonized_perez_beam_no_shade_Wh_m2": round(float(hn["beam"].sum()), 1),
                "shade_suppresses_beam_by_pct": round(
                    (float(hn["beam"].sum()) - float(hw["beam"].sum())) / float(hn["beam"].sum()) * 100, 2)
                if float(hn["beam"].sum()) > 0 else 0.0,
            }
            print(f"pvBackSH {label}: {int(at1.sum())}/{n_day} daylight hours at 1.0; "
                  f"beam at stake {beam_at1:.1f}/{beam_tot:.1f} Wh/m2 "
                  f"({out[label]['beam_at_pvbacksh1_share_pct']:.2f}%); "
                  f"Perez beam suppressed by {out[label]['shade_suppresses_beam_by_pct']:.2f}%", flush=True)
    out["note"] = ("pvBackSH = 1.0 means the ground-shade factor fully covers "
                   "the back-surface cell rows in bifacialvf's low-level call. "
                   "If the SRVF rear beam at those hours is ~0 by incidence "
                   "(cos AOI_rear <= 0), the shade factor is immaterial; a "
                   "nonzero share means it suppresses real morning/evening beam.")
    return out


if __name__ == "__main__":
    main()
