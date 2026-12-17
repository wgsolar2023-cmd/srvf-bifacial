"""Packaged as br_hourly_h070.py (2026-12-11): only REPRO_DIR, the output file name and the
work-directory variable were changed from the original run_bifacial_radiance_fairbanks.py.
Run: python br_hourly_h070.py  (from repro/; needs bifacial_radiance 0.5.4, pyradiance 1.3.1)

Full hourly 3D ray-tracing benchmark of Fairbanks (64.8 N, 60 deg tilt, h = 0.70 m)
using NREL bifacial_radiance 0.5.4 + Radiance (via pyradiance).

Runs all 10 Pike validation months (Jun-19 to Oct-19, Mar-20 to Jul-20) in parallel
(1 worker per month) using the exact same NASA POWER hourly weather, included day masks,
monthly albedos, 4-module finite-row geometry (W=0.99 m, L=1.65 m, gap=0.25 m, h=0.70 m,
tilt=60 deg, south-facing), and electrical/thermal conversion chain (Faiman + Enphase IQ6+
290 W clipping) as SRVF.
"""
import concurrent.futures
import json
import os
import shutil
import sys
import time
import types

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPRO_DIR = HERE  # packaged copy: lives in repro/ (original: ../srvf-zenodo-curated/repro)
sys.path.insert(0, REPRO_DIR)


def _setup_env():
    import pyradiance
    pr_dir = os.path.dirname(pyradiance.__file__)
    os.environ["PATH"] = os.path.join(pr_dir, "bin") + ":" + os.environ.get("PATH", "")
    os.environ["RAYPATH"] = ".:" + os.path.join(pr_dir, "lib")
    gui_stub = types.ModuleType("bifacial_radiance.gui")
    gui_stub.gui = None
    sys.modules["bifacial_radiance.gui"] = gui_stub


def run_single_month(task):
    """Run hourly bifacial_radiance (gendaylit + rtrace) for one month."""
    _setup_env()
    import bifacial_radiance as br
    import srvf

    label = task["label"]
    start_iso = task["start"]
    end_iso = task["end"]
    albedo = task["albedo"]
    work_root = task["work_root"]

    import datetime as dt
    start_d = dt.date.fromisoformat(start_iso)
    end_d = dt.date.fromisoformat(end_iso)

    w = srvf.prepare_weather_nasa_power(
        os.path.join(REPRO_DIR, "nasa_power_fairbanks_hourly_2019-2020.csv"))
    mask = (w.index.date >= start_d) & (w.index.date <= end_d)
    wm = w.loc[mask].copy()

    work = os.path.join(work_root, f"br_{label}")
    if os.path.exists(work):
        shutil.rmtree(work)
    os.makedirs(work, exist_ok=True)

    metdata = pd.DataFrame({
        "GHI": wm["ghi"].values,
        "DNI": wm["dni"].values,
        "DHI": wm["dhi"].values,
        "temp_air": wm["t2m"].values,
        "wind_speed": wm["ws"].values,
    }, index=wm.index)
    metadata = {
        "latitude": 64.8,
        "longitude": -147.7,
        "TZ": -10,
        "altitude": 133,
        "Name": f"Fairbanks_{label}",
    }

    t0 = time.time()
    demo = br.RadianceObj(f"fb_{label}", path=work)
    demo.setGround(albedo)
    demo.readWeatherData(metadata, metdata, label="center")
    mod = demo.makeModule(
        name="Sunpreme_GxB310",
        x=0.99, y=1.65, xgap=0.25, ygap=0.0, zgap=0.0, numpanels=1
    )
    sceneDict = {
        "tilt": 60.0,
        "pitch": 10.0,
        "clearance_height": 0.70,
        "azimuth": 180.0,
        "nMods": 4,
        "nRows": 1,
    }
    scene = demo.makeScene(module=mod, sceneDict=sceneDict)

    # Align demo.metdata.datetime back to wm.index
    n_tot = len(wm)
    front_arr = np.zeros(n_tot, dtype=float)
    rear_arr = np.zeros(n_tot, dtype=float)
    ts_to_pos = {ts: i for i, ts in enumerate(wm.index)}

    n_day = 0
    n_ok = 0
    n_fail = 0
    for idx, ts in enumerate(demo.metdata.datetime):
        pos = ts_to_pos.get(ts)
        if pos is None:
            continue
        ghi_v = float(wm["ghi"].iloc[pos])
        if ghi_v <= 0.0:
            continue
        n_day += 1
        try:
            sky = demo.gendaylit(idx)
            if not sky:
                n_fail += 1
                continue
            octfile = demo.makeOct(demo.getfilelist())
            if not octfile:
                n_fail += 1
                continue
            analysis = br.AnalysisObj(octfile, demo.basename)
            f_vals, b_vals = [], []
            for mw in (2, 3):
                fscan, bscan = analysis.moduleAnalysis(
                    scene, modWanted=mw, rowWanted=1, sensorsy=8
                )
                fres, bres = analysis.analysis(
                    octfile, f"{label}_{idx}_m{mw}", fscan, bscan
                )
                if fres is not None and bres is not None and "Wm2" in fres and "Wm2" in bres:
                    f_vals.append(float(np.mean(fres["Wm2"])))
                    b_vals.append(float(np.mean(bres["Wm2"])))
            if f_vals and b_vals:
                front_arr[pos] = float(np.mean(f_vals))
                rear_arr[pos] = float(np.mean(b_vals))
                n_ok += 1
            else:
                n_fail += 1
        except Exception:
            n_fail += 1

    # Clean up temp ray-tracing files for this month
    shutil.rmtree(work, ignore_errors=True)

    # Compute Qrear (Eq. 1, BF = 0.94) and electrical gain / NME via exact SRVF chain
    bf = 0.94
    t2m = wm["t2m"].values.astype(float)
    ws = wm["ws"].values.astype(float)
    g_bi = front_arr + bf * rear_arr
    t_bi = srvf.faiman_cell_temp(t2m, g_bi, ws)
    t_mo = srvf.faiman_cell_temp(t2m, front_arr, ws)
    ac_bi = srvf.ac_power(srvf.dc_power(288.0, g_bi, t_bi, -0.28))
    ac_mo = srvf.ac_power(srvf.dc_power(251.0, front_arr, t_mo, -0.42))

    qf = float(front_arr.sum())
    qr = float(rear_arr.sum())
    qrear_pct = bf * qr / (qf + qr) * 100.0 if (qf + qr) > 0 else float("nan")
    nme_bi = float(ac_bi.sum()) / 288.0
    nme_mo = float(ac_mo.sum()) / 251.0
    gain_pct = (nme_bi / nme_mo - 1.0) * 100.0 if nme_mo > 0 else float("nan")

    elapsed = time.time() - t0
    return {
        "month": label,
        "albedo": albedo,
        "n_hours_total": n_tot,
        "n_day_hours": n_day,
        "n_ok": n_ok,
        "n_fail": n_fail,
        "elapsed_s": round(elapsed, 1),
        "qfront_kwh_m2": round(qf / 1000.0, 2),
        "qrear_kwh_m2": round(qr / 1000.0, 2),
        "qrear_pct": round(qrear_pct, 2),
        "gain_pct": round(gain_pct, 2),
        "nme_bi_kwh_kwp": round(nme_bi, 2),
        "nme_mo_kwh_kwp": round(nme_mo, 2),
    }


