"""Post-hoc conversion-gap diagnostic (2026-12-14; NOT preregistered, NOT a
re-tune, NOT validation). The H1/H2 verdicts are unchanged.

Question: in every run the gain bias exceeded the Qrear bias. Where does
that excess sit, and how large a rear-side loss would account for it?

Part 1 (archived outputs only). For a uniform rear, Eq. (1) implies
gain_lin(Q) = BF*Q/(BF-Q). Define the conversion deficit D = gain_lin(Q) - gain
for the measurements (D_meas) and for a model run (D_mod). Then, month by
month,  gain error = [gain_lin(Q_mod) - gain_lin(Q_meas)]   (optical term)
                   + [D_meas - D_mod]                        (conversion term).
Computed for NASA POWER and PVGIS-ERA5 at seven clearances (re-run here; the
archived monthly values and biases must be reproduced) and for hourly ray
tracing at 0.70 m (br_hourly_h070.json).

Part 2 (model re-run, electrical chain only). The rear irradiance that
reaches the cells is multiplied by (1 - f), f = 0, 0.05, 0.10, 0.15, 0.20;
Qrear (the reference-cell quantity) is left as modelled. Reports gain bias
and RMSE, the f that zeroes the mean gain error, the f that zeroes the mean
conversion term, and the spread of the latter under digitisation noise
(+/-0.5 pp uniform on each printed gain and Qrear label, 2000 draws, seed
20261214), under leave-one-month-out and without March-April.

Run: python conversion_gap_diagnostic.py   (from this directory)
Part 3 (h = 0.70 m). Irradiance from one weather source combined with air
temperature and wind from the other, to separate the two channels.

The f at which a term vanishes is solved directly: the chain is run on a grid
f = 0, 0.01, ..., 0.40 and the root is interpolated between grid points.

Output: conversion_gap_diagnostic.json
"""
import json, os, sys, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from srvf import prepare_weather_nasa_power, faiman_cell_temp, dc_power, ac_power
from pike_model import Precompute, load_pike_months
import era5_crosscheck

BF = 0.94
lin = lambda q: 100 * BF * (q / 100) / (BF - q / 100)


def decompose(gm, qm, gp, qp):
    gm, qm, gp, qp = map(np.asarray, (gm, qm, gp, qp))
    opt = lin(qp) - lin(qm)
    conv = (lin(qm) - gm) - (lin(qp) - gp)
    return {"gain_bias_pp": round(float((gp - gm).mean()), 2),
            "optical_pp": round(float(opt.mean()), 2),
            "conversion_pp": round(float(conv.mean()), 2),
            "conversion_by_month_pp": [round(float(x), 2) for x in conv]}


def chain(pre, months, f):
    out = []
    for m in months:
        parts = pre.hourly_parts(m["albedo"], ghi_scale=1.0)
        front, rear = parts["front_e5"], parts["rear"]
        g_bi = front + BF * (1 - f) * rear
        ac_bi = ac_power(dc_power(288.0, g_bi, faiman_cell_temp(pre.t2m, g_bi, pre.ws), -0.28))
        ac_mo = ac_power(dc_power(251.0, front, faiman_cell_temp(pre.t2m, front, pre.ws), -0.42))
        d = pre.weather.index.date
        k = (d >= m["start"]) & (d <= m["end"])
        out.append((((ac_bi[k].sum() / 288.0) / (ac_mo[k].sum() / 251.0) - 1) * 100,
                    100 * BF * rear[k].sum() / (front[k].sum() + rear[k].sum())))
    a = np.array(out)
    return a[:, 0], a[:, 1]


