# Stage 3 expert test — Amendment A6 to the pre-registration

## Status

Amendment A6 is a **delta** to A1+A2+A3+A4+A5. It is triggered by the A5
domain review (GPT-5.6 Sol Pro, `prereg-review-A5-gpt.md`, 2026-12-10, verdict
**REVISE**). The review found A5 fixes defects (1), (4), (5) and (6) of the A4
review, but defects (2), (3) and (7) remain incompletely resolved. Everything
in A1–A5 not changed here stands. No computation or drafting has been done
beyond the benchmark. A6 must pass a domain review before any further
computation or drafting begins.

## G1 — D0b revised: reproduce bifacialvf's segment-by-segment AOI calculation (A4-review defect 2)

The A5 D0b diffuse correction (view-factor-weighted mean `SegAOIcor`) is
withdrawn: it equals bifacialvf's segment-wise treatment only for uniform
incident radiance, and Perez sky diffuse is angularly nonuniform. Replaced
by the following, verified against the bifacialvf source (`vf.py`, `sun.py`,
read 2026-12-10):

- **Segment-wise AOI (registered):** SRVF rear diffuse is recomputed per 1°
  elevation segment (the same 180-segment discretization bifacialvf uses).
  For each segment j, the segment incident irradiance is computed from SRVF's
  own quantities — ground: albedo × view-factor-weighted ground irradiance of
  cells whose elevation angle as seen from the slope point falls in segment j
  (shadow OFF, F_sky = 1, the Part B limit); sky: DHI × sky view fraction in
  segment j from the same view-factor geometry — and each segment is
  multiplied by `SegAOIcor[glass][j]`, the identical table bifacialvf uses.
  Rear beam is multiplied by `aOIcorrection(1.526, AOI_rear)`, the identical
  Sjerps-Koomen function bifacialvf uses (`sun.py`, n2 = 1.526).
- **Identity check (registered):** with `SegAOIcor` set to 1.0 for all segments
  and `aOIcorrection` set to 1.0, the segment-wise sum must reproduce SRVF's
  uncorrected rear diffuse + beam exactly (within 0.1% monthly) — proving the
  segmentation is a re-partition of the same computation, not a new model.
- **Component check (registered):** SRVF's segment-wise AOI-corrected rear is
  reported alongside bifacialvf's rear per component class
  (ground-reflected, sky, beam) at three probe cells (tilt 10°/30°/60°,
  Fairbanks June, h/L 0.42, albedo 0.20). bifacialvf's per-component values
  are obtained by calling its low-level `vf.py` functions with selected
  inputs zeroed (DNI = 0 → sky + ground-diffuse only; albedo = 0 → sky +
  beam only; DHI = 0 → beam + ground-beam only) — a component-isolation
  protocol registered in advance, not fitted afterwards.
- **Ground-field override (registered, answers defect 2's F2 point):** Part B
  calls bifacialvf's low-level `getBackSurfaceIrradiances` directly (signature
  verified 2026-12-10: it takes `rearGroundGHI` and `frontGroundGHI` as
  parameters, arrays of 100) with **identical unshaded ground arrays**
  (rearGroundGHI = frontGroundGHI = GHI for all 100 elements), rowType
  "single", PVbackSurface "glass". Both models therefore receive the
  identical unshaded ground field; no internal ground treatment of either
  model enters Part B.
- **E5 cannot affect Part B (stated explicitly):** the front-reflected term is
  zero on this grid (D0a, established), and Part B compares rear irradiance
  only, which does not depend on the front ground term. Part B runs use the
  benchmark front treatment in any case; E5 applies only to the Pike
  validation runs (G5).

## G2 — Part B redefined (replaces A5 F2)

Part B compares the **harmonized common-component rear irradiance**: SRVF rear
with the G1 segment-wise AOI treatment applied vs bifacialvf rear called at
low level with identical unshaded ground arrays (G1), monthly Qrear within
±5% on the 54-cell grid. Enumerated components: (i) ground-reflected beam +
diffuse with shadow OFF and F_sky = 1; (ii) rear sky diffuse; (iii) rear beam
— all with the same segment-wise AOI treatment (G1). The front-reflected term
is excluded from both sides (zero on this grid per D0a). If Part B fails →
stop, no field-validation claim. D0c stands: if the G1 harmonization leaves
>5% unexplained at any cell, Part B fails.

## G3 — Part A, pre-IAM clarification (A5 F3 stands, one addition)

Part A compares front POA with the ground-reflected component excluded on
both sides (beam + sky diffuse only), within ±2% on the 54-cell grid, and
the compared quantities are explicitly **pre-IAM incident components** (before
any AOI correction is applied on either side). The front ground-reflected
component is reported separately per cell (diagnostic, not pass/fail).

## G4 — Component tests completed (A4-review defect 3; replaces A5 F4)

The following tests must pass before any result is used. Numerical
tolerances, representative cases and reciprocity are now explicit:

- **T1 shadow geometry (expanded):** analytic shadow-edge position vs the
  model shadow mask — agreement within one ground cell (0.25 m) — at sun
  azimuths 90°/180°/270° (morning/noon/evening), zenith 30°/60°, clearances
  h ∈ {0.2, 0.7, 2.0} m, tilts {10°, 60°}; plus limiting cases (sun overhead
  → shadow directly beneath the module footprint; sun near horizon → shadow
  length large, mask covers footprint plus analytic extension).
- **T2 F_sky bounds (executable):** 0 ≤ F_sky ≤ 1 for all ground cells;
  F_sky ≥ 0.99 at all ground cells with |x| > 10 m from the row centreline,
  evaluated at h = 0.70 m, tilt 60°; F_sky beneath the module centre at
  h = 0.2 m within the verified [0.55, 0.75].
- **T3 view-factor closure + reciprocity:** for each slope point, F_sky,rear
  + F_ground,rear = 1 (unobstructed); W-matrix row sums equal the
  unobstructed ground view factor within 0.5%; **reciprocity:** A_i·F_ij =
  A_j·F_ji for slope-point area weight A_i and ground-cell area dA_j, max
  relative deviation < 1% over all pairs.
- **T4 component accounting (replaces the loose plausibility bound):** for
  each hour, total rear irradiance = ground-reflected + sky diffuse + rear
  beam (+ front-reflected = 0 on this grid), each component computed
  independently, the sum equal to the model's total rear irradiance within
  0.1%; per-component bounds: each component ≥ 0; ground-reflected ≤
  albedo·GHI·F_ground,rear; sky diffuse ≤ DHI·F_sky,rear; rear beam ≤ DNI.
  Double counting in any pathway violates the identity or a bound.
- **T5 limits:** h = 20 m rear ground-reflected → ρ·GHI·F_ground,rear within
  1%; h → 0 with sun overhead: 0 ≤ module-averaged beam-reflected rear
  irradiance ≤ albedo·DNI·F_ground,rear (bounded pass/fail test, not an
  assertion of zero), and the h-dependence curve over h ∈ {0, 0.2, 0.5, 1.0,
  2.0} m is reported with no monotonicity asserted.

## G5 — E5 revised: explicit numerator, component balance (A4-review defect 7; replaces A5 F7)

- **Per-month check, explicit:** for each of the 10 Pike validation months,
  (monthly integrated front ground-reflected POA with the E5 treatment −
  monthly integrated front ground-reflected POA with the old fixed-albedo
  treatment) / (that month's integrated total front POA) < 2%.
- **Component balance (new):** front ground POA (hourly) = Σ_cells
  W_front[cell] × ρ × G_ground(cell) within 0.1% (accounting identity, where
  W_front is the front view-factor matrix built with the same machinery as
  the rear W); bounds: 0 ≤ front ground POA ≤ albedo × GHI × F_ground,front
  at every hour; unobstructed limit at h = 20 m equals ρ·GHI·F_ground,front
  within 2%. A zero or severely underestimated ground component fails the
  balance identity.
- The E5 treatment applies to the Pike validation runs only, never to Part A
  or Part B (G1, G3).

## G6 — Claim wording, H1/H2 non-independence (adds to A5 F5)

The paper will not present H2 as independent corroboration of H1 if H2's
Qrear is algebraically derived from the same NME/gain data used by H1. H1
and H2 share measured inputs; the paper will describe them as two views of
the same validation, not two independent validations. All of A5 F5 stands
(Pike arbitrates end-to-end gain predictions; H2's provenance stated
explicitly; H2 reported as a derived-quantity check unless a rear radiometer
is confirmed in the Pike text).

## Gates (a) and (b) — re-judged

Gate (a) (one new thing) and gate (b) (validation against measured data)
stand as in A5, with claims limited to what Pike validates (F5/G6). The A5
review's fixes to defects (1), (4), (5), (6) are retained unchanged (F1/F2
as revised by G1/G2, F3 as clarified by G3, F5 as extended by G6, F6).

## What does NOT change (from A5)

- H1, H2, H3, H5 and Diagnostic D1; dense h grid {0.40…1.00} m; predictive
  interval construction; A3 D1 unit tests; validation data, day masks,
  temperature coefficients; Morris specification (A2 C6); Singh consistency
  check; Hunutlu case-study status; figures/tables plan; citation target
  (≥25, target 30–40); deliverable filename; reproducibility package; stop
  rules; transparency requirement (report the 0/54 benchmark failure, the
  evidence, and the A4/A5/A6 changes, with numbers).

## What A6 asks the domain review to judge

Whether G1–G6 fix the three remaining defects of the A5 review: (2) D0b now
reproduces bifacialvf's segment-by-segment AOI calculation with an identity
check and component check, and the ground-field override is executable via
the low-level API with identical unshaded arrays; (3) the component tests
now include explicit reciprocity, expanded shadow cases, executable
tolerances, and a component-accounting identity; (7) the E5 check now has an
explicit per-month numerator/denominator plus a component balance identity;
and whether gates (a) and (b) still pass. If any defect remains, verdict
REVISE with the specific defect named. If sound, APPROVE.
