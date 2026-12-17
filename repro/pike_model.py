"""Shared fast engine for the Pike validation, E5 check, Singapore
application and Morris analysis (A9 J1 stretched grid throughout).

Design: the expensive quantities depend only on geometry (h, gap, tilt,
mode) and sun position — not on albedo, BF, or GHI scale. Per geometry we
precompute once, over the full hourly weather series:
  - c_fsky_rear / c_fsky_front: module-averaged W @ f_sky (constants)
  - c_sun_rear / c_sun_front: module-averaged W @ sunlit per hour
    (shadow via a bbox-culled mask, verified exactly equal to
    SRVFGeometry.shadow_mask on sample hours)
  - cos_aoi_rear per hour; front beam+sky Perez per hour (recomputed when
    the GHI scale changes, since Perez is not exactly linear in DHI)
Then every (albedo, BF, GHI-scale, gamma) combination is cheap vector
arithmetic + monthly aggregation — this is what makes the 16-corner
predictive interval and the 280-point Morris design affordable.

All quantities use the A10/A12-CORRECTED geometry (upper edge at
x = +L cos theta, true south-facing panel; see repro/mirror_diagnostic.md
and preregistration-amendment-A12.md). The geometry fix lives in srvf.py;
this module inherits it through SRVFGeometry. (The A1-registered mirrored
rectangle was superseded by A10/A12; no result in this pipeline uses it.)

Verification: verify_against_srvf() compares the precomputed June 2019
monthly rear/front against srvf.rear_and_front_parts + srvf.front_poa
(max relative deviation must be < 0.1%).

bifacialvf 0.2.0 is not called here. Grid: A9 J1 stretched grid
(+/-3200 m) for every geometry built here.
"""
import math
import os
import sys

import numpy as np
import pandas as pd
import pvlib

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from srvf import (SRVFGeometry, STRETCHED_GRID_BANDS, _point_in_parallelogram,
                  solar_position, front_poa, faiman_cell_temp, dc_power,
                  ac_power)

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
REPRO = os.path.join(BASE, 'repro')
L = 1.65
MOD_W = 0.99


def fast_shadow_mask(geom, tanc, tans):
    """shadow_mask restricted to the projected-parallelogram bounding box
    (+2 m margin; shadow extent is <30 m, where cells are <=1 m).
    Cells outside the box cannot be shaded. Must equal
    geom.shadow_mask(tanc, tans) exactly (verified in Precompute)."""
    shaded = np.zeros(geom.nc, dtype=bool)
    xs_u = geom.axis_x if hasattr(geom, "axis_x") else np.unique(geom.gx)
    ys_u = geom.axis_y if hasattr(geom, "axis_y") else np.unique(geom.gy)
    nx = xs_u.size
    for rect in geom.rects:
        px = rect[:, 0] - rect[:, 2] * tanc
        py = rect[:, 1] - rect[:, 2] * tans
        ix0 = int(np.searchsorted(xs_u, px.min() - 2.0))
        ix1 = int(np.searchsorted(xs_u, px.max() + 2.0, side="right"))
        iy0 = int(np.searchsorted(ys_u, py.min() - 2.0))
        iy1 = int(np.searchsorted(ys_u, py.max() + 2.0, side="right"))
        if ix0 >= ix1 or iy0 >= iy1:
            continue
        sub_ix, sub_iy = np.meshgrid(np.arange(ix0, ix1), np.arange(iy0, iy1))
        flat = (sub_iy.ravel() * nx + sub_ix.ravel())
        inside = _point_in_parallelogram(
            geom.gx[flat], geom.gy[flat],
            (px[0], py[0]), (px[1], py[1]), (px[3], py[3]))
        shaded[flat[inside]] = True
    return shaded


