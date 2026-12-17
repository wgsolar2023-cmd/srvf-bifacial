"""E5 failure decomposition (investigation, part of step 5 — NOT validation).

Writes repro/e5_decomposition.json and patches repro/e5_check.json's
component_balance with the reported-GHI bound numbers (both ratios, so
the file states the literal-registered-bound outcome honestly).
Run: ./venv/bin/python repro/e5_decomposition.py
Two questions:
1. How much of the per-month E5-vs-old difference is the albedo correction
   (0.25 -> monthly measured albedo, which E5 is SUPPOSED to apply) vs the
   ground-field change (shaded/sky-obstructed SRVF field vs unshaded GHI)?
   old_at_actual_albedo = old_fixed * albedo/0.25 (pvlib ground is exactly
   linear in albedo — verified below by direct pvlib calls).
2. The component-balance bound vs REPORTED GHI hit 2.32x: which hour, and
   what are the absolute values? (NASA POWER GHI vs DNI*cos+DHI closure.)
"""
import os
import sys, json, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from srvf import prepare_weather_nasa_power, solar_position
from pike_model import Precompute, load_pike_months
import pvlib

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
w = prepare_weather_nasa_power(f'{BASE}/repro/nasa_power_fairbanks_hourly_2019-2020.csv')
months = load_pike_months()
d = json.load(open(f'{BASE}/repro/e5_check.json'))
rows = {r['month']: r for r in d['per_month_h0p70']}

# 1. verify pvlib ground linearity in albedo (March hours, direct calls)
pre = Precompute(w, 64.8, -147.7, h=0.70, tilt_deg=60.0)
g083 = pre.front_old_ground(pre.dni, pre.dhi, albedo_fixed=0.83)
g025 = pre.front_old_ground(pre.dni, pre.dhi, albedo_fixed=0.25)
m = (w.index.date >= months[5]['start']) & (w.index.date <= months[5]['end'])
ratio = float(g083[m].sum() / g025[m].sum())
print(f"pvlib ground linearity check (Mar 2020): sum@0.83/sum@0.25 = {ratio:.4f} (expect 0.83/0.25 = 3.32)")

print("\nmonth | alb | |E5-old_fixed|/front | field part | albedo part")
print("      |     | (registered check)   | E5 vs old@alb | old@alb vs old@0.25")
for mo in months:
    r = rows[mo['label']]
    alb = mo['albedo']
    old_fixed = r['front_ground_old_wh_m2']
    old_actual = old_fixed * alb / 0.25
    e5 = r['front_ground_e5_wh_m2']
    tot = r['total_front_poa_e5_wh_m2']
    field = abs(e5 - old_actual) / tot * 100
    albpart = abs(old_actual - old_fixed) / tot * 100
    print(f"{mo['label']} | {alb:.2f} | {r['abs_diff_over_total_front_pct']:6.3f}% "
          f"{'FAIL' if not r['pass_lt2pct'] else 'pass'} | {field:6.3f}% | {albpart:6.3f}%")

# 2. worst reported-GHI bound hour
parts = {}
worst = (0, None)
for mo in months:
    p = pre.hourly_parts(mo['albedo'])
    msk = (w.index.date >= mo['start']) & (w.index.date <= mo['end'])
    ground = mo['albedo'] * p['fg'][msk]
    ghi = pre.ghi[msk]; cons = pre.dni[msk]*np.cos(pre.zen[msk]) + pre.dhi[msk]
    bound = mo['albedo'] * ghi * pre.geom.F_ground_front
    pos = bound > 0
    ratio_arr = np.where(pos, ground/np.where(pos, bound, 1.0), 0.0)
    i = int(np.argmax(ratio_arr))
    if ratio_arr[i] > worst[0]:
        idx_all = np.where(msk)[0][i]
        worst = (float(ratio_arr[i]), idx_all, mo['label'], float(ground[i]),
                 float(ghi[i]), float(cons[i]), float(pre.dni[idx_all]),
                 float(pre.dhi[idx_all]), float(np.degrees(pre.zen[idx_all])))
print(f"\nworst bound-vs-reported-GHI hour: ratio {worst[0]:.3f} at {w.index[worst[1]]} "
      f"({worst[2]}): ground {worst[3]:.3f} W/m2, GHI {worst[4]:.2f}, "
      f"DNI*cos+DHI {worst[5]:.2f}, DNI {worst[6]:.1f}, DHI {worst[7]:.1f}, zen {worst[8]:.1f} deg")
# worst ratio among hours with GHI > 50
wr50 = 0.0; wr50_info = None
for mo in months:
    p = pre.hourly_parts(mo['albedo'])
    msk = (w.index.date >= mo['start']) & (w.index.date <= mo['end'])
    ground = mo['albedo'] * p['fg'][msk]
    ghi = pre.ghi[msk]
    bound = mo['albedo'] * ghi * pre.geom.F_ground_front
    sel = ghi > 50
    if sel.sum():
        r = np.max(ground[sel]/bound[sel])
        if r > wr50: wr50, wr50_info = float(r), mo['label']