def main():
    import argparse
    import subprocess
    import pike_model

    parser = argparse.ArgumentParser()
    parser.add_argument("--month", default=None, help="Run a single month worker")
    args = parser.parse_args()

    pike_rows = pike_model.load_pike_months()
    work_root = os.path.join(
        os.environ.get("BR_WORK_DIR", os.environ.get("GEMINI_WORKSPACE_DIR", "/tmp")), "br_fairbanks_parallel"
    )
    os.makedirs(work_root, exist_ok=True)

    if args.month is not None:
        match = [r for r in pike_rows if r["label"] == args.month]
        if not match:
            raise ValueError(f"Unknown month: {args.month}")
        r = match[0]
        res = run_single_month({
            "label": r["label"],
            "start": r["start"].isoformat(),
            "end": r["end"].isoformat(),
            "albedo": r["albedo"],
            "work_root": work_root,
        })
        out_m = os.path.join(work_root, f"result_{r['label']}.json")
        with open(out_m, "w") as f:
            json.dump(res, f, indent=2)
        print(
            f"  DONE {res['month']}: ok={res['n_ok']}/{res['n_day_hours']} "
            f"(fail={res['n_fail']}), Qrear={res['qrear_pct']:.2f}%, "
            f"gain={res['gain_pct']:.2f}%, front={res['qfront_kwh_m2']:.1f}, "
            f"rear={res['qrear_kwh_m2']:.1f} kWh/m2 [{res['elapsed_s']}s]",
            flush=True,
        )
        return

    pv_srvf = json.load(open(os.path.join(REPRO_DIR, "pike_validation.json")))
    sc_srvf = json.load(open(os.path.join(REPRO_DIR, "split_comparison.json")))

    t_all = time.time()
    print(f"Launching bifacial_radiance across {len(pike_rows)} months via subprocesses...", flush=True)
    procs = []
    for r in pike_rows:
        out_m = os.path.join(work_root, f"result_{r['label']}.json")
        if os.path.exists(out_m):
            print(f"  REUSE {r['label']} from {out_m}", flush=True)
            continue
        log_path = os.path.join(work_root, f"log_{r['label']}.txt")
        log_f = open(log_path, "w")
        p = subprocess.Popen(
            [sys.executable, os.path.abspath(__file__), "--month", r["label"]],
            stdout=log_f,
            stderr=subprocess.STDOUT,
            text=True,
        )
        procs.append((r["label"], p, log_f, log_path))

    for label, p, log_f, log_path in procs:
        p.wait()
        log_f.close()
        if p.returncode != 0:
            with open(log_path) as lf:
                tail = lf.read()[-2000:]
            raise RuntimeError(f"Month {label} failed (rc={p.returncode}):\n{tail}")
        with open(log_path) as lf:
            for line in lf:
                if "DONE " in line:
                    print(line.strip(), flush=True)

    results_by_month = {}
    for r in pike_rows:
        label = r["label"]
        with open(os.path.join(work_root, f"result_{label}.json")) as f:
            results_by_month[label] = json.load(f)

    ordered = [results_by_month[r["label"]] for r in pike_rows]

    # Compute summary metrics vs Pike measured & SRVF
    gain_meas = np.array([r["gain_meas_pct"] for r in pike_rows])
    qrear_meas = np.array([r["qrear_meas_pct"] for r in pike_rows])
    br_gain = np.array([x["gain_pct"] for x in ordered])
    br_qrear = np.array([x["qrear_pct"] for x in ordered])
    br_bi = np.array([x["nme_bi_kwh_kwp"] for x in ordered])
    br_mo = np.array([x["nme_mo_kwh_kwp"] for x in ordered])
    meas_bi = np.array([r["nme_bi_meas"] for r in sc_srvf["rows"]])
    meas_mo = np.array([r["nme_mo_meas"] for r in sc_srvf["rows"]])

    g_err = br_gain - gain_meas
    q_err = br_qrear - qrear_meas
    bi_err_pct = (br_bi - meas_bi) / meas_bi * 100.0
    mo_err_pct = (br_mo - meas_mo) / meas_mo * 100.0

    summary = {
        "h_m": 0.70,
        "elapsed_total_s": round(time.time() - t_all, 1),
        "bifacial_radiance": {
            "gain_rmse_pp": round(float(np.sqrt(np.mean(g_err ** 2))), 2),
            "gain_bias_pp": round(float(np.mean(g_err)), 2),
            "qrear_rmse_pp": round(float(np.sqrt(np.mean(q_err ** 2))), 2),
            "qrear_bias_pp": round(float(np.mean(q_err)), 2),
            "gain_minus_qrear_bias_pp": round(float(np.mean(g_err) - np.mean(q_err)), 2),
            "nme_bi_rmse_kwh_kwp": round(float(np.sqrt(np.mean((br_bi - meas_bi) ** 2))), 2),
            "nme_bi_bias_pct_mean": round(float(np.mean(bi_err_pct)), 1),
            "nme_mo_rmse_kwh_kwp": round(float(np.sqrt(np.mean((br_mo - meas_mo) ** 2))), 2),
            "nme_mo_bias_pct_mean": round(float(np.mean(mo_err_pct)), 1),
        },
        "srvf_h070": {
            "gain_rmse_pp": pv_srvf["per_h"]["0.7"]["gain_rmse_pp"],
            "gain_bias_pp": pv_srvf["per_h"]["0.7"]["gain_bias_pp"],
            "qrear_rmse_pp": pv_srvf["per_h"]["0.7"]["qrear_rmse_pp"],
            "qrear_bias_pp": pv_srvf["per_h"]["0.7"]["qrear_bias_pp"],
            "gain_minus_qrear_bias_pp": round(
                pv_srvf["per_h"]["0.7"]["gain_bias_pp"] - pv_srvf["per_h"]["0.7"]["qrear_bias_pp"], 2
            ),
            "nme_bi_rmse_kwh_kwp": sc_srvf["summary"]["nme_bi_rmse_kwh_kwp"],
            "nme_bi_bias_pct_mean": sc_srvf["summary"]["nme_bi_bias_pct_mean"],
            "nme_mo_rmse_kwh_kwp": sc_srvf["summary"]["nme_mo_rmse_kwh_kwp"],
            "nme_mo_bias_pct_mean": sc_srvf["summary"]["nme_mo_bias_pct_mean"],
        },
    }

    # Merge monthly comparison
    srvf_g = pv_srvf["per_h"]["0.7"]["gain_pred"]
    srvf_q = pv_srvf["per_h"]["0.7"]["qrear_pred"]
    for i, row in enumerate(ordered):
        row["gain_meas_pct"] = float(gain_meas[i])
        row["gain_srvf_pct"] = round(float(srvf_g[i]), 2)
        row["qrear_meas_pct"] = float(qrear_meas[i])
        row["qrear_srvf_pct"] = round(float(srvf_q[i]), 2)
        row["nme_bi_meas"] = float(meas_bi[i])
        row["nme_bi_srvf"] = float(sc_srvf["rows"][i]["nme_bi_mod"])
        row["nme_mo_meas"] = float(meas_mo[i])
        row["nme_mo_srvf"] = float(sc_srvf["rows"][i]["nme_mo_mod"])

    out_path = os.path.join(HERE, "br_hourly_h070.json")
    with open(out_path, "w") as f:
        json.dump({"summary": summary, "months": ordered}, f, indent=2)

    print("\n=== FINAL SUMMARY (h = 0.70 m, NASA POWER, 10 months) ===")
    print(json.dumps(summary, indent=2))
    print("Saved:", out_path)


if __name__ == "__main__":
    main()
