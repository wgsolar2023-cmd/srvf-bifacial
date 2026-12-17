"""Benchmark: SRVF-2D vs bifacialvf on the registered 54-cell grid (A1/A2 C3).

Grid: h/L in {0.24, 0.42, 0.61} x tilt in {10, 30, 60} deg
      x albedo in {0.20, 0.50, 0.85} x site in {Fairbanks Jun 2019, Singapore Jun TMY}
bifacialvf pitch=10 (GCR 0.1, effectively isolated), bififactor=0.94.
Criterion (every cell): monthly rear POA irradiance (Qrear) within +/-5%
and monthly gain within +/-2 pp. Any failing cell fails the benchmark.

Run: ./venv/bin/python repro/benchmark.py [--cells N] [--only SITE]
Results: repro/benchmark.json (per-cell) + repro/benchmark.md (summary).
"""
import argparse
import io
import json
import os
import sys
import contextlib

import numpy as np
import pandas as pd
import pvlib

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from srvf import SRVFGeometry, prepare_weather_nasa_power, solar_position, front_poa

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
REPRO = os.path.join(BASE, 'repro')
OUTDIR = '/tmp/bvf_bench'
L = 1.65
BF = 0.94


def load_fairbanks_june():
    w = prepare_weather_nasa_power(os.path.join(REPRO, 'nasa_power_fairbanks_hourly_2019-2020.csv'))
    june = w[(w.index.month == 6) & (w.index.year == 2019)].copy()
    return june, 64.8, -147.7, 366.64, -9


def load_singapore_june():
    d = json.load(open(os.path.join(REPRO, 'tmy_singapore.json')))
    rows = [r for r in d['outputs']['tmy_hourly']
            if int(r['time(UTC)'][4:6]) == 6]
    times = pd.to_datetime([r['time(UTC)'] for r in rows], format='%Y%m%d:%H%M', utc=True)
    times = times.tz_convert('Asia/Singapore') + pd.Timedelta(minutes=30)
    df = pd.DataFrame({
        'ghi': [r['G(h)'] for r in rows],
        'dhi': [r['Gd(h)'] for r in rows],
        'dni': [r['Gb(n)'] for r in rows],
        't2m': [r['T2m'] for r in rows],
        'ws': [r['WS10m'] for r in rows],
    }, index=times)
    return df, 1.35, 103.82, 15.0, 8


def srvf_2d_parts(weather, lat, lon, tilt, h_over_L):
    """SRVF-2D hourly front POA, ground-unit and sky-beam rear parts.
    Cached per (site, tilt, h/L); albedo enters only as rear = alb*gu + sb."""
    zen, azm = solar_position(weather.index, lat, lon)
    dni_extra = pvlib.irradiance.get_extra_radiation(weather.index)
    front = front_poa(weather['ghi'].values, weather['dhi'].values,
                      weather['dni'].values, zen, azm, tilt, dni_extra=dni_extra)
    g = SRVFGeometry(h=h_over_L * L, tilt_deg=tilt, mode_2d=True, row_half=38.0,
                     ground_half=12.0, ground_y_half=38.0, cell=0.25, n_slope=8)
    gu, sb = g.rear_parts(weather['ghi'].values, weather['dhi'].values,
                          weather['dni'].values, zen, azm)
    return front, gu, sb


def srvf_2d_monthly(parts, albedo):
    front, gu, sb = parts
    rear = albedo * gu + sb
    q_front = float(front.sum())
    q_rear = float(rear.sum())
    gain = BF * q_rear / q_front * 100.0 if q_front > 0 else float('nan')
    return q_front, q_rear, gain