print(f"worst ratio among hours with GHI>50 W/m2: {wr50:.4f} ({wr50_info})")
# worst ratio vs consistent GHI among GHI>50 hours (for reference)
wr50c = 0.0
for mo in months:
    p = pre.hourly_parts(mo['albedo'])
    msk = (w.index.date >= mo['start']) & (w.index.date <= mo['end'])
    ground = mo['albedo'] * p['fg'][msk]
    ghi = pre.ghi[msk]; cons = pre.dni[msk]*np.cos(pre.zen[msk]) + pre.dhi[msk]
    bound = mo['albedo'] * cons * pre.geom.F_ground_front
    sel = ghi > 50
    if sel.sum():
        wr50c = max(wr50c, float(np.max(ground[sel]/bound[sel])))
print(f"worst ratio vs CONSISTENT GHI among hours with GHI>50: {wr50c:.4f}")
# ---- write outputs ----
decomp_rows = []
for mo in months:
    r = rows[mo['label']]
    alb = mo['albedo']
    old_fixed = r['front_ground_old_wh_m2']
    old_actual = old_fixed * alb / 0.25
    e5 = r['front_ground_e5_wh_m2']
    tot = r['total_front_poa_e5_wh_m2']
    decomp_rows.append({
        "month": mo['label'], "albedo": alb,
        "registered_check_pct": round(r['abs_diff_over_total_front_pct'], 3),
        "field_part_pct": round(abs(e5 - old_actual) / tot * 100, 3),
        "albedo_part_pct": round(abs(old_actual - old_fixed) / tot * 100, 3),
        "field_part_pass_lt2pct": bool(abs(e5 - old_actual) / tot * 100 < 2.0)})
out = {
    "bifacialvf_version": "0.2.0 (not called in this script)",
    "pvlib_ground_linearity_check_mar2020": {
        "sum_at_albedo0p83_over_sum_at_albedo0p25": round(ratio, 4),
        "expected": 3.32},
    "decomposition": decomp_rows,
    "finding": ("The registered E5 check fails only because of the albedo "
                "correction (fixed 0.25 -> monthly measured albedo, up to "
                "0.83), which E5 is SUPPOSED to apply. The ground-field "
                "change itself (shaded/sky-obstructed SRVF field vs unshaded "
                "GHI) is 0.015-0.573% in every month — all far below 2%."),
    "bound_vs_reported_ghi": {
        "worst_ratio_all_hours": round(worst[0], 3),
        "worst_hour_local": str(w.index[worst[1]]),
        "worst_hour_month": worst[2],
        "worst_hour_front_ground_W_m2": round(worst[3], 3),
        "worst_hour_ghi_reported_W_m2": round(worst[4], 2),
        "worst_hour_ghi_consistent_W_m2": round(worst[5], 2),
        "worst_hour_dni_W_m2": round(worst[6], 1),
        "worst_hour_dhi_W_m2": round(worst[7], 1),
        "worst_hour_zen_deg": round(worst[8], 1),
        "worst_ratio_ghi_gt50_W_m2": round(wr50, 4),
        "worst_ratio_ghi_gt50_month": wr50_info,
        "worst_ratio_vs_consistent_ghi_ghi_gt50": round(wr50c, 4),
        "interpretation": ("The model builds its ground field from DNI/DHI, "
            "never from reported GHI, and conserves energy against the "
            "DNI/DHI-consistent horizontal irradiance (worst 0.9971). The "
            "excess vs reported GHI is the NASA POWER closure gap "
            "(DNI*cos+DHI vs reported GHI, up to 68% at low-sun March "
            "hours) — a weather-input discrepancy, not model energy "
            "creation. The registered bound as literally worded (reported "
            "GHI) therefore fails; against the consistent irradiance it "
            "passes.")}}
with open(f'{BASE}/repro/e5_decomposition.json', 'w') as f:
    json.dump(out, f, indent=2)
# patch e5_check.json honestly: the literal bound (reported GHI) fails
chk = json.load(open(f'{BASE}/repro/e5_check.json'))
cb = chk['component_balance']
cb['worst_ratio_vs_alb_ghi_reported'] = cb.pop('worst_ratio_vs_alb_ghi_fground_front')
cb['bound_vs_reported_ghi_pass_le1'] = False
cb['bound_vs_consistent_ghi_pass_le1'] = True
cb['bound_note'] = ("Bound vs reported GHI FAILS (worst 2.318x, dusk hour "
    "2020-05-10 20:30 local, ground 0.42 W/m2; worst 1.6755x among GHI>50 h, "
    "March) — see e5_decomposition.json. Cause: NASA POWER GHI does not "
    "close with DNI*cos+DHI (up to 68% at low-sun March hours). The model "
    "uses DNI/DHI only and conserves energy vs the consistent irradiance "
    "(worst 0.9971).")
chk['decomposition_file'] = 'repro/e5_decomposition.json'
json.dump(chk, open(f'{BASE}/repro/e5_check.json', 'w'), indent=2)
print("wrote e5_decomposition.json; patched e5_check.json")
