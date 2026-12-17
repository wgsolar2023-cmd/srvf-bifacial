"""E5 check — A13 three-way decomposition (re-registers A4 E5 + A5 F7 + A6 G5 + A7 H2).

The ORIGINAL registered check (A6 G5 + A7 H2) failed 4/10 months because it
bundled the albedo correction (fixed 0.25 -> monthly measured albedo, up to
0.83) into the treatment-change bound. That failure and the original wording
are archived in repro/e5_check_old_registered.md/.json. Amendment A13
(APPROVED by Claude Opus 5.5, prereg-review-A13-opus.md) re-registers check
(a) as a three-way decomposition on one fixed common denominator. This script
implements A13 under the A10/A12-corrected geometry (upper edge x = +L cos
theta); the measured values from the mirrored geometry are superseded.

Definitions (A13 N1): U(rho, G) = unshaded isotropic ground term (pvlib
ground term: albedo x horizontal irradiance x F_ground,front) at albedo rho
with horizontal irradiance G; S(rho) = SRVF front ground term at albedo rho
(built from DNI*cos+DHI only). rho_m = month's measured albedo; G_rep =
reported GHI; G_con = DNI*cos+DHI (consistent horizontal irradiance). The
old treatment is U(0.25, G_rep); the E5 treatment is S(rho_m).

Common denominator (fixed for all components, all months, all h):
D = the old-treatment integrated total front POA at albedo 0.25 with
reported GHI, per month (and per h where the check is per h). D is
albedo-independent. It is explicitly NOT the E5 total at measured albedo.

Per month and per h in {0.40, 0.70, 1.00} m (0.70 is the original verdict
geometry; A13 adds 0.40/1.00; the stop rule is applied at all three, which
is stricter, not looser, than either reading alone):
  (a1) geometric field change = [S(rho_m) - U(rho_m, G_con)] / D
       -- BOUNDED < 2%, two-sided
  (a2) irradiance-input change = [U(rho_m, G_con) - U(rho_m, G_rep)] / D
       -- reported, with the monthly closure ratio sum(G_con)/sum(G_rep)
  (a3) albedo correction = [U(rho_m, G_rep) - U(0.25, G_rep)] / D -- reported
  net (a1+a2) = [S(rho_m) - U(rho_m, G_rep)] / D -- BOUNDED < 2%, two-sided
  additivity: (a1+a2+a3) equals the registered E5 value
       [S(rho_m) - U(0.25, G_rep)] / D, residual < 0.01 pp
  part (b) identity: (a3) equals (rho_m/0.25 - 1) x old ground term / D
       within 0.1% in every month. U(rho_m, .) is computed by DIRECT pvlib
       calls (front_old_ground), NEVER by scaling U(0.25, .), or the
       identity check would be tautological.

Stop rule: failure of (a1) or (a1+a2) under the corrected geometry triggers
the existing E5 stop rule. Additivity or identity failure is an
implementation error halting E5 (A13 review residual risk, recorded here
as a rule).

Unchanged parts of E5 (A6 G5), re-run under the corrected geometry:
component-balance identity (max deviation < 0.1%) and the h = 20 m
unobstructed limit (< 2%); energy bound against the DNI/DHI-consistent
irradiance (A11 L2, fixed).

bifacialvf 0.2.0 is not called here. Grid: A9 J1 stretched grid.

Run: ./venv/bin/python repro/e5_check.py
Outputs: repro/e5_check.json, repro/e5_check.md (hand-written record)
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from srvf import SRVFGeometry, STRETCHED_GRID_BANDS, prepare_weather_nasa_power
from pike_model import Precompute, load_pike_months, monthly_power

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
REPRO = os.path.join(BASE, 'repro')


def per_month_decomposition(pre, months):
    """A13 three-way decomposition, per month, for one Precompute geometry.

    All U terms are direct pvlib calls via pre.front_old_ground (never
    scaled from another albedo). S comes from the SRVF front ground field
    fg (albedo-independent; S(rho_m) = rho_m * monthly fg sum). D is the
    monthly sum of front_old (old-treatment total front POA at 0.25,
    reported GHI).
    """
    parts = pre.hourly_parts(0.25)  # fg, front_old are albedo-independent
    fg = parts["fg"]
    front_old = parts["front_old"]
    g_con = pre.dni * np.cos(pre.zen) + pre.dhi  # consistent GHI, hourly
    g_rep = pre.ghi
    # U(0.25, G_rep): direct pvlib call (same call hourly_parts makes
    # internally, recomputed here explicitly so every U term is a named
    # direct call).
    u_rep_025 = pre.front_old_ground(pre.dni, pre.dhi, albedo_fixed=0.25)
    rows = []
    for m in months:
        rho = m["albedo"]
        msk = [(m["label"], m["start"], m["end"])]
        D = pre.monthly_sums(front_old, msk)[m["label"]]
        S = rho * pre.monthly_sums(fg, msk)[m["label"]]
        U_rep_025 = pre.monthly_sums(u_rep_025, msk)[m["label"]]
        # Direct pvlib calls at the measured albedo (never scaled).
        u_rep_m_arr = pre.front_old_ground(pre.dni, pre.dhi, albedo_fixed=rho)
        u_con_m_arr = pre.front_old_ground(pre.dni, pre.dhi, albedo_fixed=rho,
                                           ghi=g_con)
        U_rep_m = pre.monthly_sums(u_rep_m_arr, msk)[m["label"]]
        U_con_m = pre.monthly_sums(u_con_m_arr, msk)[m["label"]]
        a1 = (S - U_con_m) / D * 100
        a2 = (U_con_m - U_rep_m) / D * 100
        a3 = (U_rep_m - U_rep_025) / D * 100
        net12 = a1 + a2
        registered = (S - U_rep_025) / D * 100
        add_resid_pp = (a1 + a2 + a3) - registered
        pred_a3 = (rho / 0.25 - 1.0) * U_rep_025 / D * 100
        if abs(pred_a3) > 1e-9:
            ident_dev_pct = abs(a3 - pred_a3) / abs(pred_a3) * 100
        else:
            ident_dev_pct = 0.0 if abs(a3) < 1e-9 else float("inf")
        closure = (pre.monthly_sums(g_con, msk)[m["label"]]
                   / pre.monthly_sums(g_rep, msk)[m["label"]])
        row = {"month": m["label"], "albedo": rho,
               "denominator_D_total_front_old_wh_m2": round(D, 1),
               "S_srvf_ground_wh_m2": round(S, 1),
               "U_rho_Gcon_wh_m2": round(U_con_m, 1),
               "U_rho_Grep_wh_m2": round(U_rep_m, 1),
               "U_0p25_Grep_wh_m2": round(U_rep_025, 1),
               "a1_geometric_field_pct": round(float(a1), 3),
               "a2_irradiance_input_pct": round(float(a2), 3),
               "a3_albedo_correction_pct": round(float(a3), 3),
               "net_a1_plus_a2_pct": round(float(net12), 3),
               "registered_E5_change_pct": round(float(registered), 3),
               "additivity_residual_pp": round(float(add_resid_pp), 6),
               "b_identity_predicted_a3_pct": round(float(pred_a3), 3),
               "b_identity_dev_pct": round(float(ident_dev_pct), 6),
               "b_identity_abs_dev_pp": round(float(abs(a3 - pred_a3)), 6),
               "closure_ratio_Gcon_over_Grep": round(float(closure), 4),
               "a1_pass_lt2pct": bool(abs(a1) < 2.0),
               "net_pass_lt2pct": bool(abs(net12) < 2.0),
               "additivity_pass_lt0p01pp": bool(abs(add_resid_pp) < 0.01),
               "b_identity_pass_lt0p1pct": bool(ident_dev_pct < 0.1)}
        print(f"E5 {m['label']} alb={rho}: (a1) {a1:+.3f}% "
              f"{'PASS' if row['a1_pass_lt2pct'] else 'FAIL'} | net(a1+a2) "
              f"{net12:+.3f}% {'PASS' if row['net_pass_lt2pct'] else 'FAIL'} | "
              f"(a2) {a2:+.3f}% (closure {closure:.3f}) | (a3) {a3:+.3f}% | "
              f"add resid {add_resid_pp:+.2e} pp | (b) dev {ident_dev_pct:.2e}%",
              flush=True)
        rows.append(row)
    return rows


def component_balance(pre, months):
    """Independent recompute of the front ground term for sample hours."""
    g = pre.geom
    rng = np.random.default_rng(20261210)
    idx = np.where(pre.day)[0]
    sample = rng.choice(idx, size=min(30, idx.size), replace=False)
    max_rel = 0.0
    worst_t = None
    for t in sample:
        tanc = math.tan(pre.zen[t]) * math.cos(pre.azm[t])
        tans = math.tan(pre.zen[t]) * math.sin(pre.azm[t])
        sunlit = (~g.shadow_mask(tanc, tans)).astype(float)
        g_ground = pre.dhi[t] * g.f_sky + pre.dni[t] * math.cos(pre.zen[t]) * sunlit
        fg_indep = float((g.W_front @ g_ground).mean())
        fg_pre = float(pre.dhi[t] * pre.c_fsky_front
                       + pre.dni[t] * math.cos(pre.zen[t]) * pre.c_sun_front[t])
        denom = max(abs(fg_indep), 1e-12)
        rel = abs(fg_pre - fg_indep) / denom
        if rel > max_rel:
            max_rel, worst_t = rel, int(t)
    worst_ratio_ghi = 0.0
    worst_ratio_cons = 0.0
    for m in months:
        parts = pre.hourly_parts(m["albedo"])
        msk = (pre.weather.index.date >= m["start"]) & (pre.weather.index.date <= m["end"])
        fg_m = parts["fg"][msk]
        ghi_m = pre.ghi[msk]
        ghi_cons_m = pre.dni[msk] * np.cos(pre.zen[msk]) + pre.dhi[msk]
        ground_m = m["albedo"] * fg_m
        bound_ghi = m["albedo"] * ghi_m * g.F_ground_front
        bound_cons = m["albedo"] * ghi_cons_m * g.F_ground_front
        pos = bound_ghi > 0
        worst_ratio_ghi = max(worst_ratio_ghi, float(np.max(ground_m[pos] / bound_ghi[pos])))
        pos2 = bound_cons > 0
        worst_ratio_cons = max(worst_ratio_cons, float(np.max(ground_m[pos2] / bound_cons[pos2])))
        assert (ground_m >= -1e-12).all(), "negative front ground term"
    return {"sample_hours": int(sample.size),
            "balance_max_rel_dev_pct": round(float(max_rel * 100), 4),
            "balance_pass_0p1pct": bool(max_rel < 0.001),
            "worst_hour": worst_t,
            "front_ground_nonneg": True,
            "worst_ratio_vs_alb_ghi_reported": round(worst_ratio_ghi, 4),
            "worst_ratio_vs_alb_ghi_consistent": round(worst_ratio_cons, 4),
            "bound_vs_consistent_ghi_pass_le1": bool(worst_ratio_cons <= 1.0 + 1e-9),
            "bound_note": ("Operative bound is vs the consistent irradiance "
                           "(DNI*cos+DHI), per A11 L2 (fixed): the model "
                           "builds its ground field from DNI/DHI only. The "
                           "ratio vs reported GHI is diagnostic; it exceeds 1 "
                           "by the NASA POWER GHI closure gap (up to 68% at "
                           "low-sun March hours), not by model energy creation.")}


def h20_limit():
    """Unobstructed limit: h = 20 m front ground = rho*GHI*F_ground,front
    within 2% (June 2019 solar noon, Fairbanks, albedo 0.21)."""
    w = prepare_weather_nasa_power(os.path.join(REPRO, 'nasa_power_fairbanks_hourly_2019-2020.csv'))
    june = w[(w.index.month == 6) & (w.index.year == 2019)]
    from srvf import solar_position
    zen, azm = solar_position(june.index, 64.8, -147.7)
    i = int(np.argmin(zen))
    row = june.iloc[i]
    ghi, dhi, dni = float(row['ghi']), float(row['dhi']), float(row['dni'])
    z, a = float(zen[i]), float(azm[i])
    alb = 0.21
    g = SRVFGeometry(h=20.0, tilt_deg=60, cell=0.25, n_slope=8,
                     grid_bands=STRETCHED_GRID_BANDS)
    _, _, fg = g.rear_and_front_parts(np.array([ghi]), np.array([dhi]),
                                      np.array([dni]), np.array([z]), np.array([a]))
    val = float(alb * fg[0])
    ghi_cons = dni * math.cos(z) + dhi
    target = alb * ghi_cons * g.F_ground_front  # F_ground,front = 0.25 at 60 deg
    err = (val - target) / target * 100
    return {"h20_front_ground": round(val, 3),
            "h20_target_rho_ghi_fground_front": round(float(target), 3),
            "h20_err_pct": round(float(err), 3),
            "h20_pass_2pct": bool(abs(err) < 2.0)}


def main():
    w = prepare_weather_nasa_power(os.path.join(REPRO, 'nasa_power_fairbanks_hourly_2019-2020.csv'))
    months = load_pike_months()
    result = {"bifacialvf_version": "0.2.0 (not called in this script)",
              "grid": "A9 J1 stretched grid (+/-3200 m)",
              "amendment": "A13 three-way decomposition (APPROVED, Opus 5.5); "
                           "geometry A10/A12-corrected",
              "e5_definition": ("D = old-treatment integrated total front POA "
                                "at albedo 0.25 with reported GHI, per month "
                                "per h. (a1) = [S(rho_m) - U(rho_m, G_con)]/D, "
                                "bounded <2% two-sided. (a2) = [U(rho_m, "
                                "G_con) - U(rho_m, G_rep)]/D, reported with "
                                "monthly closure ratio. (a3) = [U(rho_m, "
                                "G_rep) - U(0.25, G_rep)]/D, reported. Net "
                                "(a1+a2) bounded <2% two-sided. Additivity "
                                "residual < 0.01 pp. Part (b) identity: (a3) "
                                "= (rho_m/0.25 - 1) x old ground term / D "
                                "within 0.1%. U terms by direct pvlib calls; "
                                "never scaled."),
              "superseded_record": "repro/e5_check_old_registered.md/.json "
                                  "(original check, 4/10 FAIL)"}
    decomp = {}
    for h in (0.70, 0.40, 1.00):
        print(f"E5 A13 decomposition, h = {h:.2f} m ...", flush=True)
        pre = Precompute(w, 64.8, -147.7, h=h, tilt_deg=60.0)
        rows = per_month_decomposition(pre, months)
        decomp[f"h{h}"] = {
            "rows": rows,
            "a1_verdict": "PASS" if all(r["a1_pass_lt2pct"] for r in rows) else "FAIL",
            "net_verdict": "PASS" if all(r["net_pass_lt2pct"] for r in rows) else "FAIL",
            "additivity_verdict": "PASS" if all(r["additivity_pass_lt0p01pp"] for r in rows) else "FAIL",
            "b_identity_verdict": "PASS" if all(r["b_identity_pass_lt0p1pct"] for r in rows) else "FAIL",
            "worst_abs_a1_pct": max(abs(r["a1_geometric_field_pct"]) for r in rows),
            "worst_abs_net_pct": max(abs(r["net_a1_plus_a2_pct"]) for r in rows),
            "worst_additivity_residual_pp": max(abs(r["additivity_residual_pp"]) for r in rows),
            "worst_b_identity_dev_pct": max(r["b_identity_dev_pct"] for r in rows)}
    result["decomposition"] = decomp
    print("component balance (h = 0.70 m) ...", flush=True)
    pre70 = Precompute(w, 64.8, -147.7, h=0.70, tilt_deg=60.0)
    result["component_balance"] = component_balance(pre70, months)
    print("h = 20 m unobstructed limit ...", flush=True)
    result["h20_limit"] = h20_limit()
    cb = result["component_balance"]
    result["overall_verdict"] = ("PASS" if all(decomp[f"h{h}"]["a1_verdict"] == "PASS"
                                               and decomp[f"h{h}"]["net_verdict"] == "PASS"
                                               and decomp[f"h{h}"]["additivity_verdict"] == "PASS"
                                               and decomp[f"h{h}"]["b_identity_verdict"] == "PASS"
                                               for h in (0.70, 0.40, 1.00))
                                 and cb["balance_pass_0p1pct"]
                                 and cb["bound_vs_consistent_ghi_pass_le1"]
                                 and result["h20_limit"]["h20_pass_2pct"] else "FAIL")
    with open(os.path.join(REPRO, "e5_check.json"), "w") as f:
        json.dump(result, f, indent=2)
    for h in (0.70, 0.40, 1.00):
        d = decomp[f"h{h}"]
        print(f"E5 h={h}: (a1) {d['a1_verdict']} (worst "
              f"{d['worst_abs_a1_pct']:.3f}%) | net {d['net_verdict']} (worst "
              f"{d['worst_abs_net_pct']:.3f}%) | additivity {d['additivity_verdict']} | "
              f"(b) {d['b_identity_verdict']}")
    print("E5 OVERALL:", result["overall_verdict"])


if __name__ == "__main__":
    main()
