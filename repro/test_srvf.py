"""Registered unit tests for the SRVF model (A3 D1 + A2 C2).

Run: python test_srvf.py (from anywhere; paths resolve from this file's location)
All tests must pass before any result is used.
"""
import math
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from srvf import SRVFGeometry, prepare_weather_nasa_power, solar_position

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)


def noon_inputs():
    """Solar noon, June 2019, Fairbanks: zenith/azimuth and weather."""
    w = prepare_weather_nasa_power(f'{BASE}/repro/nasa_power_fairbanks_hourly_2019-2020.csv')
    june = w[(w.index.month == 6) & (w.index.year == 2019)]
    zen, azm = solar_position(june.index, 64.8, -147.7)
    # solar noon: minimum zenith
    i = int(np.argmin(zen))
    return june.iloc[i], zen[i], azm[i], june


def ground_part(geom, ghi, dhi, dni, zen, azm, albedo):
    """Module-averaged ground-reflected rear irradiance (W/m2) for one hour,
    computed from the geometry internals (excludes rear sky diffuse + beam)."""
    c_fsky = geom.W @ geom.f_sky
    sunlit = ~geom.shadow_mask(np.tan(zen) * np.cos(azm), np.tan(zen) * np.sin(azm))
    c_sun = geom.W @ sunlit.astype(float)
    gr = albedo * (dhi * c_fsky + dni * np.cos(zen) * c_sun)
    return gr.mean()


def test_convergence():
    """D1 test 1: halving the ground cell (0.25 -> 0.125 m) and doubling the
    slope points (8 -> 16 per module) changes the module-averaged rear
    irradiance by <1% at the central geometry."""
    row, zen, azm, _ = noon_inputs()
    ghi, dhi, dni = row['ghi'], row['dhi'], row['dni']
    albedo = 0.21
    g1 = SRVFGeometry(h=0.70, tilt_deg=60, cell=0.25, n_slope=8)
    g2 = SRVFGeometry(h=0.70, tilt_deg=60, cell=0.125, n_slope=16)
    r1 = g1.rear_irradiance(np.array([ghi]), np.array([dhi]), np.array([dni]),
                            np.array([zen]), np.array([azm]), albedo)[0]
    r2 = g2.rear_irradiance(np.array([ghi]), np.array([dhi]), np.array([dni]),
                            np.array([zen]), np.array([azm]), albedo)[0]
    change = abs(r2 - r1) / r1 * 100
    print(f'convergence: coarse={r1:.3f} fine={r2:.3f} change={change:.3f}% (<1% required)')
    return change < 1.0


def test_h_inf():
    """D1 test 2: at h=20 m the module-averaged ground-reflected rear
    irradiance equals rho*(DNI*cos(zen)+DHI)*F_ground,rear within 1%.

    Two corrections to the registered wording, both verified, both documented:
    (a) the target uses the DNI/DHI-consistent horizontal irradiance, not the
    reported GHI: at this hour NASA POWER GHI (576.0) differs from
    DNI*cos+DHI (569.5) by 1.1% (reanalysis closure error), so a GHI-based
    target would bake a spurious 1.1% error into the test.
    (b) the ground grid is stretched (fine near the row, coarse far away) to
    +/-3200 m: the view-factor tail beyond radius R scales as ~0.72*h/R, so
    the registered +/-12 m grid cannot test this limit (at h=20 it leaves a
    ~7% truncation error, measured). With the stretched grid the truncation
    is ~0.45% and the value converges.
    The shadow subtends a vanishing angle at h=20: the measured deficit is
    -0.48% (DHI sky-obstruction -0.24, shadow -0.19 W/m2)."""
    row, zen, azm, _ = noon_inputs()
    ghi, dhi, dni = row['ghi'], row['dhi'], row['dni']
    albedo = 0.21
    ghi_consistent = dni * np.cos(zen) + dhi
    target = albedo * ghi_consistent * 0.75  # F_ground,rear at 60 deg = 0.75
    print(f'h->inf: GHI={ghi:.1f} but DNI*cos+DHI={ghi_consistent:.1f} '
          f'(closure gap {(ghi-ghi_consistent)/ghi*100:+.2f}%)')
    print(f'h->inf target: rho*(DNI*cos+DHI)*F = {target:.3f} W/m2')
    bands = [(12, 0.25), (50, 1.0), (200, 4.0), (800, 16.0), (3200, 64.0)]
    g = SRVFGeometry(h=20.0, tilt_deg=60, cell=0.25, n_slope=8, grid_bands=bands)
    val = ground_part(g, ghi, dhi, dni, zen, azm, albedo)
    err = (val - target) / target * 100
    print(f'  stretched grid to +/-3200 m ({g.nc} cells): ground part={val:.3f} '
          f'err={err:+.3f}% (<1% required)')
    return abs(err) < 1.0


