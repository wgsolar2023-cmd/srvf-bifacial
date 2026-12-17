"""Post-hoc tests of the candidate causes of the conversion gap (2026-12-14;
NOT preregistered, NOT a re-tune, NOT validation). H1/H2 verdicts unchanged.

Section 3.8 places the gain error in the conversion from rear irradiance to
energy. This script sizes each candidate cause with published information
only. Nothing is fitted to choose a model; every fitted value is reported as
"the size this cause would need", next to an independent bound where one
exists.

Part A  Pike et al. Fig. 9: the lowest total irradiance E_total = E_front +
        0.94*E_rear at which the south bifacial modules clipped (290 W AC),
        by module temperature T (degC): E = 1034.7 + 3.4928*T (R2 = 0.8736,
        T about -10..50). The model chain reaches 290 W at
        E = 290 / (0.97 * 0.288 * (1 - 0.0028*(T - 25))). Their ratio k(T) is
        the share of the flash-based power the module delivered at clipping
        onset, from measured irradiance, module temperature and power.
Part B  Clipping statistics. Pike Table 3: S60B1 5220 min on 127 days, S60B2
        5564 min on 128 days, S60M1 5 min on 2 days, S60M2 117 min on 3 days,
        in a 408-day dataset (1 Jun 2019 - 31 Jul 2020 without 13 Jun -
        1 Jul 2020). Modelled hours and days of clipping with the flash-based
        chain and with Pike's onset line, and clipped energy in Mar/Apr 2020
        (Pike's modelled estimate: 1.3 and 1.4 kWh per module).
        ASSUMPTION for the days outside the ten validation months
        (1 Nov 2019 - 14 Mar 2020): albedo 0.83, the March value; counts are
        reported separately for the validation months, where albedo is known.
Part C  Mismatch. Cell-level front and rear irradiance from SRVF (10 rows x
        3 columns per module) -> relative mean absolute difference of
        E_front + BF*E_rear -> power loss by Deline et al. (2020) Eq. (11) as
        implemented in pvlib.bifacial.power_mismatch_deline -> change in
        monthly gain. Also the spread of monthly rear irradiance over all
        modelled positions on the row, relative to the centre-line mean of the
        two central modules (the model's Qrear basis): the largest amount by
        which a rear reference cell placed anywhere on the unobstructed rear
        plane could over-read.
Part D  One-parameter causes, each solved for the value that makes the mean
        conversion term zero and fitted by least squares to the ten monthly
        conversion terms: (1) error delta in the ratio of the two flash
        powers; (2) loss f of rear irradiance; (3) cell-temperature offset on
        both modules; (4) offset on the bifacial module only; (5) linear
        relative decline of the bifacial module with time. Residual RMS is
        compared with the digitisation noise (+/-0.5 pp uniform on each
        printed gain and Qrear label; 2000 draws, seed 20261214).
Part E  Bifacial chain set to Pike's onset line: gain bias and conversion
        term if the monofacial chain has the same shortfall, if it has none,
        and the constant monofacial factor at which the conversion term
        vanishes.
Part F  f solved on the five 2019 months and on the five 2020 months
        separately (year and season change together; neither is isolated),
        and f used as a predictor: fitted on one set of months, gain bias and
        RMSE evaluated on another. Also the H1 gain bias and RMSE when the
        flash-power ratio is off by 1, 2 or 3%.

Run: python mechanism_tests.py   (from any directory; about 5 minutes)
Output: mechanism_tests.json
"""
import datetime as dt
import json
import math
import os
import sys
import tempfile

import numpy as np
import pvlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from srvf import prepare_weather_nasa_power, faiman_cell_temp, dc_power, ac_power
from pike_model import Precompute, load_pike_months, fast_shadow_mask
import era5_crosscheck

BF = 0.94
MODW = 0.99
HS = (0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 1.00)
WINTER_ALB = 0.83                                    # assumption, see Part B
FF_SUNPREME = 310.0 / (9.4 * 45.9)                   # factory Pmp/(Isc*Voc) printed in Pike et al.
lin = lambda q: 100 * BF * (q / 100) / (BF - q / 100)
pike_line = lambda T: 1034.7 + 3.4928 * T            # Pike Fig. 9
chain_line = lambda T: 290.0 / (0.97 * 0.288 * (1 - 0.0028 * (T - 25)))
kline = lambda T: chain_line(T) / pike_line(T)
r2 = lambda x: round(float(x), 2)
r3 = lambda x: round(float(x), 3)
r4 = lambda x: round(float(x), 4)

