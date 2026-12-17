"""Gain-gap diagnostic (investigation AFTER the Pike validation FAIL — NOT a
re-tune, NOT validation).

The validation verdict is FAIL: H1 (gain) fails at all 7 h values (RMSE
4.23–5.47 pp, bias +3.64 to +4.94 pp, coverage 3/10) while H2 (Qrear)
passes at all 7 h values. Per the registered falsification rule (A1) the
SRVF model as stated is rejected; no parameter is re-tuned to fit. This
script only sizes the two candidate mechanisms A1 names (temperature
model, clipping) so the failure report can state a diagnosed cause with
numbers:

1. Modelled clipping loss per module in Mar/Apr 2020 (bifacial and
   monofacial) vs Pike's reported 1.3/1.4 kWh per south bifacial module
   (Pike §4.1, Table 3) — is the model under-clipping?
2. Modelled bifacial-vs-monofacial cell-temperature difference (daytime
   mean, per month) — how large is the temperature channel?
3. Diagnostic sensitivity ONLY: gain recomputed with the bifacial cell
   temperature raised by +3 K and +5 K (uniform shift, no fitting) — how
   much temperature error would be needed to close a ~5 pp gain gap?
   This is a sizing exercise; the shifted temperatures are NOT adopted.

Run: ./venv/bin/python repro/gain_gap_diagnostic.py
Outputs: repro/gain_gap_diagnostic.json (stdout prints the table)
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from srvf import (prepare_weather_nasa_power, faiman_cell_temp, dc_power,
                  ac_power)
from pike_model import Precompute, load_pike_months

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
REPRO = os.path.join(BASE, 'repro')


def main():
    w = prepare_weather_nasa_power(os.path.join(REPRO, 'nasa_power_fairbanks_hourly_2019-2020.csv'))
    months = load_pike_months()
    labels = [m["label"] for m in months]
    gain_meas = {m["label"]: m["gain_meas_pct"] for m in months}
    print("precompute h = 0.70 m ...", flush=True)
    pre = Precompute(w, 64.8, -147.7, h=0.70, tilt_deg=60.0)
    rows = []
    for m in months:
        parts = pre.hourly_parts(m["albedo"], ghi_scale=1.0)
        front, rear = parts["front_e5"], parts["rear"]
        g_bi = front + 0.94 * rear
        t_bi = faiman_cell_temp(pre.t2m, g_bi, pre.ws)
        t_mo = faiman_cell_temp(pre.t2m, front, pre.ws)
        dc_bi = dc_power(288.0, g_bi, t_bi, -0.28)
        dc_mo = dc_power(251.0, front, t_mo, -0.42)
        ac_bi = ac_power(dc_bi)
        ac_mo = ac_power(dc_mo)
        clip_bi = np.clip(0.97 * np.clip(dc_bi, 0.0, None) - ac_bi, 0.0, None)
        clip_mo = np.clip(0.97 * np.clip(dc_mo, 0.0, None) - ac_mo, 0.0, None)
        msk = (w.index.date >= m["start"]) & (w.index.date <= m["end"])
        day = msk & pre.day
        nme_bi = float(ac_bi[msk].sum()) / 288.0
        nme_mo = float(ac_mo[msk].sum()) / 251.0
        gain = (nme_bi / nme_mo - 1.0) * 100.0
        # diagnostic temperature shifts (sizing only, not adopted)
        gains_shift = {}
        for dT in (3.0, 5.0):
            dc_bi_s = dc_power(288.0, g_bi, t_bi + dT, -0.28)
            ac_bi_s = ac_power(dc_bi_s)
            nme = float(ac_bi_s[msk].sum()) / 288.0
            gains_shift[f"plus_{int(dT)}K"] = round((nme / nme_mo - 1.0) * 100.0, 2)
        rows.append({
            "month": m["label"],
            "gain_meas_pct": gain_meas[m["label"]],
            "gain_pred_pct": round(float(gain), 2),
            "gain_err_pp": round(float(gain - gain_meas[m["label"]]), 2),
            "clip_bi_kwh_per_module": round(float(clip_bi[msk].sum()) / 1000.0, 3),
            "clip_mo_kwh_per_module": round(float(clip_mo[msk].sum()) / 1000.0, 3),
            "clip_hours_bi": int((clip_bi[msk] > 0).sum()),
            "daytime_mean_t_bi_minus_t_mo_K": round(float((t_bi[day] - t_mo[day]).mean()), 2),
            "daytime_mean_t_bi_C": round(float(t_bi[day].mean()), 1),
            "gain_with_t_bi_plus_3K_pct": gains_shift["plus_3K"],
            "gain_with_t_bi_plus_5K_pct": gains_shift["plus_5K"],
        })
        r = rows[-1]
        print(f"{r['month']}: gain meas {r['gain_meas_pct']:.0f} pred "
              f"{r['gain_pred_pct']:.2f} err {r['gain_err_pp']:+.2f} pp | "
              f"clip bi {r['clip_bi_kwh_per_module']:.3f} kWh "
              f"({r['clip_hours_bi']} h) mono {r['clip_mo_kwh_per_module']:.3f} kWh | "
              f"dT bi-mo {r['daytime_mean_t_bi_minus_t_mo_K']:+.2f} K "
              f"(t_bi {r['daytime_mean_t_bi_C']:.1f} C) | gain +3K "
              f"{r['gain_with_t_bi_plus_3K_pct']:.2f} +5K "
              f"{r['gain_with_t_bi_plus_5K_pct']:.2f}", flush=True)
    out = {"h_m": 0.70,
           "note": ("Diagnostic only. Pike's modelled clipping loss is 1.3/1.4 kWh "
                    "per south bifacial module, Mar+Apr 2020 (their Fig. 6, §4.1). "
                    "Temperature shifts are a sizing exercise, not a fit: "
                    "no parameter is changed in the model."),
           "rows": rows}
    with open(os.path.join(REPRO, "gain_gap_diagnostic.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("wrote gain_gap_diagnostic.json")


if __name__ == "__main__":
    main()
