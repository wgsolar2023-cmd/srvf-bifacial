"""Harmonized (same-physics) rear irradiance for D0b / Part B (A6 G1, A7 H1, A8 I1).

SRVF rear with bifacialvf's segment-by-segment AOI treatment applied, and
low-level bifacialvf rear calls with identical unshaded ground arrays.

Sources (all from the installed bifacialvf 0.2.0, read 2026-12-10):
- SegAOIcor glass table: extracted at import from
  venv/.../bifacialvf/vf.py getBackSurfaceIrradiances (index 0), verified
  length 180; the extracted values are recorded in the D0 output JSON.
- perezComp / aOIcorrection / sunIncident: imported from bifacialvf.sun,
  called with the identical arguments bifacialvf uses.
- getBackSurfaceIrradiances / getGroundShadeFactors: imported from
  bifacialvf.vf.

Segment conventions (A7 H1 / A8 I1, single row, elvUP = elvDOWN = 0):
- beta = front tilt (deg); iStopIso = iStartGrd = beta; iHorBright = 6.
- Sky segments j in [0, beta): weight 0.5*(cos j - cos(j+1)) * SegAOIcor[j]
  * iso_sky_dif, where iso_sky_dif is the Perez isotropic diffuse from
  perezComp(dni, dhi, albedo, inc=zen, tilt=0.0, zen).
- Horizon brightening: last iHorBright sky segments j in [beta-6, beta),
  same weight * SegAOIcor[j] * F2DHI/0.052264, F2DHI from perezComp for a
  vertical surface (sunIncident tilt 90, sazm 180).
- Ground segments j in [beta, 180): SRVF ground irradiance per segment from
  SRVFGeometry.ground_segments() (psi angle, A6 G1) * SegAOIcor[j], with
  uniform unshaded ground irradiance GHI_unif = DNI*cos(zen) + DHI
  (shadow OFF, F_sky = 1, the Part B limit). This equals bifacialvf's
  internal `ghi` from its horizontal perezComp call exactly.
- Beam + circumsolar: (beam + circ_dif) * aOIcorrection(1.526, inc_rear)
  from perezComp for the rear tilt (180 - beta), sunIncident sazm 0.
  Averaged over the 6 cell rows with the pvBackSH cell-shade factor,
  exactly as bifacialvf does.
"""
import math
import os
import re

import numpy as np

from bifacialvf.sun import perezComp, aOIcorrection, sunIncident
from bifacialvf.vf import getBackSurfaceIrradiances, getGroundShadeFactors

DTOR = math.pi / 180.0
HOR_DENOM = 0.052264  # 0.5*(cos84 - cos90), full 6-deg horizon band (A8 I1)


def _load_seg_aoi_glass():
    """Extract the glass SegAOIcor row (index 0) from the installed vf.py."""
    import bifacialvf.vf as _vf
    src = open(_vf.__file__).read()
    m = re.search(r"SegAOIcor = \[\n(\s*\[.*?\]),\n\s*\[", src, re.S)
    if m is None:
        raise RuntimeError("SegAOIcor table not found in bifacialvf/vf.py")
    vals = eval(m.group(1))
    if len(vals) != 180:
        raise RuntimeError(f"SegAOIcor glass row has {len(vals)} values, expected 180")
    return np.array(vals, dtype=float)


SEG_AOI_GLASS = _load_seg_aoi_glass()


def seg_weight(j):
    """0.5*(cos j deg - cos(j+1) deg), the 1-degree segment solid-angle weight."""
    return 0.5 * (math.cos(j * DTOR) - math.cos((j + 1) * DTOR))


def sky_factors(beta_deg, seg_aoi=None):
    """Precomputed sky-segment factors for a single row.

    Returns dict with:
      iso_factor: sum_j w_j*SegAOIcor[j] over sky j (multiply by iso_sky_dif)
      hor_factor: sum_j w_j*SegAOIcor[j] over horizon j (multiply by F2DHI/0.052264)
      f_sky: sum_j w_j over sky j (= F_sky,rear, telescoping identity)
      hor_frac: horizon weight sum / 0.052264 (fraction of F2DHI allocated,
        before SegAOIcor; expected 12.2% / 45.5% / 84.0% at 10/30/60 deg)
      hor_segments: (j_start, j_stop) of the horizon segments
    """
    seg = SEG_AOI_GLASS if seg_aoi is None else np.asarray(seg_aoi, dtype=float)
    beta = int(round(beta_deg))
    w = np.array([seg_weight(j) for j in range(beta)])
    iso_factor = float((w * seg[:beta]).sum())
    j0 = max(0, beta - 6)
    hor_w = w[j0:beta]
    hor_factor = float((hor_w * seg[j0:beta]).sum())
    return {
        "iso_factor": iso_factor,
        "hor_factor": hor_factor,
        "f_sky": float(w.sum()),
        "hor_frac": float(hor_w.sum() / HOR_DENOM),
        "hor_segments": (j0, beta),
        "hor_weight_sum": float(hor_w.sum()),
    }