months = load_pike_months()
gm = np.array([m["gain_meas_pct"] for m in months])
qm = np.array([m["qrear_meas_pct"] for m in months])
ALB = {(m["start"].year, m["start"].month): m["albedo"] for m in months}
TYR = np.array([((m["start"] + (m["end"] - m["start"]) / 2) - dt.date(2019, 6, 1)).days / 365.25 for m in months])


def gains(pre, d, f=0.0, delta=0.0, dT=0.0, dT_bi=0.0, trend=0.0, k_bi=None, k_mo=None, M=None, want_q=False):
    """Monthly modelled gain (%) with one optional modification; modelled Qrear is never changed."""
    g, q = [], []
    for i, m in enumerate(months):
        p = pre.hourly_parts(m["albedo"])
        front, rear = p["front_e5"], p["rear"]
        g_bi = front + BF * (1 - f) * rear
        t_bi = faiman_cell_temp(pre.t2m, g_bi, pre.ws) + dT + dT_bi
        t_mo = faiman_cell_temp(pre.t2m, front, pre.ws) + dT
        pb = dc_power(288.0, g_bi, t_bi, -0.28) * (1 - delta) * (1 - trend * TYR[i])
        pm = dc_power(251.0, front, t_mo, -0.42)
        if k_bi is not None:
            pb = pb * k_bi(t_bi)
        if k_mo is not None:
            pm = pm * k_mo(t_mo)
        if M is not None:
            pb = pb * (1 - M[i])
        k = (d >= m["start"]) & (d <= m["end"])
        g.append(((ac_power(pb)[k].sum() / 288.0) / (ac_power(pm)[k].sum() / 251.0) - 1) * 100)
        q.append(100 * BF * rear[k].sum() / (front[k].sum() + rear[k].sum()))
    return (np.array(g), np.array(q)) if want_q else np.array(g)


def root(grid, y):
    """Zero of a monotone y(grid) by linear interpolation; None if no sign change."""
    s = np.sign(y)
    j = np.where(s[:-1] * s[1:] <= 0)[0]
    if len(j) == 0:
        return None
    j = j[0]
    return float(grid[j] + (grid[j + 1] - grid[j]) * y[j] / (y[j] - y[j + 1]))


def lsq(grid, conv):
    """Least-squares grid point (parabolic refinement) for conv[n_grid, n_months]; returns value, residual RMS, residual."""
    sse = (conv ** 2).sum(1)
    j = int(sse.argmin())
    x, s = float(grid[j]), float(sse[j])
    if 0 < j < len(grid) - 1:
        a, b, c = sse[j - 1], sse[j], sse[j + 1]
        den = a - 2 * b + c
        if den > 0:
            x = float(grid[j] + 0.5 * (grid[1] - grid[0]) * (a - c) / den)
            s = float(b - 0.125 * (a - c) ** 2 / den)
    return x, math.sqrt(max(s, 0.0) / conv.shape[1]), conv[j]


# ---------------------------------------------------------------- spatial field
def point_W(geom, P, normal):
    C = np.stack([geom.gx, geom.gy, np.zeros(geom.nc)], axis=1)
    W = np.zeros((P.shape[0], geom.nc))
    for s in range(0, geom.nc, 2048):
        rv = C[None, s:s + 2048, :] - P[:, None, :]
        r = np.linalg.norm(rv, axis=2)
        W[:, s:s + 2048] = (np.clip(np.einsum("pij,j->pi", rv, normal) / r, 0, None) * (P[:, 2:3] / r)
                            / (np.pi * r ** 2) * geom.dA[s:s + 2048])
    return W


