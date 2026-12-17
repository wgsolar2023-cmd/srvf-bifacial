"""Split comparison (revision task 7): compare modelled vs measured monthly
NME separately for the bifacial and monofacial modules, to localise the
gain gap to one side.

Uses ONLY existing data/code:
- digitised measured NME per module (repro/pike2021_validation_data.csv,
  read off Pike Fig. 3 bar heights, +/-2-3 kWh/kWp per reading);
- the existing SRVF engine (pike_model.monthly_power, h=0.70 m central run,
  monthly albedo, BF 0.94, GHI scale 1.0, P_flash 288/251 W — the same
  denominators as Pike Eq. 1, which normalises by flash-test Pmp).

Pairing rule follows Pike: Oct 2019, Mar 2020, Apr 2020 use S60B2/S60M2
only (S60M1 suspected MPPT fault); other months use the mean of both
modules of each type. No parameters re-tuned; no new data invented.
Writes split_comparison.json + split_comparison.md next to this script.
"""
import csv
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from srvf import prepare_weather_nasa_power
from pike_model import Precompute, load_pike_months, monthly_power

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
REPRO = os.path.join(BASE, 'repro')
FAULT_MONTHS = {"2019-10", "2020-03", "2020-04"}  # S60M1 MPPT fault: B2/M2 only


def load_measured():
    rows = []
    with open(os.path.join(REPRO, 'pike2021_validation_data.csv')) as f:
        lines = [ln for ln in f if not ln.startswith('#')]
    for r in csv.DictReader(lines):
        rows.append(r)
    return rows


