#!/usr/bin/env python3
"""Singapore Qrear bounds (H3' + H5') — A14/A15 as approved by Opus 5.5.

Model: SRVF (srvf.py, A10/A12-corrected geometry) via pike_model.Precompute
(A9 J1 stretched grid). Front POA is the E5 treatment (Perez beam+sky +
albedo x SRVF front ground term). Weather: PVGIS-ERA5 TMY Singapore
(1.35 N, 103.82 E), same file as Stage 2 (tmy_singapore.json). Wind is
supplied as a constant 2 m/s (TMY WS10m is corrupt, see pike_model.py);
wind plays no role here because only irradiance quantities are used.

Grid (A14 R3 as amended by A15):
  tilt {0, 10, 20, 30} deg x h {0.40, 0.70, 1.00} m x albedo {0.20, 0.50}
  + close-mounted h {0.10, 0.20, 0.30} m at tilt 10 deg (extrapolation
    beyond the swept clearance range, labelled as such)
  H5' one-at-a-time at tilt 10 / h 0.70 / albedo 0.20: h +/-0.30 m,
  albedo +/-0.05 (extra runs 0.15, 0.25), tilt +/-10 deg (0, 20 deg
  read off the grid).

Qrear is Eq. 4 as printed: BF * sum(Qrear) / (sum(QPOA) + sum(Qrear)),
BF = 0.94 (the Pike module's measured bifaciality, stated explicitly;
the same BF as the validated Pike case). The raw rear share
sum(Qrear)/(sum(QPOA)+sum(Qrear)) is reported alongside, so no result
depends on one module's BF. Annual sums over the 8760 TMY hours.
NO gain / yield claim is computed: the irradiance-to-gain conversion
is the rejected chain (P2).

Labels (A15 Fix 2, mandatory): Singapore values are model predictions
outside the validated tilt range; close-mounted values are outside the
swept clearance range. The application also extrapolates in latitude,
solar geometry and climate (64.8 N to 1.35 N). Absolute rear kWh/m2/yr
inherits the E5 front-POA treatment and was not itself validated; H2
validated the Qrear share only — the share is given primacy.

Run: ./venv/bin/python repro/singapore_qrear.py
Outputs: repro/singapore_qrear.json, repro/singapore_qrear.md
"""
import hashlib
import json
import math
import os
import sys
from datetime import datetime, timezone

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from pike_model import Precompute
from srvf import SRVFGeometry, STRETCHED_GRID_BANDS, solar_position

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
REPRO = os.path.join(BASE, 'repro')
TMY = os.path.join(REPRO, 'tmy_singapore.json')
BF = 0.94
TILTS = [0, 10, 20, 30]
H_MAIN = [0.40, 0.70, 1.00]
H_CLOSE = [0.10, 0.20, 0.30]
ALBEDOS = [0.20, 0.50]
ALBEDOS_H5 = [0.15, 0.25]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def load_tmy_singapore(path):
    """PVGIS TMY JSON -> DataFrame indexed by Singapore local time.
    The PVGIS file carries a +0.5 h irradiance time offset; the index is
    shifted by +30 min to align irradiance with solar position (amendment
    A17, 2026-12-11, independent recomputation commissioned by the author; PVGIS 5 user manual time definition).
    """
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    rows = data["outputs"]["tmy_hourly"]
    times_utc = pd.to_datetime(
        [r["time(UTC)"] for r in rows], format="%Y%m%d:%H%M", utc=True)
    idx = times_utc.tz_convert("Asia/Singapore") + pd.Timedelta(minutes=30)
    df = pd.DataFrame({
        "ghi": [r["G(h)"] for r in rows],
        "dni": [r["Gb(n)"] for r in rows],
        "dhi": [r["Gd(h)"] for r in rows],
        "t2m": [r["T2m"] for r in rows],
        "ws": 2.0,  # TMY WS10m is corrupt; fixed 2 m/s; unused for irradiance
    }, index=idx)
    return df


def qrear_share(qf, qr, bf=BF):
    """Eq. 4 as printed (percent) and the raw rear share (percent)."""
    tot = qf + qr
    if tot <= 0:
        return float("nan"), float("nan")
    return 100.0 * bf * qr / tot, 100.0 * qr / tot