def spatial(pre, n_slope=10):
    """View-factor coefficients at 10 rows x 3 columns (5%, 50%, 95% of width) on each of the 4 modules."""
    g = pre.geom
    y0 = -(g.n_modules * MODW + (g.n_modules - 1) * g.gap) / 2
    fr = (np.arange(n_slope) + 0.5) / n_slope
    pts, mod, col = [], [], []
    for mi in range(g.n_modules):
        ya = y0 + mi * (MODW + g.gap)
        for ci, yy in enumerate((ya + 0.05 * MODW, ya + 0.5 * MODW, ya + 0.95 * MODW)):
            for f in fr:
                pts.append([f * g.L * g.cos_t, yy, g.h + f * g.L * g.sin_t])
                mod.append(mi)
                col.append(ci)
    P = np.array(pts)
    Wr, Wf = point_W(g, P, g.n_rear), point_W(g, P, g.n_front)
    sr, sf = Wr.sum(1), Wf.sum(1)
    cr = np.zeros((P.shape[0], pre.ghi.size))
    cf = np.zeros_like(cr)
    for t in np.where(pre.day)[0]:
        sh = fast_shadow_mask(g, math.tan(pre.zen[t]) * math.cos(pre.azm[t]), math.tan(pre.zen[t]) * math.sin(pre.azm[t]))
        cr[:, t] = sr - Wr[:, sh].sum(1)
        cf[:, t] = sf - Wf[:, sh].sum(1)
    return {"mod": np.array(mod), "col": np.array(col), "cfs_r": Wr @ g.f_sky, "cfs_f": Wf @ g.f_sky, "csun_r": cr, "csun_f": cf}


def point_irr(pre, sp, albedo):
    beam_h = pre.dni * np.cos(pre.zen)
    gu = np.where(pre.day, pre.dhi[None, :] * sp["cfs_r"][:, None] + beam_h[None, :] * sp["csun_r"], 0.0)
    fg = np.where(pre.day, pre.dhi[None, :] * sp["cfs_f"][:, None] + beam_h[None, :] * sp["csun_f"], 0.0)
    sb = np.where(pre.day, pre.dhi * pre.geom.F_sky_rear + pre.dni * np.clip(pre.cos_aoi_rear, 0, None), 0.0)
    fbs = pre.front_beam_sky(pre.dni, pre.dhi, pre.ghi)
    return np.clip(fbs[None, :] + albedo * fg, 0, None), np.clip(albedo * gu + sb[None, :], 0, None)


def rmad(G):
    n = G.shape[0]
    m = G.mean(0)
    s = np.zeros(G.shape[1])
    for i in range(n):
        s += np.abs(G[i][None, :] - G).sum(0)
    return np.where(m > 0, s / (n * n * np.where(m > 0, m, 1.0)), 0.0)


def part_c(pre, d):
    sp = spatial(pre)
    central = np.isin(sp["mod"], (1, 2))
    cline = central & (sp["col"] == 1)
    M_hourly, rows, dev = [], [], 0.0
    for m in months:
        front, rear = point_irr(pre, sp, m["albedo"])
        k = (d >= m["start"]) & (d <= m["end"])
        base = pre.hourly_parts(m["albedo"])
        # the centre-line points of the two central modules must reproduce the module-averaged
        # irradiance of the paper (8 slope points there, 10 here)
        dev = max(dev, abs(rear[cline][:, k].mean(0).sum() / base["rear"][k].sum() - 1),
                  abs(front[cline][:, k].mean(0).sum() / base["front_e5"][k].sum() - 1))
        assert dev < 0.005, dev
        R = np.mean([rmad(front[sp["mod"] == mi] + BF * rear[sp["mod"] == mi]) for mi in (1, 2)], 0)
        M = pvlib.bifacial.power_mismatch_deline(R)
        Mff = pvlib.bifacial.power_mismatch_deline(R, fill_factor=FF_SUNPREME)
        M_hourly.append((M, Mff))
        pdc = dc_power(288.0, base["front_e5"] + BF * base["rear"], 25.0, 0.0)
        rs = rear[:, k].sum(1)
        ref = rs[cline].mean()
        rows.append({"rmad_pct": 100 * (pdc[k] * R[k]).sum() / pdc[k].sum(), "loss_pct": 100 * (pdc[k] * M[k]).sum() / pdc[k].sum(),
                     "rear_min": rs.min() / ref, "rear_max": rs.max() / ref,
                     "rear_min_central": rs[central].min() / ref, "rear_max_central": rs[central].max() / ref})
    g0 = gains(pre, d)
    dg = gains(pre, d, M=[x[0] for x in M_hourly]) - g0
    dgff = gains(pre, d, M=[x[1] for x in M_hourly]) - g0
    return {"centre_line_vs_paper_module_average_max_rel_dev": r4(dev),
            "rmad_pct_by_month": [r2(r["rmad_pct"]) for r in rows],
            "mismatch_power_loss_pct_by_month": [r3(r["loss_pct"]) for r in rows],
            "gain_change_pp_by_month": [r3(x) for x in dg],
            "gain_change_mean_pp": r3(dg.mean()), "gain_change_largest_month_pp": r3(dg.min()),
            "gain_change_mean_pp_fill_factor_0.72": r3(dgff.mean()),
            "rear_position_min_ratio": r3(min(r["rear_min"] for r in rows)),
            "rear_position_max_ratio": r3(max(r["rear_max"] for r in rows)),
            "rear_position_max_as_loss_f": r3(1 - 1 / max(r["rear_max"] for r in rows)),
            "rear_position_max_ratio_by_month": [r3(r["rear_max"]) for r in rows],
            "rear_position_central_modules_min_max": [r3(min(r["rear_min_central"] for r in rows)),
                                                      r3(max(r["rear_max_central"] for r in rows))]}