def ground_aoi_factor(w_seg_mean, beta_deg, seg_aoi=None):
    """AOI-weighted ground factor: sum_k W_seg_mean[k] * SegAOIcor[beta+k].

    w_seg_mean: (180-beta,) mean-over-slope-points segment view factors.
    """
    seg = SEG_AOI_GLASS if seg_aoi is None else np.asarray(seg_aoi, dtype=float)
    beta = int(round(beta_deg))
    return float((w_seg_mean * seg[beta:180]).sum())


def perez_sky_beam(dni, dhi, albedo, zen, azm, tilt_deg):
    """Perez components bifacialvf uses for the rear (and sky) in one call set.

    Returns (iso_sky_dif, F2DHI, beam, circ_dif, inc_rear) for scalar inputs.
    """
    # Horizontal surface: iso_sky_dif (and ghi = DNI*cos(zen)+DHI).
    _, iso_sky_dif, _, _, _, _ = perezComp(dni, dhi, albedo, zen, 0.0, zen)
    # Vertical surface: horizon diffuse F2DHI.
    inc_v, tiltr_v, _ = sunIncident(0, 90.0, 180.0, 45.0, zen, azm)
    _, _, _, horiz_dif, _, _ = perezComp(dni, dhi, albedo, inc_v, tiltr_v, zen)
    # Rear surface: beam + circumsolar.
    inc_r, tiltr_r, _ = sunIncident(0, 180.0 - tilt_deg, 0.0, 45.0, zen, azm)
    _, _, circ_dif, _, _, beam = perezComp(dni, dhi, albedo, inc_r, tiltr_r, zen)
    return iso_sky_dif, horiz_dif, beam, circ_dif, inc_r


def harmonized_rear(geom, ghi, dhi, dni, zen, azm, albedo,
                    pvbacksh=None, seg_aoi=None, use_3d_segments=False):
    """SRVF harmonized rear irradiance (W/m2) per hour, with components.

    geom: SRVFGeometry (2D mode for the benchmark). Shadow OFF, F_sky = 1
    (Part B limit); ground irradiance uniform = DNI*cos(zen)+DHI.
    pvbacksh: per-hour pvBackSH array (from getGroundShadeFactors) or None
      (beam unshaded). Returns dict of (T,) arrays: ground, sky, beam, total.
    """
    beta = int(round(geom.tilt_deg))
    w_seg, w_seg_3d = geom.ground_segments()
    w_mean = (w_seg_3d if use_3d_segments else w_seg).mean(axis=0)
    g_factor = ground_aoi_factor(w_mean, beta, seg_aoi)
    sf = sky_factors(beta, seg_aoi)
    T = ghi.shape[0]
    ground = np.zeros(T)
    sky = np.zeros(T)
    beam_arr = np.zeros(T)
    day = (ghi > 0) & (np.cos(zen) > 0)
    for t in np.where(day)[0]:
        ghi_unif = dni[t] * math.cos(zen[t]) + dhi[t]
        ground[t] = albedo * ghi_unif * g_factor
        iso, f2, beam, circ, inc_r = perez_sky_beam(
            dni[t], dhi[t], albedo, zen[t], azm[t], geom.tilt_deg)
        sky[t] = iso * sf["iso_factor"] + (f2 / HOR_DENOM) * sf["hor_factor"]
        if inc_r < math.pi / 2.0:
            cor = aOIcorrection(1.526, inc_r)
            # cell-shade factor, mean over 6 rows, exactly as in vf.py
            if pvbacksh is None:
                shade = 1.0
            else:
                sh = np.clip(pvbacksh[t] * 6 - np.arange(6), 0.0, 1.0)
                shade = float(np.mean(1.0 - sh))
            beam_arr[t] = (beam + circ) * cor * shade
    total = ground + sky + beam_arr
    return {"ground": ground, "sky": sky, "beam": beam_arr, "total": total,
            "ground_aoi_factor": g_factor,
            "sky_factors": sf}