def main():
    meas = load_measured()
    months = load_pike_months()
    labels = [m["label"] for m in months]

    w = prepare_weather_nasa_power(os.path.join(REPRO, 'nasa_power_fairbanks_hourly_2019-2020.csv'))
    print("precompute h = 0.70 m ...", flush=True)
    pre = Precompute(w, 64.8, -147.7, h=0.70, tilt_deg=60.0)
    fbs = pre.front_beam_sky(pre.dni, pre.dhi, pre.ghi)
    old = pre.front_old_ground(pre.dni, pre.dhi, ghi=pre.ghi)
    front_all = np.zeros(pre.ghi.size)
    rear_all = np.zeros(pre.ghi.size)
    for m in months:
        parts = pre.hourly_parts(m["albedo"], ghi_scale=1.0, fbs=fbs, old_ground=old)
        msk = (w.index.date >= m["start"]) & (w.index.date <= m["end"])
        front_all[msk] = parts["front_e5"][msk]
        rear_all[msk] = parts["rear"][msk]
    res = monthly_power(pre, {"front_e5": front_all, "rear": rear_all},
                        [(m["label"], m["start"], m["end"]) for m in months],
                        bf=0.94)

    out_rows = []
    for r, m in zip(meas, months):
        lb = m["label"]
        b1, b2 = float(r['nme_b1_kwh_kwp']), float(r['nme_b2_kwh_kwp'])
        m1, m2 = float(r['nme_m1_kwh_kwp']), float(r['nme_m2_kwh_kwp'])
        if lb in FAULT_MONTHS:
            nme_b_meas, nme_m_meas = b2, m2
            pair = "B2/M2 only (S60M1 MPPT fault)"
        else:
            nme_b_meas, nme_m_meas = (b1 + b2) / 2.0, (m1 + m2) / 2.0
            pair = "mean of B1/B2, mean of M1/M2"
        # NME-implied gain from the digitised NME (same pairing rule as Pike Eq. 2)
        if lb in FAULT_MONTHS:
            gain_nme = (b2 / m2 - 1.0) * 100.0
        else:
            gain_nme = ((b1 + b2) / (m1 + m2) - 1.0) * 100.0
        nme_b_mod = res[lb]["nme_bi_kwh_kwp"]
        nme_m_mod = res[lb]["nme_mono_kwh_kwp"]
        out_rows.append({
            "month": lb,
            "pairing": pair,
            "nme_bi_meas": round(nme_b_meas, 1),
            "nme_bi_mod": nme_b_mod,
            "nme_bi_err": round(nme_b_mod - nme_b_meas, 1),
            "nme_bi_err_pct": round((nme_b_mod - nme_b_meas) / nme_b_meas * 100, 1),
            "nme_mo_meas": round(nme_m_meas, 1),
            "nme_mo_mod": nme_m_mod,
            "nme_mo_err": round(nme_m_mod - nme_m_meas, 1),
            "nme_mo_err_pct": round((nme_m_mod - nme_m_meas) / nme_m_meas * 100, 1),
            "gain_printed": float(r['gain_meas_pct']),
            "gain_from_digitised_nme": round(gain_nme, 1),
            "gain_mod": res[lb]["gain_pct"],
        })

    def rmse_bias(errs):
        e = np.array(errs, dtype=float)
        return round(float(np.sqrt((e ** 2).mean())), 2), round(float(e.mean()), 2)

    b_err = [r["nme_bi_err"] for r in out_rows]
    m_err = [r["nme_mo_err"] for r in out_rows]
    b_pct = [r["nme_bi_err_pct"] for r in out_rows]
    m_pct = [r["nme_mo_err_pct"] for r in out_rows]
    summary = {
        "h_m": 0.70,
        "n_months": len(out_rows),
        "nme_bi_rmse_kwh_kwp": rmse_bias(b_err)[0],
        "nme_bi_bias_kwh_kwp": rmse_bias(b_err)[1],
        "nme_bi_bias_pct_mean": round(float(np.mean(b_pct)), 1),
        "nme_mo_rmse_kwh_kwp": rmse_bias(m_err)[0],
        "nme_mo_bias_kwh_kwp": rmse_bias(m_err)[1],
        "nme_mo_bias_pct_mean": round(float(np.mean(m_pct)), 1),
        "months_bi_overpredicted": sum(1 for e in b_err if e > 0),
        "months_mo_overpredicted": sum(1 for e in m_err if e > 0),
        "months_mo_underpredicted": sum(1 for e in m_err if e < 0),
        "digitisation_uncertainty_kwh_kwp_per_reading": "+/-2-3",
    }
    with open(os.path.join(REPRO, 'split_comparison.json'), 'w') as f:
        json.dump({"rows": out_rows, "summary": summary}, f, indent=2)
    with open(os.path.join(REPRO, 'split_comparison.md'), 'w') as f:
        f.write("# Split comparison: modelled vs measured NME by module type (h = 0.70 m, central run)\n\n")
        f.write("Measured NME read off Pike Fig. 3 bar heights (+/-2-3 kWh/kWp per reading). "
                "Modelled NME from monthly_power (P_flash 288/251 W, same denominators as Pike Eq. 1). "
                "Oct 2019 / Mar 2020 / Apr 2020 use B2/M2 only (S60M1 MPPT fault).\n\n")
        f.write("| month | NME bi meas | NME bi mod | err bi | err bi % | NME mo meas | NME mo mod | err mo | err mo % | gain printed | gain from digitised NME | gain mod |\n")
        f.write("|---|---|---|---|---|---|---|---|---|---|---|---|\n")
        for r in out_rows:
            f.write(f"| {r['month']} | {r['nme_bi_meas']} | {r['nme_bi_mod']} | {r['nme_bi_err']:+.1f} | {r['nme_bi_err_pct']:+.1f} | "
                    f"{r['nme_mo_meas']} | {r['nme_mo_mod']} | {r['nme_mo_err']:+.1f} | {r['nme_mo_err_pct']:+.1f} | "
                    f"{r['gain_printed']:.0f} | {r['gain_from_digitised_nme']:.1f} | {r['gain_mod']:.2f} |\n")
        f.write(f"\nSummary: {json.dumps(summary, indent=2)}\n")
    print(json.dumps({"rows": out_rows, "summary": summary}, indent=2))


if __name__ == "__main__":
    main()