class Precompute:
    """Per-geometry precomputation over a full hourly weather series.

    weather: DataFrame indexed by local time with ghi/dhi/dni/t2m/ws.
    tilt_deg, h, gap, mode_2d as in SRVFGeometry.
    """

    def __init__(self, weather, lat, lon, h, tilt_deg=60.0, gap=0.25,
                 mode_2d=False, row_half=38.0, n_slope=8):
        self.weather = weather
        self.lat, self.lon = lat, lon
        self.h, self.tilt_deg, self.gap = float(h), float(tilt_deg), float(gap)
        self.zen, self.azm = solar_position(weather.index, lat, lon)
        self.ghi = weather['ghi'].values.astype(float)
        self.dhi = weather['dhi'].values.astype(float)
        self.dni = weather['dni'].values.astype(float)
        self.t2m = weather['t2m'].values.astype(float)
        self.ws = weather['ws'].values.astype(float)
        self.dni_extra = pvlib.irradiance.get_extra_radiation(weather.index).values.astype(float)
        self.geom = SRVFGeometry(h=h, tilt_deg=tilt_deg, gap=gap, mode_2d=mode_2d,
                                 row_half=row_half, ground_half=12.0,
                                 ground_y_half=38.0, cell=0.25, n_slope=n_slope,
                                 grid_bands=STRETCHED_GRID_BANDS)
        g = self.geom
        g.axis_x, g.axis_y = np.unique(g.gx), np.unique(g.gy)
        self.c_fsky_rear = float((g.W @ g.f_sky).mean())
        self.c_fsky_front = float((g.W_front @ g.f_sky).mean())
        self.cos_aoi_rear = (np.sin(self.zen) * np.cos(self.azm) * g.n_rear[0]
                             + np.cos(self.zen) * g.n_rear[2])
        self.day = (self.ghi > 0) & (np.cos(self.zen) > 0)
        self._verify_fast_shadow()
        self.c_sun_rear, self.c_sun_front = self._compute_c_sun()
        # pvlib front ground term at fixed albedo 0.25 ("old" treatment):
        # computed once from the base weather (it scales with GHI scale,
        # recomputed by the caller when needed — see front_old()).
        self._front_old_base = None

    def _verify_fast_shadow(self):
        """fast_shadow_mask must equal the full shadow_mask exactly."""
        idx = np.where(self.day)[0]
        rng = np.random.default_rng(20261210)
        sample = rng.choice(idx, size=min(24, idx.size), replace=False)
        for t in sample:
            tanc = math.tan(self.zen[t]) * math.cos(self.azm[t])
            tans = math.tan(self.zen[t]) * math.sin(self.azm[t])
            full = self.geom.shadow_mask(tanc, tans)
            fast = fast_shadow_mask(self.geom, tanc, tans)
            if not np.array_equal(full, fast):
                raise RuntimeError(
                    f"fast shadow mask differs from full mask at hour {t} "
                    f"({int((full != fast).sum())} cells)")
        self.shadow_verified_hours = int(sample.size)

    def _compute_c_sun(self):
        g = self.geom
        c_rear = np.zeros(self.ghi.size)
        c_front = np.zeros(self.ghi.size)
        idx = np.where(self.day)[0]
        # Shadow optimisation (verified: control reproduces orig byte-identically):
        # precompute the per-ground-cell mean view-factor weights once, then
        # per hour subtract only the shaded cells' weights instead of a full
        # W @ sunlit matrix product. Mathematically identical:
        # mean(W @ sunlit) = sum(wr) - sum(wr[shaded]).
        wr, wf = g.W.mean(axis=0), g.W_front.mean(axis=0)
        sr, sf = wr.sum(), wf.sum()
        for t in idx:
            tanc = math.tan(self.zen[t]) * math.cos(self.azm[t])
            tans = math.tan(self.zen[t]) * math.sin(self.azm[t])
            shade = fast_shadow_mask(g, tanc, tans)
            c_rear[t] = sr - wr[shade].sum()
            c_front[t] = sf - wf[shade].sum()
        return c_rear, c_front

    def front_beam_sky(self, dni, dhi, ghi=None):
        """Perez front POA, beam + sky diffuse only (ground excluded).
        ghi defaults to the (unscaled) weather GHI; pass the scaled GHI
        when dni/dhi are scaled, so Perez sees a consistent sky."""
        if ghi is None:
            ghi = self.ghi
        res = pvlib.irradiance.get_total_irradiance(
            surface_tilt=self.tilt_deg, surface_azimuth=180.0,
            solar_zenith=np.degrees(self.zen), solar_azimuth=np.degrees(self.azm),
            dni=dni, ghi=ghi, dhi=dhi, dni_extra=self.dni_extra, model='perez')
        poa = np.asarray(res['poa_direct']) + np.asarray(res['poa_sky_diffuse'])
        night_nan = np.isnan(poa) & (self.ghi <= 0)
        day_nan = np.isnan(poa) & (self.ghi > 0)
        if day_nan.any():
            raise ValueError('Perez NaN at daytime hours')
        return np.clip(np.where(night_nan, 0.0, poa), 0.0, None)

    def front_old_ground(self, dni, dhi, albedo_fixed=0.25, ghi=None):
        """pvlib front ground-reflected term at fixed albedo (old treatment)."""
        if ghi is None:
            ghi = self.ghi
        res = pvlib.irradiance.get_total_irradiance(
            surface_tilt=self.tilt_deg, surface_azimuth=180.0,
            solar_zenith=np.degrees(self.zen), solar_azimuth=np.degrees(self.azm),
            dni=dni, ghi=ghi, dhi=dhi, dni_extra=self.dni_extra,
            model='perez', albedo=albedo_fixed)
        grd = np.asarray(res['poa_ground_diffuse'])
        night_nan = np.isnan(grd) & (self.ghi <= 0)
        day_nan = np.isnan(grd) & (self.ghi > 0)
        if day_nan.any():
            raise ValueError('Perez ground NaN at daytime hours')
        return np.clip(np.where(night_nan, 0.0, grd), 0.0, None)

    def hourly_parts(self, albedo, ghi_scale=1.0, dni=None, dhi=None,
                     fbs=None, old_ground=None):
        """Hourly (front_e5, front_old, rear, fg_unit, gu, sb) for the given
        albedo and GHI scale (dni/dhi override the scaled weather).
        fbs / old_ground optionally supply precomputed Perez beam+sky and
        pvlib fixed-albedo ground terms (they do not depend on geometry,
        so callers running many geometries share one computation per scale)."""
        if dni is None:
            dni = self.dni * ghi_scale
        if dhi is None:
            dhi = self.dhi * ghi_scale
        ghi_s = self.ghi * ghi_scale
        beam_h = dni * np.cos(self.zen)
        gu = np.where(self.day, dhi * self.c_fsky_rear + beam_h * self.c_sun_rear, 0.0)
        fg = np.where(self.day, dhi * self.c_fsky_front + beam_h * self.c_sun_front, 0.0)
        sb = np.where(self.day,
                      dhi * self.geom.F_sky_rear
                      + dni * np.clip(self.cos_aoi_rear, 0.0, None), 0.0)
        rear = np.clip(albedo * gu + sb, 0.0, None)
        if fbs is None:
            fbs = self.front_beam_sky(dni, dhi, ghi_s)
        if old_ground is None:
            old_ground = self.front_old_ground(dni, dhi, ghi=ghi_s)
        front_e5 = np.clip(fbs + albedo * fg, 0.0, None)
        front_old = np.clip(fbs + old_ground, 0.0, None)
        return {"front_e5": front_e5, "front_old": front_old, "rear": rear,
                "fg": np.clip(fg, 0.0, None), "gu": np.clip(gu, 0.0, None),
                "sb": np.clip(sb, 0.0, None)}

    def monthly_sums(self, arr, months):
        """Sum an hourly array over each (label, start, end) month mask.
        Months are (label, start_date, end_date) with dates in local time."""
        idx = self.weather.index
        out = {}
        for label, start, end in months:
            m = (idx.date >= start) & (idx.date <= end)
            out[label] = float(arr[m].sum())
        return out