def harmonized_rear_noaoi(geom, ghi, dhi, dni, zen, azm, albedo):
    """Segment sum with SegAOIcor = 1 and aOIcorrection = 1 (identity check).

    Ground uses the segment partition with SegAOIcor = 1 (must reproduce the
    uncorrected ground part exactly); sky uses iso_sky_dif * F_sky,rear plus
    the horizon term with SegAOIcor = 1; beam uses (beam+circ) uncorrected.
    NOTE (A7 H1): the sky/beam here are Perez quantities, so the full sum
    differs from SRVF's isotropic-DHI uncorrected rear by the
    Perez-vs-isotropic diffuse redistribution; the operative identities are
    the ground partition, sky identity (ii) and beam identity (iii).
    """
    beta = int(round(geom.tilt_deg))
    w_seg, _ = geom.ground_segments()
    w_mean = w_seg.mean(axis=0)
    g_factor = float(w_mean.sum())  # SegAOIcor = 1
    sf = sky_factors(beta, seg_aoi=np.ones(180))
    T = ghi.shape[0]
    ground = np.zeros(T)
    sky = np.zeros(T)
    beam_arr = np.zeros(T)
    day = (ghi > 0) & (np.cos(zen) > 0)
    for t in np.where(day)[0]:
        ghi_unif = dni[t] * math.cos(zen[t]) + dhi[t]
        ground[t] = albedo * ghi_unif * g_factor
        iso, f2, beam, circ, inc_r = perez_sky_beam(
            dni[t], dhi[t], albedo, zen[t], azm[t], geom.tilt_deg)
        sky[t] = iso * sf["iso_factor"] + (f2 / HOR_DENOM) * sf["hor_factor"]
        if inc_r < math.pi / 2.0:
            beam_arr[t] = beam + circ
    return {"ground": ground, "sky": sky, "beam": beam_arr,
            "total": ground + sky + beam_arr}


def bvf_shade_factors(tilt_deg, clearance_h_over_L, zen, azm):
    """pvBackSH and maxShadow per hour from getGroundShadeFactors.

    rowType 'single', pitch D = 10, sazm = 180. Returns (pvbacksh, maxshadow).
    """
    n = zen.shape[0]
    psh = np.zeros(n)
    msh = np.zeros(n)
    for t in range(n):
        if np.cos(zen[t]) <= 0:
            continue
        elv = math.pi / 2.0 - zen[t]
        pvf, pvb, msh_t, _, _ = getGroundShadeFactors(
            'single', tilt_deg, clearance_h_over_L, 10.0, elv, azm[t], 180.0)
        psh[t] = pvb
        msh[t] = msh_t
    return psh, msh


def bvf_back_hourly(tilt_deg, clearance_h_over_L, dni, dhi, albedo, zen, azm,
                    pvbacksh, maxshadow):
    """bifacialvf low-level rear irradiance (W/m2), mean over 6 cell rows.

    Identical unshaded ground arrays (rearGroundGHI = frontGroundGHI = GHI
    for all 100 elements, GHI = DNI*cos(zen)+DHI), rowType 'single',
    PVbackSurface 'glass', frontReflected = 0 (D0a: zero on this grid).
    """
    n = dni.shape[0]
    out = np.zeros(n)
    for t in range(n):
        if np.cos(zen[t]) <= 0 or (dni[t] <= 0 and dhi[t] <= 0):
            continue
        ghi_unif = dni[t] * math.cos(zen[t]) + dhi[t]
        g_arr = [float(ghi_unif)] * 100
        back, _ = getBackSurfaceIrradiances(
            'single', float(maxshadow[t]), 'glass', tilt_deg, 180.0,
            float(dni[t]), float(dhi[t]), clearance_h_over_L, 10.0,
            float(albedo), float(zen[t]), float(azm[t]), 6,
            float(pvbacksh[t]), g_arr, list(g_arr), [0.0] * 6, offset=0)
        out[t] = float(np.mean(back))
    return out
