# Stage 3 expert test — Amendment A12 to the pre-registration

## Status

Amendment A12 is a **delta** to A1+A2+A3+A4+A5+A6+A7+A8+A9+A10+A11. It
fixes the three blocking defects the A10 domain review (Claude Opus 5.5,
`prereg-review-A10-opus.md`, verdict **REVISE**, gates (a) PASS, (b) PASS
conditional) found in Amendment A10. The reviewer's gate (b) condition —
the paper must state that no Pike H1/H2 comparison was computed or viewed
under the mirrored geometry — is adopted in M1 below. Everything in A1–A11
not changed here stands. No drafting has been done. A12 must pass a domain
review before any further computation or drafting begins. The shadow-range
reconciliation numbers in M3 are diagnostic computations
(`repro/shadow_reconcile.py`, `repro/shadow_reconcile.json`,
`repro/shadow_reconcile.md`), made to write this amendment — the same
precedent as the D0 diagnosis that preceded A9. The registered shadow-ON
convergence check in M3 is re-run after A12 approval as part of the
computation phase.

## M1 — Re-run list completed (defect 1)

The A10 re-run list is replaced by this explicit enumeration. After the
geometry fix, **all** of the following are computed under the corrected
geometry only, and must pass again under their registered criteria; no
result computed under the mirrored geometry is carried forward as a passing
verdict (the A9 D0b 18/18, Part B 54/54 and F4 5/5 stand only as evidence
the machinery works):

- D0b (18 cells, ±5%), Part B (54 cells, ±5%), F4 component tests T1–T5
  (including the new regression tests in M2), E5 (the A11/A13 check).
- Pike validation H1/H2 (10 months × 7 h values, predictive intervals).
- Singapore application: H3 grid, H5 Morris μ* inequalities, Diagnostic D1,
  the Singh consistency check, the Hunutlu case study.
- Part A is retained without re-run: SRVF front POA is computed by pvlib
  with surface azimuth 180° and does not use the rectangle, so it is
  invariant to this fix (reviewer-confirmed).
- **No mirrored-geometry number appears in any results table** of the
  paper. Mirrored-geometry numbers appear only in the Methods/transparency
  section, labelled as the superseded geometry, with the A10 numbers
  (+5.34% rear, +13.17% ground, 32 vs 143 shadow cells).
- **Gate (b) condition (adopted):** the paper states that no Pike H1/H2
  comparison was computed or viewed under the mirrored geometry. (True:
  the pipeline stopped at E5 before any Pike validation run; the E5 stop
  implies this, and it is now declared explicitly.)

## M2 — Permanent regression unit tests (defect 2)

The following tests are added to the registered unit-test suite
(`repro/test_srvf.py`, alongside the A3 D1 tests) and must pass before any
result is used. They are the class of check whose absence let the mirror
error survive four reviews:

- **T-a (normal–edge orthogonality):** |n·e| < 1e-9 for both in-plane edge
  vectors (width edge and slope edge), for both n_front and n_rear, at
  tilts {10°, 30°, 60°, 90°}. Diagnostic values
  (`repro/shadow_reconcile.json`): mirrored n_rear·e_slope = −0.342
  (10°), −0.866 (30° and 60°), −0.0 (90°) — fails; corrected 0.0 at every
  tilt — passes. (The width edge is trivially 0.0 in both geometries
  because the normals have no y-component; it is registered anyway so the
  test fails loudly if the rectangle ever gains a y-tilt.)
- **T-b (upper-edge side):** upper_edge_x · n_front[0] ≤ 0 at every tilt
  in {10°, 30°, 60°, 90°} (strictly < 0 for tilt < 90°; = 0 at 90°, where
  the panel is vertical and the upper edge sits at x = 0). Diagnostic
  values: mirrored +0.714 at 60° (fails at every tilt < 90°); corrected
  −0.714 at 60° (passes at every tilt).