def monthly_power(pre, parts, months, bf=0.94, gamma_bi=-0.28, gamma_mono=-0.42,
                  p_flash_bi=288.0, p_flash_mono=251.0, ws_fixed=None):
    """Per-month gain / Qrear / NME from hourly front (E5) + rear.

    parts: dict from hourly_parts (front_e5, rear). ws_fixed overrides the
    weather wind series (Singapore TMY wind is corrupt; fixed 2 m/s).
    Returns dict label -> {gain_pct, qrear_frac, nme_bi, nme_mono,
    qfront, qrear, ...} with Qrear via Eq.4 as printed:
    phi*sum(Qrear)/(sum(QPOA)+sum(Qrear)).
    """
    front, rear = parts["front_e5"], parts["rear"]
    ws = np.full(front.size, ws_fixed) if ws_fixed is not None else pre.ws
    g_bi = front + bf * rear
    t_bi = faiman_cell_temp(pre.t2m, g_bi, ws)
    t_mo = faiman_cell_temp(pre.t2m, front, ws)
    ac_bi = ac_power(dc_power(p_flash_bi, g_bi, t_bi, gamma_bi))
    ac_mo = ac_power(dc_power(p_flash_mono, front, t_mo, gamma_mono))
    idx = pre.weather.index
    out = {}
    for label, start, end in months:
        m = (idx.date >= start) & (idx.date <= end)
        qf = float(front[m].sum())
        qr = float(rear[m].sum())
        e_bi = float(ac_bi[m].sum())
        e_mo = float(ac_mo[m].sum())
        nme_bi = e_bi / p_flash_bi
        nme_mo = e_mo / p_flash_mono
        gain = (nme_bi / nme_mo - 1.0) * 100.0 if nme_mo > 0 else float('nan')
        qrear = (bf * qr / (qf + qr)) if (qf + qr) > 0 else float('nan')
        out[label] = {"gain_pct": round(float(gain), 3),
                      "qrear_frac_pct": round(float(qrear * 100), 3),
                      "nme_bi_kwh_kwp": round(nme_bi, 2),
                      "nme_mono_kwh_kwp": round(nme_mo, 2),
                      "qfront_wh_m2": round(qf, 1),
                      "qrear_wh_m2": round(qr, 1),
                      "ac_bi_wh": round(e_bi, 1),
                      "ac_mono_wh": round(e_mo, 1)}
    return out


