"""Horizon-brightening normalization check for Amendment A8.

Verifies, from bifacialvf's own loop formula (vf.py GetBackSurfaceIrradiances):
  1. The sky segment weights sum to the rear sky view factor F_sky,rear =
     (1 - cos beta)/2 at every tilt (telescoping sum) -> proves j=0 is the
     top of the sky arc and the horizon segments are the LAST iHorBright
     segments, not j=0..5.
  2. The horizon allocation fraction of F2DHI per tilt (single row, elvUP=0).
  3. The denominator 0.052264 = 0.5*(cos84 - cos90), the full 6-deg horizon
     band weight, exact at beta=90 deg.
  4. The A7 reviewer's figure (5.25%) is the weight of the TOP six segments
     (j=0..5), which receive no horizon brightening.

Run: python3 repro/horizon_check.py
"""
import math

DENOM = 0.052264


def seg_weight(j):
    return 0.5 * (math.cos(math.radians(j)) - math.cos(math.radians(j + 1)))


def main():
    print("beta | sky sum | F_sky,rear | horizon segs | horizon sum | frac F2DHI")
    for beta in (10, 30, 60, 90):
        i_stop, i_hor = beta, 6  # single row, elvUP = 0
        sky = sum(seg_weight(j) for j in range(i_stop))
        f_sky = (1 - math.cos(math.radians(beta))) / 2
        hor = sum(seg_weight(j) for j in range(i_stop - i_hor, i_stop))
        print(f"{beta:>4} | {sky:.5f} | {f_sky:.5f}   | [{i_stop - i_hor},{i_stop}) | {hor:.5f} | {hor / DENOM:.4f}")
        assert abs(sky - f_sky) < 1e-9, "telescoping identity failed"
    top6 = sum(seg_weight(j) for j in range(6))
    print(f"j=0..5 (top of sky, NOT horizon): sum={top6:.5f} frac={top6 / DENOM:.4f}")
    print(f"denominator check: 0.5*(cos84-cos90)={0.5 * (math.cos(math.radians(84)) - math.cos(math.radians(90))):.6f}")
    print("All telescoping identities hold.")


if __name__ == "__main__":
    main()