- **T-c (analytic shadow footprint):** for three sun positions on
  2019-06-20 (morning, solar noon, evening — spanning off-meridian
  azimuths), the analytic shadow polygon (2D projection of the rectangle
  along the sun vector onto z = 0) is compared against the gridded shadow
  mask: the analytic near and far x-edges must each lie within one local
  cell width (0.25 m in the near band) of the outermost shadowed cell
  centres. Diagnostic values at solar noon (2019-06-20 12:30 local, zen
  41.529°, azm 172.234°): mirrored analytic [0.614, 1.043] m vs mask
  [0.62, 0.88] m (far-edge gap 0.163 m ≤ 0.25 m); corrected analytic
  [0.614, 2.693] m vs mask [0.62, 2.62] m (far-edge gap 0.073 m ≤ 0.25 m).

## M3 — Shadow range reconciled; shadow-ON convergence registered (defect 3)

- **The reviewer's L was wrong; the gap was real.** The reviewer assumed
  L ≈ 1 m and computed a corrected far edge of ≈ 1.88 m. The registered
  module slope length is **L = 1.65 m** (SRVFGeometry default; Suniva
  OPT270-60-4-1B0 slope length 1652 mm). With L = 1.65 m, at the noon
  timestep 2019-06-20 12:30 local (zen 41.529°, azm 172.234°,
  tan_z·cos_az = −0.8775, tan_z·sin_az = +0.1197), the analytic shadow
  x-ranges are mirrored **[0.614, 1.043] m** (width 0.429 m) and corrected
  **[0.614, 2.693] m** (width 2.079 m); analytic width ratio 4.85,
  cell-count ratio 143/32 = 4.47 (the difference is cell quantisation:
  the mirrored shadow is 0.429 m wide, ≈ 1.7 near-band cells).
- **Reported cell-centre maxima explained:** the reported ranges are
  maxima over shadowed ground-cell centres on the 0.25 m near-row grid
  (±12 m band). Mirrored analytic far edge 1.043 m: next centre 1.125 m
  lies beyond it, so the last shadowed centre is 0.875 m (reported 0.88).
  Corrected analytic far edge 2.693 m: next centre 2.875 m lies beyond
  it, so the last shadowed centre is 2.625 m (reported 2.62).
- **Shadow-ON grid-convergence check (registered, re-run after approval
  as part of the F4/T1 re-run):** the June rear sum (shadow ON) on a
  doubled near-band grid (0.25 → 0.125 m in the ±12 m band, outer bands
  unchanged) vs the standard stretched grid must satisfy |Δ| ≤ 0.5%
  (the registered D0b tolerance, adopted here). Diagnostic values
  (`repro/shadow_reconcile.json`): mirrored +0.197%, corrected +0.091%
  — both pass. The rear difference registered-minus-corrected is +5.34%
  (standard grid) vs +5.45% (doubled grid): the geometry effect is stable
  under grid doubling and at most ~0.11 pp of it could be shadow-edge
  discretisation. **The +5.34% is geometry, not grid.**
- The paper's Methods report the noon sun position, L, the analytic
  edges, and the cell-centre explanation above, so the shadow numbers are
  reproducible without re-running the diagnostic.

## What does NOT change (from A11)

- H1, H2, H3, H5 and Diagnostic D1 (wording, tolerances, domains); dense h
  grid {0.40…1.00} m; predictive interval construction; unit tests (A3 D1);
  validation data, day masks, temperature coefficients; Morris specification
  (A2 C6); Singh consistency check; Hunutlu case-study status; figures/tables
  plan; citation target (≥25, target 30–40); deliverable filename;
  reproducibility package; stop rules; transparency requirement. The E5
  check itself is addressed by the separate amendment A13 (fix for the A11
  review). These are documentation and test additions; no hypothesis or
  tolerance changes.

## What A12 asks the domain review to judge

Whether M1–M3 fix the three blocking defects (incomplete re-run list, no
regression tests, unreconciled shadow range) and whether gates (a) and (b)
still pass. If any defect remains, verdict REVISE with the specific defect
named. If sound, APPROVE.