# ---------------------------------------------------------------- Part B helpers
def hourly_all(pre):
    idx = pre.weather.index
    alb = np.array([ALB.get((t.year, t.month), WINTER_ALB) for t in idx])
    front = np.zeros(len(idx))
    rear = np.zeros(len(idx))
    for a in np.unique(alb):
        p = pre.hourly_parts(float(a))
        k = alb == a
        front[k], rear[k] = p["front_e5"][k], p["rear"][k]
    return front, rear


def part_b(pre, d):
    out_mask = (d >= dt.date(2020, 6, 13)) & (d <= dt.date(2020, 7, 1))
    val = np.zeros(len(d), bool)
    for m in months:
        val |= (d >= m["start"]) & (d <= m["end"])
    win = (d >= dt.date(2019, 11, 1)) & (d <= dt.date(2020, 3, 14))
    assert len(np.unique(d[~out_mask])) == 408
    front, rear = hourly_all(pre)
    g_bi = front + BF * rear
    t_bi = faiman_cell_temp(pre.t2m, g_bi, pre.ws)
    t_mo = faiman_cell_temp(pre.t2m, front, pre.ws)
    cases = {"bifacial_286W_flash_chain": 0.97 * dc_power(286.0, g_bi, t_bi, -0.28) >= 290.0,
             "bifacial_290W_flash_chain": 0.97 * dc_power(290.0, g_bi, t_bi, -0.28) >= 290.0,
             "bifacial_pike_onset_line": g_bi >= pike_line(t_bi),
             "monofacial_251W_flash_chain": 0.97 * dc_power(251.0, front, t_mo, -0.42) >= 290.0}
    res = {}
    for name, c in cases.items():
        res[name] = {}
        for wn_, w in (("validation_months_273_days", val), ("winter_assumed_albedo_0.83", win), ("all_408_days", ~out_mask)):
            cc = c & w
            res[name][wn_] = {"hours": int(cc.sum()), "days": int(len(np.unique(d[cc])))}
    energy = {}
    for name, kfun in (("flash_chain", None), ("pike_onset_line", kline)):
        e = []
        for m in months:
            p = pre.hourly_parts(m["albedo"])
            g = p["front_e5"] + BF * p["rear"]
            t = faiman_cell_temp(pre.t2m, g, pre.ws)
            pdc = dc_power(288.0, g, t, -0.28) * (kfun(t) if kfun else 1.0)
            k = (d >= m["start"]) & (d <= m["end"])
            e.append(float((0.97 * pdc - ac_power(pdc))[k].sum() / 1000))
        energy[name] = {"kwh_per_module_by_month": [r2(x) for x in e], "mar_2020": r2(e[5]), "apr_2020": r2(e[6])}
    res["clipped_energy"] = energy
    res["pike_table3"] = {"S60B1": {"minutes": 5220, "hours": 87.0, "days": 127}, "S60B2": {"minutes": 5564, "hours": r2(5564 / 60), "days": 128},
                          "S60M1": {"minutes": 5, "days": 2}, "S60M2": {"minutes": 117, "hours": 1.95, "days": 3},
                          "modelled_loss_kwh_mar_apr_2020": [1.3, 1.4]}
    return res


# ---------------------------------------------------------------- Part D/E/F
GRIDS = {"flash_ratio_error_delta": ("delta", np.round(np.arange(0, 0.0801, 0.002), 4)),
         "rear_loss_f": ("f", np.round(np.arange(0, 0.401, 0.01), 3)),
         "temperature_offset_both_K": ("dT", np.arange(-40.0, 40.1, 2.0)),
         "temperature_offset_bifacial_K": ("dT_bi", np.arange(0.0, 30.1, 1.0)),
         "bifacial_decline_per_year": ("trend", np.round(np.arange(0, 0.1201, 0.004), 4))}


