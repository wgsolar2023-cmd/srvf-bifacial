"""GHI cross-check (paper Section 2.4): NASA POWER monthly sums vs monthly site
GHI digitised from Pike Fig. 2 bar heights.

Reads pike2021_validation_data.csv (ghi_meas_kwh_m2, ghi_nasa_kwh_m2),
recomputes the monthly relative differences (NASA - measured) / measured,
their mean, the range excluding March 2020, and the March 2020 value, and
writes ghi_check.json.

The comparison is full-month for every month: the digitised Fig. 2 bars and
the NASA POWER sums both cover the whole calendar month, including Mar, Jun
and Jul 2020, for which the validation itself uses only the included days
(paper Section 2.3).

Run: python ghi_check.py (paths resolve from this file's location).
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, 'pike2021_validation_data.csv')
OUT = os.path.join(HERE, 'ghi_check.json')

rows = []
with open(CSV, newline='') as f:
    reader = csv.DictReader((line for line in f if not line.startswith('#')))
    for r in reader:
        meas = float(r['ghi_meas_kwh_m2'])
        nasa = float(r['ghi_nasa_kwh_m2'])
        rows.append({
            'month': r['month'],
            'days_included': r['days_included'],
            'ghi_meas_kwh_m2': meas,
            'ghi_nasa_kwh_m2': nasa,
            'rel_diff_pct': round(100.0 * (nasa - meas) / meas, 2),
        })

diffs = [r['rel_diff_pct'] for r in rows]
mar = next(r for r in rows if r['month'] == '2020-03')
excl_mar = [r['rel_diff_pct'] for r in rows if r['month'] != '2020-03']

result = {
    'months': rows,
    'mean_rel_diff_pct': round(sum(diffs) / len(diffs), 2),
    'range_excl_mar_pct': [min(excl_mar), max(excl_mar)],
    'mar_2020_rel_diff_pct': mar['rel_diff_pct'],
    'basis': ('full-month comparison for every month: digitised Pike Fig. 2 '
              'bars vs NASA POWER monthly sums'),
    'note': ('An earlier -4.6% mean-bias figure did not reproduce from these '
             'columns under any standard definition and was withdrawn; see the '
             'comment header of pike2021_validation_data.csv.'),
}

with open(OUT, 'w') as f:
    json.dump(result, f, indent=2)

print(f"months: {len(rows)}")
print(f"mean relative bias: {result['mean_rel_diff_pct']}%")
print(f"range excl Mar 2020: {result['range_excl_mar_pct'][0]}% to "
      f"{result['range_excl_mar_pct'][1]}%")
print(f"Mar 2020: {result['mar_2020_rel_diff_pct']}%")
print(f"wrote {OUT}")
