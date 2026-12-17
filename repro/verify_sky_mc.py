"""Verify the sky-view-factor numbers in Supplementary Section S2.1.

Reproduces, from srvf.py alone (no hand-entered values):
  (a) quadrature convergence of the W-weighted sky-factor constants
      c_fsky_rear / c_fsky_front at subdivision n = 2/4/8
      (h = 0.70 m, tilt 60 deg, stretched ground grid to +/-3200 m);
  (b) the old (unweighted) -> new (cosine-weighted) effect on those constants;
  (c) the sky view factor at the ground point under the module centre
      (x = L*cos(60deg)/2 = 0.4125 m, y = 0.62 m, the module-2 centre used
      by test_srvf.py), by quadrature and by an independent seeded
      Monte Carlo ray-cast (200,000 directions, uniform over the hemisphere,
      cosine-weighted estimator).

Run: python verify_sky_mc.py  (from this directory)
Writes verify_sky_mc.json and exits non-zero if any check fails.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import srvf
from srvf import (
    SRVFGeometry,
    STRETCHED_GRID_BANDS,
    _cos_weighted_blocked,
    solid_angle_triangle,
)

SEED = 20261211
N_RAYS = 200_000
XC = 1.65 * np.cos(np.radians(60)) / 2  # 0.4125 m, module-centre x
YC = 0.62                                # module-2 centre y (test_srvf.py)
TOL = 1e-4                               # quadrature values are deterministic


def build(n):
    """SRVFGeometry in the validation configuration, subdivision fixed to n."""
    orig = srvf._cos_weighted_blocked
    srvf._cos_weighted_blocked = lambda obs, a, b, c: orig(obs, a, b, c, n=n)
    try:
        return SRVFGeometry(h=0.70, tilt_deg=60, cell=0.25, n_slope=8,
                            grid_bands=STRETCHED_GRID_BANDS)
    finally:
        srvf._cos_weighted_blocked = orig


def ray_hit(o, d, rects):
    """Moller-Trumbore ray/rectangle intersection, vectorised over rays."""
    hit = np.zeros(d.shape[0], dtype=bool)
    for rect in rects:
        for tri in ((0, 1, 2), (0, 2, 3)):
            a, b, c = rect[tri[0]], rect[tri[1]], rect[tri[2]]
            e1 = b - a
            e2 = c - a
            p = np.cross(d, e2)                       # (N,3)
            det = p @ e1                              # (N,)
            ok = np.abs(det) > 1e-12
            inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
            tvec = o - a                              # (3,)
            u = (p @ tvec) * inv                      # (N,)
            q = np.cross(tvec, e1)                    # (3,)
            v = (d @ q) * inv                         # (N,)
            t = float(e2 @ q) * inv                   # (N,)
            hit |= ok & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9) & (t > 1e-9)
    return hit


def main():
    out = {
        "config": {
            "h_m": 0.70,
            "tilt_deg": 60,
            "cell_m": 0.25,
            "n_slope": 8,
            "grid_bands": STRETCHED_GRID_BANDS,
            "seed": SEED,
            "n_rays": N_RAYS,
            "centre_point_m": [XC, YC, 0.0],
        },
        "convergence": {},
        "effect": {},
        "centre_point": {},
        "checks": {},
    }
    checks = out["checks"]

    # (a) convergence n = 2/4/8 of the W-weighted constants
    expected = {2: (0.65156, 0.24457), 4: (0.65171, 0.24454), 8: (0.65176, 0.24454)}
    for n in (2, 4, 8):
        g = build(n)
        c_rear = float((g.W @ g.f_sky).mean())
        c_front = float((g.W_front @ g.f_sky).mean())
        out["convergence"][f"n={n}"] = {"c_fsky_rear": round(c_rear, 5),
                                        "c_fsky_front": round(c_front, 5)}
        checks[f"convergence_n{n}"] = bool(
            abs(c_rear - expected[n][0]) < TOL
            and abs(c_front - expected[n][1]) < TOL)
        print(f"n={n}: c_fsky_rear={c_rear:.5f} (expect {expected[n][0]}), "
              f"c_fsky_front={c_front:.5f} (expect {expected[n][1]})")

    # (b) old (unweighted) -> new (cosine-weighted) effect, n = 4
    g4 = build(4)
    old_rear = float((g4.W @ g4.f_sky_unweighted).mean())
    old_front = float((g4.W_front @ g4.f_sky_unweighted).mean())
    new_rear = float((g4.W @ g4.f_sky).mean())
    new_front = float((g4.W_front @ g4.f_sky).mean())
    out["effect"] = {
        "old_unweighted": {"c_fsky_rear": round(old_rear, 4),
                           "c_fsky_front": round(old_front, 4)},
        "new_cosine_weighted": {"c_fsky_rear": round(new_rear, 4),
                                "c_fsky_front": round(new_front, 4)},
        "change_pct": {"c_fsky_rear": round((new_rear / old_rear - 1) * 100, 2),
                       "c_fsky_front": round((new_front / old_front - 1) * 100, 2)},
    }
    checks["effect_old"] = bool(abs(old_rear - 0.6752) < 5e-4
                                and abs(old_front - 0.2435) < 5e-4)
    checks["effect_new"] = bool(abs(new_rear - 0.6517) < 5e-4
                                and abs(new_front - 0.2445) < 5e-4)
    print(f"effect: rear {old_rear:.4f} -> {new_rear:.4f} "
          f"({(new_rear / old_rear - 1) * 100:+.2f}%), "
          f"front {old_front:.4f} -> {new_front:.4f} "
          f"({(new_front / old_front - 1) * 100:+.2f}%)")

    # (c) centre point: quadrature vs Monte Carlo
    obs = np.array([[XC, YC, 0.0]])
    blocked = np.zeros(1)
    omega = np.zeros(1)
    for rect in g4.rects:
        for tri in ((0, 1, 2), (0, 2, 3)):
            blocked += _cos_weighted_blocked(
                obs, rect[tri[0]], rect[tri[1]], rect[tri[2]], n=4)
            omega += solid_angle_triangle(
                obs, rect[tri[0]], rect[tri[1]], rect[tri[2]])
    q_cos = float(1.0 - blocked[0])
    q_unw = float(1.0 - omega[0] / (2.0 * np.pi))

    rng = np.random.default_rng(SEED)
    cos_th = rng.random(N_RAYS)          # uniform in solid angle
    sin_th = np.sqrt(1.0 - cos_th ** 2)
    phi = rng.random(N_RAYS) * 2 * np.pi
    d = np.stack([sin_th * np.cos(phi), sin_th * np.sin(phi), cos_th], axis=1)
    hit = ray_hit(np.array([XC, YC, 0.0]), d, g4.rects)
    mc_unw = float(1.0 - hit.mean())
    mc_cos = float(1.0 - 2.0 * (cos_th * hit).mean())
    se_unw = float(np.sqrt(hit.mean() * (1.0 - hit.mean()) / N_RAYS))
    se_cos = float(2.0 * np.std(cos_th * hit, ddof=1) / np.sqrt(N_RAYS))
    out["centre_point"] = {
        "quadrature": {"f_sky_cosine_weighted": round(q_cos, 4),
                       "f_sky_unweighted": round(q_unw, 4)},
        "monte_carlo": {"f_sky_cosine_weighted": round(mc_cos, 4),
                        "f_sky_unweighted": round(mc_unw, 4),
                        "se_cosine_weighted": round(se_cos, 4),
                        "se_unweighted": round(se_unw, 4)},
    }
    checks["mc_agrees_with_quadrature"] = bool(
        abs(mc_cos - q_cos) < 3 * se_cos and abs(mc_unw - q_unw) < 3 * se_unw)
    print(f"centre quadrature: cos={q_cos:.4f} unw={q_unw:.4f}")
    print(f"centre Monte Carlo: cos={mc_cos:.4f} (SE {se_cos:.4f}) "
          f"unw={mc_unw:.4f} (SE {se_unw:.4f})")

    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "verify_sky_mc.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print("Wrote verify_sky_mc.json")
    print("checks:", checks)
    return all(checks.values())


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