def part_d(pre, d, full):
    g0, q0 = gains(pre, d, want_q=True)
    conv0 = (lin(qm) - gm) - (lin(q0) - g0)
    out = {"gain_bias_pp": r2((g0 - gm).mean()), "qrear_bias_pp": r2((q0 - qm).mean()),
           "conversion_term_pp": r2(conv0.mean()), "conversion_by_month_pp": [r2(x) for x in conv0],
           "conversion_rms_pp": r2(np.sqrt((conv0 ** 2).mean())), "causes": {}}
    G = {}
    for name, (kw, grid) in GRIDS.items():
        if not full and name not in ("flash_ratio_error_delta", "rear_loss_f", "temperature_offset_both_K", "temperature_offset_bifacial_K"):
            continue
        G[name] = (grid, np.array([gains(pre, d, **{kw: x}) for x in grid]))
    for name, (grid, GG) in G.items():
        conv = (lin(qm) - gm)[None, :] - (lin(q0)[None, :] - GG)
        z = root(grid, conv.mean(1))
        x, rms, res = lsq(grid, conv)
        out["causes"][name] = {"value_zeroing_mean_conversion_term": None if z is None else r4(z),
                               "least_squares_value": r4(x), "residual_rms_pp": r2(rms),
                               "residual_by_month_pp": [r2(v) for v in res]}
    if full:
        rng = np.random.default_rng(20261214)
        names = list(G)
        wins = dict.fromkeys(names, 0)
        rms = {n: [] for n in names}
        noise = []
        for _ in range(2000):
            gn = gm + rng.uniform(-0.5, 0.5, 10)
            qn = qm + rng.uniform(-0.5, 0.5, 10)
            noise.append((lin(qn) - gn) - (lin(qm) - gm))
            best, bv = None, 1e9
            for n in names:
                grid, GG = G[n]
                v = lsq(grid, (lin(qn) - gn)[None, :] - (lin(q0)[None, :] - GG))[1]
                rms[n].append(v)
                if v < bv:
                    best, bv = n, v
            wins[best] += 1
        out["digitisation_noise_sd_pp_per_month"] = r2(np.std(noise))
        out["digitisation_draws_in_which_cause_fits_best"] = wins
        out["residual_rms_pp_p2.5_p97.5"] = {n: [r2(np.percentile(v, 2.5)), r2(np.percentile(v, 97.5))] for n, v in rms.items()}
        # Part E
        e = {}
        for lab, kw in (("monofacial_same_shortfall", {"k_bi": kline, "k_mo": kline}), ("monofacial_no_shortfall", {"k_bi": kline})):
            g = gains(pre, d, **kw)
            c = (lin(qm) - gm) - (lin(q0) - g)
            e[lab] = {"gain_bias_pp": r2((g - gm).mean()), "conversion_term_pp": r2(c.mean()), "conversion_by_month_pp": [r2(v) for v in c]}
        cs = np.round(np.arange(0.90, 1.0001, 0.005), 3)
        cv = np.array([((lin(qm) - gm) - (lin(q0) - gains(pre, d, k_bi=kline, k_mo=lambda T, c=c: c))).mean() for c in cs])
        e["monofacial_factor_zeroing_conversion_term"] = r4(root(cs, cv))
        out["bifacial_chain_on_pike_onset_line"] = e
        out["same_season_pairs_conversion_pp"] = {"jun_2019": r2(conv0[0]), "jun_2020": r2(conv0[8]), "jul_2019": r2(conv0[1]), "jul_2020": r2(conv0[9])}
    # Part F
    grid, GG = G["rear_loss_f"]
    conv = (lin(qm) - gm)[None, :] - (lin(q0)[None, :] - GG)
    out["rear_loss_f_by_period"] = {"all_ten_months": r4(root(grid, conv.mean(1))),
                                    "five_2019_months": r4(root(grid, conv[:, :5].mean(1))),
                                    "five_2020_months": r4(root(grid, conv[:, 5:].mean(1)))}
    out["conversion_term_2019_2020_pp"] = [r2(conv0[:5].mean()), r2(conv0[5:].mean())]
    out["conversion_term_mar_may_2020_and_other_seven_pp"] = [r2(conv0[5:8].mean()), r2(np.delete(conv0, [5, 6, 7]).mean())]
    # f as a predictor: fit on one set of months, evaluate the monthly gain error on another
    chk = {}
    e0 = g0 - gm
    for lab, tr, te in (("fit_all_evaluate_all", slice(None), slice(None)), ("fit_2019_evaluate_2020", slice(0, 5), slice(5, 10)),
                        ("fit_2020_evaluate_2019", slice(5, 10), slice(0, 5))):
        fc = root(grid, conv[:, tr].mean(1))
        e1 = gains(pre, d, f=fc) - gm
        rm = lambda e: float(np.sqrt((e ** 2).mean()))
        chk[lab] = {"f": r4(fc), "bias_before_pp": r2(e0[te].mean()), "bias_after_pp": r2(e1[te].mean()),
                    "rmse_before_pp": r2(rm(e0[te])), "rmse_after_pp": r2(rm(e1[te])), "rmse_change_pp": r2(rm(e1[te]) - rm(e0[te]))}
    out["rear_loss_f_as_predictor"] = chk
    # H1 gain bias and RMSE if the ratio of the two flash powers is off by 1, 2 or 3% (coverage not recomputed)
    sens = {}
    for dl in (0.01, 0.02, 0.03):
        e = gains(pre, d, delta=dl) - gm
        b, r = float(e.mean()), float(np.sqrt((e ** 2).mean()))
        sens[f"{dl:.2f}"] = {"gain_bias_pp": r2(b), "gain_rmse_pp": r2(r), "meets_bias_and_rmse_limits": bool(abs(b) <= 2 and r <= 3)}
    out["h1_under_flash_ratio_error"] = sens
    return out