def main():
    w = load_tmy_singapore(TMY)
    print(f"TMY rows: {len(w)}  span: {w.index.min()} .. {w.index.max()}",
          flush=True)
    months = [(m, w.index.month == m) for m in range(1, 13)]

    results = {
        "meta": {
            "model": "SRVF via pike_model.Precompute, A9 J1 stretched grid, "
                     "A10/A12-corrected geometry",
            "weather": "PVGIS-ERA5 TMY Singapore, 1.35 N, 103.82 E",
            "tmy_sha256": sha256(TMY),
            "tmy_rows": len(w),
            "front_poa": "E5 treatment (Perez beam+sky + albedo x SRVF "
                         "front ground term)",
            "bf": BF,
            "bf_note": "Pike module measured bifaciality (Sunpreme, Sandia "
                       "flash test); same BF as the validated Pike case",
            "qrear_definition": "Eq. 4 as printed: BF*sum(Qrear)/"
                                "(sum(QPOA)+sum(Qrear)), annual sums",
            "label": ("Model predictions outside the validated tilt range "
                      "(60 deg, Fairbanks 64.8 N); close-mounted values "
                      "outside the swept clearance range 0.40-1.00 m; "
                      "application extrapolates in latitude, solar geometry "
                      "and climate (64.8 N to 1.35 N). Absolute rear "
                      "kWh/m2/yr inherits the E5 front-POA treatment and "
                      "was not itself validated; H2 validated the Qrear "
                      "share only."),
            "token_usage_subrouter": "0 in / 0 out (local Python only)",
        },
        "grid": {},
        "monthly_reference": {},
        "h5_sensitivity": {},
        "self_check": {},
    }

    # ---- main grid + close-mounted (tilt 10) ----
    for tilt in TILTS:
        # carrier Precompute at h=0.70 gives the Perez beam+sky (tilt-only)
        carrier = Precompute(w, 1.35, 103.82, h=0.70, tilt_deg=float(tilt))
        fbs = carrier.front_beam_sky(carrier.dni, carrier.dhi, carrier.ghi)
        h_values = H_MAIN + (H_CLOSE if tilt == 10 else [])
        for h in h_values:
            print(f"tilt {tilt} deg, h = {h:.2f} m ...", flush=True)
            pre = (carrier if h == 0.70 else
                   Precompute(w, 1.35, 103.82, h=h, tilt_deg=float(tilt)))
            for alb in ALBEDOS:
                parts = pre.hourly_parts(alb, fbs=fbs)
                qf = float(parts["front_e5"].sum())
                qr = float(parts["rear"].sum())
                q_eq4, q_raw = qrear_share(qf, qr)
                key = f"tilt{tilt}_h{h:.2f}_alb{alb:.2f}"
                results["grid"][key] = {
                    "tilt_deg": tilt, "h_m": h, "albedo": alb,
                    "annual_front_poa_kwh_m2": round(qf / 1000.0, 1),
                    "annual_rear_kwh_m2": round(qr / 1000.0, 1),
                    "qrear_eq4_bf0p94_pct": round(q_eq4, 2),
                    "rear_share_raw_pct": round(q_raw, 2),
                    "extrapolation": ("close-mounted, outside swept "
                                      "clearance range" if h < 0.40 else
                                      "outside validated tilt range"),
                }
            # monthly Qrear for the reference case only
            if tilt == 10 and h == 0.70:
                for alb in ALBEDOS:
                    parts = pre.hourly_parts(alb, fbs=fbs)
                    mon = {}
                    for m, msk in months:
                        qf_m = float(parts["front_e5"][msk].sum())
                        qr_m = float(parts["rear"][msk].sum())
                        q_eq4, q_raw = qrear_share(qf_m, qr_m)
                        mon[str(m)] = {
                            "qrear_eq4_bf0p94_pct": round(q_eq4, 2),
                            "rear_share_raw_pct": round(q_raw, 2),
                            "front_kwh_m2": round(qf_m / 1000.0, 1),
                            "rear_kwh_m2": round(qr_m / 1000.0, 1),
                        }
                    results["monthly_reference"][f"alb{alb:.2f}"] = mon
        # self-check: one geometry per tilt vs direct srvf rear_and_front_parts
        if tilt == 10:
            pre = carrier
            zen, azm = pre.zen, pre.azm
            day = (pre.ghi > 0) & (np.cos(zen) > 0)
            idx = np.where(day)[0][:500]
            gu, sb, fg = pre.geom.rear_and_front_parts(
                pre.ghi[idx], pre.dhi[idx], pre.dni[idx], zen[idx], azm[idx])
            parts = pre.hourly_parts(0.20, fbs=fbs)
            rear_ref = np.clip(0.20 * gu + sb, 0.0, None)
            dev = abs(parts["rear"][idx].sum() - rear_ref.sum()) / rear_ref.sum() * 100
            results["self_check"]["rear_vs_direct_srvf_pct"] = round(float(dev), 4)
            print(f"  self-check rear vs direct srvf: {dev:.4f}%", flush=True)

    # ---- H5' one-at-a-time sensitivity at tilt 10 / h 0.70 / albedo 0.20 ----
    base = results["grid"]["tilt10_h0.70_alb0.20"]["qrear_eq4_bf0p94_pct"]
    sens = {"base": {"tilt_deg": 10, "h_m": 0.70, "albedo": 0.20,
                     "qrear_eq4_bf0p94_pct": base}}
    # albedo +/-0.05 (extra runs on the carrier geometry)
    carrier10 = Precompute(w, 1.35, 103.82, h=0.70, tilt_deg=10.0)
    fbs10 = carrier10.front_beam_sky(carrier10.dni, carrier10.dhi,
                                     carrier10.ghi)
    for alb in ALBEDOS_H5:
        parts = carrier10.hourly_parts(alb, fbs=fbs10)
        q_eq4, _ = qrear_share(float(parts["front_e5"].sum()),
                               float(parts["rear"].sum()))
        sens[f"albedo_{alb:.2f}"] = {
            "qrear_eq4_bf0p94_pct": round(q_eq4, 2),
            "delta_pp": round(q_eq4 - base, 2)}
    # h and tilt variations read off the grid (albedo 0.20)
    for h in (0.40, 1.00):
        v = results["grid"][f"tilt10_h{h:.2f}_alb0.20"]["qrear_eq4_bf0p94_pct"]
        sens[f"h_{h:.2f}"] = {"qrear_eq4_bf0p94_pct": v,
                              "delta_pp": round(v - base, 2)}
    for t in (0, 20):
        v = results["grid"][f"tilt{t}_h0.70_alb0.20"]["qrear_eq4_bf0p94_pct"]
        sens[f"tilt_{t}"] = {"qrear_eq4_bf0p94_pct": v,
                             "delta_pp": round(v - base, 2)}
    results["h5_sensitivity"] = sens
    print("H5' sensitivity (delta pp vs base):",
          {k: v.get("delta_pp") for k, v in sens.items() if "delta_pp" in v},
          flush=True)

    with open(os.path.join(REPRO, "singapore_qrear.json"), "w") as f:
        json.dump(results, f, indent=2)

    # ---- human-readable summary ----
    lines = ["# Singapore Qrear bounds (H3') and sensitivity (H5')",
             "",
             "Model: SRVF via pike_model.Precompute, A9 J1 stretched grid, "
             "A10/A12-corrected geometry. Front POA: E5 treatment (Perez "
             "beam+sky + albedo x SRVF front ground term).",
             "Weather: PVGIS-ERA5 TMY Singapore (1.35 N, 103.82 E), 8760 h.",
             "Qrear is Eq. 4 as printed with BF = 0.94 (Pike module measured "
             "bifaciality). Raw rear share reported alongside.",
             "",
             "**Mandatory label (A15 Fix 2):** Singapore values are model "
             "predictions outside the validated tilt range (60 deg, "
             "Fairbanks 64.8 N); close-mounted values are outside the swept "
             "clearance range 0.40-1.00 m. The application also extrapolates "
             "in latitude, solar geometry and climate (64.8 N to 1.35 N: "
             "near-zenith sun, a different under-module shadow position, "
             "and a high diffuse fraction). Absolute rear kWh/m2/yr inherits "
             "the E5 front-POA treatment and was not itself validated; H2 "
             "validated the Qrear share only.",
             "",
             "## Annual Qrear, Eq. 4 with BF = 0.94 (%)",
             "",
             "Rows: tilt (deg). Columns: h (m) / albedo.",
             ""]
    for tilt in TILTS:
        row = []
        for h in H_MAIN:
            for alb in ALBEDOS:
                v = results["grid"][f"tilt{tilt}_h{h:.2f}_alb{alb:.2f}"]
                row.append(f"h{h:.2f}/a{alb:.2f}: {v['qrear_eq4_bf0p94_pct']}")
        lines.append(f"- tilt {tilt}: " + "  ".join(row))
    lines.append("")
    lines.append("## Close-mounted, tilt 10 (extrapolation, Eq. 4 %)")
    for h in H_CLOSE:
        row = []
        for alb in ALBEDOS:
            v = results["grid"][f"tilt10_h{h:.2f}_alb{alb:.2f}"]
            row.append(f"a{alb:.2f}: {v['qrear_eq4_bf0p94_pct']}")
        lines.append(f"- h {h:.2f} m: " + "  ".join(row))
    lines.append("")
    lines.append("## Annual rear irradiance (kWh/m2/yr) — secondary to the share")
    for tilt in TILTS:
        row = []
        for h in H_MAIN:
            for alb in ALBEDOS:
                v = results["grid"][f"tilt{tilt}_h{h:.2f}_alb{alb:.2f}"]
                row.append(f"h{h:.2f}/a{alb:.2f}: {v['annual_rear_kwh_m2']}")
        lines.append(f"- tilt {tilt}: " + "  ".join(row))
    lines.append("")
    lines.append("## H5' one-at-a-time sensitivity at tilt 10 / h 0.70 / albedo 0.20")
    lines.append(f"- base Qrear (Eq. 4): {base}%")
    for k, v in sens.items():
        if "delta_pp" in v:
            lines.append(f"- {k}: {v['qrear_eq4_bf0p94_pct']}% "
                         f"(delta {v['delta_pp']:+.2f} pp)")
    lines.append("")
    lines.append("## Self-check")
    lines.append(f"- rear vs direct srvf.rear_and_front_parts (500 daylight "
                 f"hours, tilt 10, h 0.70): "
                 f"{results['self_check']['rear_vs_direct_srvf_pct']}% deviation")
    with open(os.path.join(REPRO, "singapore_qrear.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print(open(os.path.join(REPRO, "singapore_qrear.md")).read(), flush=True)


if __name__ == "__main__":
    main()