def main():
    months = load_pike_months()
    gm = np.array([m["gain_meas_pct"] for m in months])
    qm = np.array([m["qrear_meas_pct"] for m in months])
    res = {"note": "post-hoc diagnostic; not preregistered; verdicts unchanged",
           "months": [m["label"] for m in months],
           "measured": {"gain_pct": gm.tolist(), "qrear_pct": qm.tolist(),
                        "gain_lin_of_qrear_pct": [round(float(x), 2) for x in lin(qm)],
                        "deficit_pp": [round(float(x), 2) for x in lin(qm) - gm],
                        "deficit_mean_pp": round(float((lin(qm) - gm).mean()), 2),
                        "deficit_mean_excl_mar_apr_pp": round(float(np.delete(lin(qm) - gm, [5, 6]).mean()), 2)}}
    ec = json.load(open(os.path.join(HERE, "era5_crosscheck.json")))
    pvj = json.load(open(os.path.join(HERE, "pike_validation.json")))
    res["decomposition"] = {}
    br = json.load(open(os.path.join(HERE, "br_hourly_h070.json")))["months"]
    res["decomposition"]["raytrace_nasa_h0.70"] = decompose(gm, qm, [r["gain_pct"] for r in br], [r["qrear_pct"] for r in br])

    fs = [0.0, 0.05, 0.10, 0.15, 0.20]
    rng = np.random.default_rng(20261214)
    res["rear_loss"] = {}
    with tempfile.TemporaryDirectory() as tmp:
        era_csv = os.path.join(tmp, "era5.csv")
        era5_crosscheck.build_csv(era_csv)
        for src, csv in (("nasa_power", os.path.join(HERE, "nasa_power_fairbanks_hourly_2019-2020.csv")),
                         ("pvgis_era5", era_csv)):
            w = prepare_weather_nasa_power(csv)
            for h in (0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 1.00):
                pre = Precompute(w, 64.8, -147.7, h=h, tilt_deg=60.0)
                gq = {f: chain(pre, months, f) for f in fs}
                g = {f: gq[f][0] for f in fs}
                q = gq[0.0][1]
                key = f"{h:.1f}"
                if src == "nasa_power":   # archived monthly values must be reproduced
                    assert np.abs(g[0.0] - np.array(pvj["per_h"][key]["gain_pred"])).max() < 0.02
                    assert np.abs(q - np.array(pvj["per_h"][key]["qrear_pred"])).max() < 0.02
                assert abs((g[0.0] - gm).mean() - ec["per_h"][key][src]["gain_bias_pp"]) < 0.011
                assert abs((q - qm).mean() - ec["per_h"][key][src]["qrear_bias_pp"]) < 0.011
                res["decomposition"][f"{src}_h{h:.2f}"] = decompose(gm, qm, g[0.0], q)
                # direct solution: gain on a fine f grid, root by interpolation
                fgrid = np.round(np.arange(0.0, 0.401, 0.01), 2)
                G = np.array([chain(pre, months, f)[0] for f in fgrid])      # (n_f, 10)
                target = lin(q) - (lin(qm) - gm)                             # gain at which the conversion term is zero, by month

                def root(gbar_by_f, tbar):
                    d = gbar_by_f - tbar                                     # decreasing in f
                    assert d[0] > 0 > d[-1]
                    k = int(np.where(d <= 0)[0][0])
                    return float(fgrid[k - 1] + 0.01 * d[k - 1] / (d[k - 1] - d[k]))
                fc = root(G.mean(1), target.mean())
                f0 = root(G.mean(1), gm.mean())
                mc = []
                for _ in range(2000):
                    gmn = gm + rng.uniform(-.5, .5, gm.size); qmn = qm + rng.uniform(-.5, .5, gm.size)
                    mc.append(root(G.mean(1), (lin(q) - (lin(qmn) - gmn)).mean()))
                keep = lambda i: [j for j in range(gm.size) if j != i]
                loo = [root(G[:, keep(i)].mean(1), target[keep(i)].mean()) for i in range(gm.size)]
                noma = [j for j in range(gm.size) if j not in (5, 6)]
                slope = (g[0.0] - g[0.20]) / 0.20
                res["rear_loss"][f"{src}_h{h:.2f}"] = {
                    "by_f": {f"{f:.2f}": {"gain_bias_pp": round(float((g[f] - gm).mean()), 2),
                                          "gain_rmse_pp": round(float(np.sqrt(((g[f] - gm) ** 2).mean())), 2)} for f in fs},
                    "f_zero_gain_bias": round(f0, 3),
                    "f_zero_conversion_term": round(fc, 3),
                    "f_zero_conversion_term_linear_extrapolation": round(float(np.array(res["decomposition"][f"{src}_h{h:.2f}"]["conversion_by_month_pp"]).mean() / slope.mean()), 3),
                    "f_conv_digitisation_p2.5_p97.5": [round(float(np.percentile(mc, 2.5)), 3), round(float(np.percentile(mc, 97.5)), 3)],
                    "f_conv_leave_one_out_range": [round(min(loo), 3), round(max(loo), 3)],
                    "f_conv_excl_mar_apr": round(root(G[:, noma].mean(1), target[noma].mean()), 3)}
                print(src, h, f0, fc, flush=True)
    # Part 3: which part of the weather input moves the result? (h = 0.70 m)
    # irradiance (GHI, DHI, DNI) from one source, air temperature and wind from the other
    res["weather_swap_h0.70"] = {}
    with tempfile.TemporaryDirectory() as tmp:
        era_csv = os.path.join(tmp, "era5.csv")
        era5_crosscheck.build_csv(era_csv)
        wn = prepare_weather_nasa_power(os.path.join(HERE, "nasa_power_fairbanks_hourly_2019-2020.csv"))
        we = prepare_weather_nasa_power(era_csv)
        idx = wn.index.intersection(we.index)
        wn, we = wn.loc[idx], we.loc[idx]
        for name, irr, met in (("irr_nasa_met_nasa", wn, wn), ("irr_nasa_met_era5", wn, we),
                               ("irr_era5_met_nasa", we, wn), ("irr_era5_met_era5", we, we)):
            w = irr.copy(); w["t2m"] = met["t2m"].values; w["ws"] = met["ws"].values
            pre = Precompute(w, 64.8, -147.7, h=0.70, tilt_deg=60.0)
            g, q = chain(pre, months, 0.0)
            d = decompose(gm, qm, g, q)
            d["qrear_bias_pp"] = round(float((q - qm).mean()), 2)
            res["weather_swap_h0.70"][name] = d
            print(name, d["gain_bias_pp"], d["qrear_bias_pp"], d["optical_pp"], d["conversion_pp"], flush=True)
    json.dump(res, open(os.path.join(HERE, "conversion_gap_diagnostic.json"), "w"), indent=1)
    for k, v in res["decomposition"].items():
        print(k, v["gain_bias_pp"], v["optical_pp"], v["conversion_pp"])


if __name__ == "__main__":
    main()