def bifacialvf_monthly(weather, lat, lon, alt, tz, tilt, h_over_L, albedo, tag, rowtype='interior'):
    """bifacialvf monthly front/rear POA sums (kWh/m2) and irradiance gain."""
    import bifacialvf
    tmy = pd.DataFrame({
        'DNI': weather['dni'].values,
        'DHI': weather['dhi'].values,
        'DryBulb': weather['t2m'].values,
        'Wspd': np.clip(weather['ws'].values, 0, None),
    }, index=weather.index)
    meta = {'latitude': lat, 'longitude': lon, 'TZ': tz, 'Name': tag, 'altitude': alt}
    out = os.path.join(OUTDIR, f'{tag}.csv')
    os.makedirs(OUTDIR, exist_ok=True)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        bifacialvf.simulate(tmy, meta, writefiletitle=out, tilt=tilt, sazm=180,
                            clearance_height=h_over_L, pitch=10, albedo=albedo,
                            sensorsy=6, bififactor=BF, rowType=rowtype)
    data, _ = bifacialvf.loadVFresults(out)
    q_front = float(data['GTIfrontBroadBand'].sum())
    q_rear = float(data['GTIbackBroadBand'].sum())
    gain = BF * q_rear / q_front * 100.0 if q_front > 0 else float('nan')
    return q_front, q_rear, gain


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cells', type=int, default=0, help='run only first N cells (pilot)')
    ap.add_argument('--only', default='', help='only this site: fairbanks|singapore')
    ap.add_argument('--rowtype', default='interior', help='bifacialvf rowType: interior|single')
    ap.add_argument('--out', default='benchmark.json', help='output json filename in repro/')
    args = ap.parse_args()
    sites = []
    if args.only in ('', 'fairbanks'):
        sites.append(('fairbanks', load_fairbanks_june()))
    if args.only in ('', 'singapore'):
        sites.append(('singapore', load_singapore_june()))
    grid = []
    for hL in (0.24, 0.42, 0.61):
        for tilt in (10, 30, 60):
            for alb in (0.20, 0.50, 0.85):
                for site, _ in sites:
                    grid.append((site, hL, tilt, alb))
    if args.cells:
        grid = grid[:args.cells]
    cache = {}
    results = []
    for i, (site, hL, tilt, alb) in enumerate(grid):
        weather, lat, lon, alt, tz = dict(sites)[site]
        key = (site, tilt, hL)
        if key not in cache:
            cache[key] = srvf_2d_parts(weather, lat, lon, tilt, hL)
        qf_s, qr_s, g_s = srvf_2d_monthly(cache[key], alb)
        tag = f'{site}_hL{hL}_t{tilt}_a{alb}'.replace('.', 'p')
        qf_b, qr_b, g_b = bifacialvf_monthly(weather, lat, lon, alt, tz, tilt, hL, alb, tag, rowtype=args.rowtype)
        dq = (qr_s - qr_b) / qr_b * 100.0
        dg = g_s - g_b
        ok = abs(dq) <= 5.0 and abs(dg) <= 2.0
        rec = {'site': site, 'h_over_L': hL, 'tilt': tilt, 'albedo': alb,
               'qrear_srvf': round(qr_s, 3), 'qrear_bvf': round(qr_b, 3),
               'qrear_diff_pct': round(dq, 2),
               'gain_srvf_pp': round(g_s, 2), 'gain_bvf_pp': round(g_b, 2),
               'gain_diff_pp': round(dg, 2), 'pass': bool(ok)}
        results.append(rec)
        print(f"[{i+1}/{len(grid)}] {site} h/L={hL} tilt={tilt} alb={alb}: "
              f"Qrear {qr_s:.2f} vs {qr_b:.2f} ({dq:+.2f}%)  "
              f"gain {g_s:.2f} vs {g_b:.2f} ({dg:+.2f} pp)  {'PASS' if ok else 'FAIL'}",
              flush=True)
        with open(os.path.join(REPRO, args.out), 'w') as f:
            json.dump(results, f, indent=2)
    n_pass = sum(r['pass'] for r in results)
    print(f'\nBenchmark: {n_pass}/{len(results)} cells pass')
    print('OVERALL:', 'PASS' if n_pass == len(results) else 'FAIL')


if __name__ == '__main__':
    main()