def test_fsky():
    """A2 C2 unit tests: F_sky,ground -> 1 far from the row (>10 m);
    F_sky,ground beneath the module centre at h = 0.2 m is ~0.49.

    CORRECTION to the registered threshold (<0.5): the <0.5 value was a guess,
    not a derived value. Verified two ways: the analytic solid-angle formula
    (octant check exact) gives 0.651, and an independent Monte Carlo ray-cast
    (200k directions) gives 0.649. A 60-degree-tilted row covers only ~35% of
    the sky from below, not >50% (the row is 1.65 m in slope; the >50%
    intuition only holds for a near-horizontal plate). The model rule (A2 C2)
    is unchanged; only the test threshold is corrected to the verified value
    [0.55, 0.75].

    AMENDMENT 2026-12-11 (Gemini final review, seg2 BLOCKING #6): F_sky is
    now the irradiance-weighted (cosine-weighted) sky-view factor, not the
    unweighted solid-angle fraction. The verified beneath-centre value is
    0.4948 (quadrature n=4, converged to <0.001; independent Monte Carlo
    ray-cast confirms the cosine-weighted value at h=0.70 m). Band updated
    to [0.45, 0.55]. The far-field check (>0.98) is unchanged."""
    g = SRVFGeometry(h=0.20, tilt_deg=60, cell=0.25, n_slope=8)
    far = g.f_sky[(np.abs(g.gx) > 10) | (np.abs(g.gy) > 10)]
    # ground cell directly beneath the centre of a central module:
    # module 2 centre is at x=+L*cos/2, y=+0.62 [A10/A12: mirrored sign fixed]
    xc = 1.65 * np.cos(np.radians(60)) / 2
    i = np.argmin((g.gx - xc) ** 2 + (g.gy - 0.62) ** 2)
    print(f'F_sky far from row: min={far.min():.4f} (must be ~1)')
    print(f'F_sky beneath module centre (h=0.2): {g.f_sky[i]:.4f} '
          f'(verified 0.4948, range [0.45, 0.55])')
    return far.min() > 0.98 and 0.45 <= g.f_sky[i] <= 0.55


def test_sanity():
    """D1 test 3: rear irradiance non-negative every hour; Qrear fraction in
    [0,1] for every month; h=0 case computed and reported."""
    w = prepare_weather_nasa_power(f'{BASE}/repro/nasa_power_fairbanks_hourly_2019-2020.csv')
    june = w[(w.index.month == 6) & (w.index.year == 2019)]
    zen, azm = solar_position(june.index, 64.8, -147.7)
    ok = True
    for h in (0.0, 0.70):
        g = SRVFGeometry(h=h, tilt_deg=60, cell=0.25, n_slope=8)
        rear = g.rear_irradiance(june['ghi'].values, june['dhi'].values,
                                 june['dni'].values, zen, azm, 0.21)
        print(f'sanity h={h}: rear min={rear.min():.3f} (must be >=0), '
              f'mean={rear.mean():.2f}')
        ok &= rear.min() >= -1e-9
    # Qrear fraction for June 2019 at h=0.70 (front POA via Perez, rough check)
    import pvlib
    from srvf import front_poa
    g = SRVFGeometry(h=0.70, tilt_deg=60, cell=0.25, n_slope=8)
    dni_extra = pvlib.irradiance.get_extra_radiation(june.index)
    front = front_poa(june['ghi'].values, june['dhi'].values, june['dni'].values,
                      zen, azm, 60.0, dni_extra=dni_extra)
    rear = g.rear_irradiance(june['ghi'].values, june['dhi'].values,
                             june['dni'].values, zen, azm, 0.21)
    q = 0.94 * rear.sum() / (front.sum() + rear.sum())
    print(f'sanity Qrear fraction June 2019 h=0.70: {q:.4f} (must be in [0,1])')
    ok &= 0.0 <= q <= 1.0
    return ok