def main():
    res = {"note": "post-hoc tests of candidate causes; not preregistered; verdicts unchanged",
           "months": [m["label"] for m in months]}
    T = np.array([-10.0, 0.0, 10.0, 25.0, 40.0, 50.0])
    res["A_pike_fig9_onset_line"] = {
        "module_temperature_C": T.tolist(),
        "E_total_pike_W_m2": [r2(x) for x in pike_line(T)],
        "E_total_model_chain_W_m2": [r2(x) for x in chain_line(T)],
        "delivered_share_k": [r4(x) for x in kline(T)],
        "shortfall_pct_min_max": [r2(100 * (1 - kline(T).max())), r2(100 * (1 - kline(T).min()))],
        "power_temperature_coefficient_implied_at_25C_pct_per_K": r3(-100 * 3.4928 / pike_line(25.0)),
        "h1_bias_limit_as_flash_ratio_error_pct": r2(2.0 / (1 + gm.mean() / 100))}
    ec = json.load(open(os.path.join(HERE, "era5_crosscheck.json")))
    with tempfile.TemporaryDirectory() as tmp:
        era_csv = os.path.join(tmp, "era5.csv")
        era5_crosscheck.build_csv(era_csv)
        for src, csv in (("nasa_power", os.path.join(HERE, "nasa_power_fairbanks_hourly_2019-2020.csv")), ("pvgis_era5", era_csv)):
            w = prepare_weather_nasa_power(csv)
            d = np.array(w.index.date)
            for h in HS:
                pre = Precompute(w, 64.8, -147.7, h=h, tilt_deg=60.0)
                key = f"{src}_h{h:.2f}"
                full = abs(h - 0.70) < 1e-9
                dres = part_d(pre, d, full)
                assert abs(dres["gain_bias_pp"] - ec["per_h"][f"{h:.1f}"][src]["gain_bias_pp"]) < 0.011      # archived values reproduced
                assert abs(dres["qrear_bias_pp"] - ec["per_h"][f"{h:.1f}"][src]["qrear_bias_pp"]) < 0.011
                res.setdefault("D_single_causes", {})[key] = dres
                res.setdefault("C_mismatch_and_sensor_position", {})[key] = part_c(pre, d)
                if full:
                    res.setdefault("B_clipping_statistics", {})[key] = part_b(pre, d)
                print(key, dres["conversion_term_pp"], res["C_mismatch_and_sensor_position"][key]["gain_change_mean_pp"],
                      res["C_mismatch_and_sensor_position"][key]["rear_position_max_ratio"], flush=True)
    json.dump(res, open(os.path.join(HERE, "mechanism_tests.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