def load_pike_months():
    """The 10 Pike validation months from the digitized CSV (day masks)."""
    import csv as _csv
    import datetime as _dt
    rows = []
    with open(os.path.join(REPRO, 'pike2021_validation_data.csv')) as f:
        lines = [ln for ln in f if not ln.startswith('#')]
    rdr = _csv.DictReader(lines)
    for r in rdr:
        s, e = r['days_included'].split(':')
        rows.append({
            "label": r['month'],
            "start": _dt.date.fromisoformat(s),
            "end": _dt.date.fromisoformat(e),
            "gain_meas_pct": float(r['gain_meas_pct']),
            "qrear_meas_pct": float(r['qrear_meas_pct']),
            "albedo": float(r['albedo_monthly']),
        })
    return rows


def verify_against_srvf():
    """Precompute (h=0.70, tilt 60, 3D) June 2019 vs srvf.rear_and_front_parts
    + srvf.front_poa. Max relative deviation must be < 0.1%."""
    from srvf import prepare_weather_nasa_power
    w = prepare_weather_nasa_power(os.path.join(REPRO, 'nasa_power_fairbanks_hourly_2019-2020.csv'))
    june = w[(w.index.month == 6) & (w.index.year == 2019)]
    pre = Precompute(june, 64.8, -147.7, h=0.70, tilt_deg=60.0)
    parts = pre.hourly_parts(0.21)
    gu, sb, fg = pre.geom.rear_and_front_parts(
        pre.ghi, pre.dhi, pre.dni, pre.zen, pre.azm)
    rear_ref = np.clip(0.21 * gu + sb, 0.0, None)
    front_ref = front_poa(pre.ghi, pre.dhi, pre.dni, pre.zen, pre.azm, 60.0,
                          dni_extra=pre.dni_extra)
    checks = {}
    for name, a, b in [("rear", parts["rear"], rear_ref),
                       ("gu", parts["gu"], gu),
                       ("fg", parts["fg"], fg)]:
        checks[name] = float(abs(a.sum() - b.sum()) / b.sum() * 100)
    # front_e5 vs pvlib front with albedo=0 ground + albedo*fg
    fbs = pre.front_beam_sky(pre.dni, pre.dhi)
    front_e5_ref = np.clip(fbs + 0.21 * fg, 0.0, None)
    checks["front_e5"] = float(abs(parts["front_e5"].sum() - front_e5_ref.sum())
                               / front_e5_ref.sum() * 100)
    # old front vs srvf.front_poa (pvlib, albedo 0.25 default)
    checks["front_old_vs_srvf_front_poa"] = float(
        abs(parts["front_old"].sum() - front_ref.sum()) / front_ref.sum() * 100)
    print("verify_against_srvf (June 2019, h=0.70, %):", checks,
          "| shadow verified on", pre.shadow_verified_hours, "hours")
    return checks


if __name__ == "__main__":
    checks = verify_against_srvf()
    ok = all(v < 0.1 for v in checks.values())
    print("VERIFY:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)