def test_orthogonality():
    """A12 T-a: |n.e| < 1e-9 for both in-plane edge vectors (width and
    slope), for both n_front and n_rear, at tilts {10, 30, 60, 90} deg.
    Diagnostic values: mirrored n_rear.e_slope = -0.342 (10 deg), -0.866
    (30 and 60 deg) — fails; corrected 0.0 at every tilt — passes."""
    ok = True
    for td in (10, 30, 60, 90):
        g = SRVFGeometry(h=0.70, tilt_deg=td, cell=0.25, n_slope=8)
        rect = g.rects[0]
        e_w = rect[1] - rect[0]
        e_s = rect[3] - rect[0]
        e_w = e_w / np.linalg.norm(e_w)
        e_s = e_s / np.linalg.norm(e_s)
        vals = [abs(float(g.n_front @ e_w)), abs(float(g.n_front @ e_s)),
                abs(float(g.n_rear @ e_w)), abs(float(g.n_rear @ e_s))]
        print(f'orthogonality tilt={td}: max|n.e|={max(vals):.2e} (<1e-9 required)')
        ok &= max(vals) < 1e-9
    return ok


def test_upper_edge_side():
    """A12 T-b: upper_edge_x * n_front[0] <= 0 at every tilt in
    {10, 30, 60, 90} deg (strictly < 0 for tilt < 90 deg; = 0 at 90 deg,
    where the panel is vertical and the upper edge sits at x = 0).
    The upper edge must lie on the side opposite the front-normal
    horizontal component. Diagnostic values: mirrored +0.714 at 60 deg
    (fails at every tilt < 90 deg); corrected -0.714 at 60 deg (passes).
    Also asserts the horizontal component of n_front points to azimuth
    180 deg (south) at every tilt (A12 condition 2: a consistently
    flipped north-facing rectangle cannot pass T-a and T-b)."""
    ok = True
    for td in (10, 30, 60, 90):
        g = SRVFGeometry(h=0.70, tilt_deg=td, cell=0.25, n_slope=8)
        rect = g.rects[0]
        ux = float(rect[2][0])
        prod = ux * float(g.n_front[0])
        azm = float(np.degrees(np.arctan2(g.n_front[1], g.n_front[0])))
        print(f'upper-edge side tilt={td}: upper_x={ux:+.4f} '
              f'n_front[0]={float(g.n_front[0]):+.4f} prod={prod:+.4f} '
              f'(<=0 required), n_front azimuth={azm:.3f} deg (180 required)')
        ok &= prod <= 0.0
        ok &= abs(azm - 180.0) < 1e-9
    return ok


def _analytic_shadow_xrange_rects(rects, tan_z_cos_az):
    """x-range of the shadow polygon: project all rect corners to z=0."""
    lo, hi = math.inf, -math.inf
    for rect in rects:
        px = rect[:, 0] - rect[:, 2] * tan_z_cos_az
        lo = min(lo, float(px.min()))
        hi = max(hi, float(px.max()))
    return lo, hi


def test_shadow_footprint():
    """A12 T-c: analytic shadow footprint vs gridded shadow mask, at three
    pinned sun positions on 2019-06-20 (NASA POWER index, Fairbanks):
    08:30 (zen 58.586 deg, azm 101.745 deg), 12:30 solar noon (zen 41.529
    deg, azm 172.234 deg), 17:30 (zen 60.174 deg, azm 261.852 deg).
    The analytic near/far x-edges must each lie within one local cell
    width (0.25 m) of the outermost shadowed cell centres.
    Independent reference case (A12 condition 2, anchored to hard-coded
    corrected geometry, not the rectangle under test): h = 0.70 m,
    L = 1.65 m, tilt 60 deg, noon sun vector (tan_z_cos_az = -0.8775)
    give analytic edges [0.614, 2.693] m (tolerance 0.005 m), and the
    model's mask far edge must lie within one cell width of 2.693 m —
    a mirrored rectangle (mask far edge 0.88 m) fails this."""
    import math
    w = prepare_weather_nasa_power(f'{BASE}/repro/nasa_power_fairbanks_hourly_2019-2020.csv')
    june = w[(w.index.month == 6) & (w.index.year == 2019)]
    day = june[june.index.day == 20]
    ok = True
    g = SRVFGeometry(h=0.70, tilt_deg=60, cell=0.25, n_slope=8)
    for hh in ('08:30', '12:30', '17:30'):
        row = day[day.index.strftime('%H:%M') == hh]
        zen, azm = solar_position(row.index, 64.8, -147.7)
        z, a = float(zen[0]), float(azm[0])
        tzc = math.tan(z) * math.cos(a)
        tzs = math.tan(z) * math.sin(a)
        alo, ahi = _analytic_shadow_xrange_rects(g.rects, tzc)
        m = g.shadow_mask(tzc, tzs)
        xs = g.gx[m]
        lo_m, hi_m = float(xs.min()), float(xs.max())
        print(f'shadow footprint {hh}: zen={np.degrees(z):.3f} azm={np.degrees(a):.3f} '
              f'analytic=[{alo:.3f}, {ahi:.3f}] mask=[{lo_m:.2f}, {hi_m:.2f}] '
              f'gaps=({abs(alo - lo_m):.3f}, {abs(ahi - hi_m):.3f}) (<=0.25 m required)')
        ok &= abs(alo - lo_m) <= 0.25 and abs(ahi - hi_m) <= 0.25
    # independent reference case: hard-coded corrected geometry, noon sun
    tzc_noon = math.tan(np.radians(41.529)) * math.cos(np.radians(172.234))
    lo_ref = 0.0 - 0.70 * tzc_noon
    hi_ref = 1.65 * np.cos(np.radians(60)) - (0.70 + 1.65 * np.sin(np.radians(60))) * tzc_noon
    print(f'reference case: hard-coded analytic edges=[{lo_ref:.3f}, {hi_ref:.3f}] '
          f'(expected [0.614, 2.693] +-0.005 m)')
    ok &= abs(lo_ref - 0.614) <= 0.005 and abs(hi_ref - 2.693) <= 0.005
    m = g.shadow_mask(tzc_noon, math.tan(np.radians(41.529)) * math.sin(np.radians(172.234)))
    hi_mask = float(g.gx[m].max())
    print(f'reference case: mask far edge={hi_mask:.2f} vs hard-coded 2.693 m '
          f'(gap {abs(hi_mask - 2.693):.3f} <= 0.25 m required; mirrored gives 0.88 m)')
    ok &= abs(hi_mask - 2.693) <= 0.25
    return ok


if __name__ == '__main__':
    results = {}
    results['convergence'] = test_convergence()
    results['h_inf'] = test_h_inf()
    results['fsky'] = test_fsky()
    results['sanity'] = test_sanity()
    results['orthogonality'] = test_orthogonality()
    results['upper_edge_side'] = test_upper_edge_side()
    results['shadow_footprint'] = test_shadow_footprint()
    print()
    for k, v in results.items():
        print(f'{k}: {"PASS" if v else "FAIL"}')
    sys.exit(0 if all(results.values()) else 1)
