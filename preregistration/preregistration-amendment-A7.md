# Stage 3 expert test — Amendment A7 to the pre-registration

## Status

Amendment A7 is a **delta** to A1+A2+A3+A4+A5+A6. It is triggered by the A6
domain review (GPT-5.6 Sol, `prereg-review-A6-gpt.md`, 2026-12-10, verdict
**REVISE**). The review found A6 fixes A4-review defect (3) and the A5-review
defect (6), and gates (a) and (b) still pass — but two points remain: A6 G1's
sky-diffuse AOI weighting is not specified as Perez-angularly weighted, and
the A6 G5 E5 criterion is one-sided. Everything in A1–A6 not changed here
stands. No computation or drafting has been done beyond the benchmark. A7 must
pass a domain review before any further computation or drafting begins.

## H1 — Sky segments specified as Perez-angularly weighted (A5-review defect 2, remainder)

A6 G1 said each sky segment's irradiance is "DHI × sky view fraction in
segment". That is withdrawn: a geometric sky view fraction does not allocate
angularly nonuniform Perez diffuse radiance among segments. Replaced by the
following, verified against the bifacialvf source (`vf.py`
`GetBackSurfaceIrradiances`, `sun.py` `perezComp`, read 2026-12-10) — SRVF
reproduces bifacialvf's segment computation exactly, calling the identical
functions with identical arguments:

- **Sky diffuse per segment:** for segment j in [0, iStopIso), the sky
  contribution is 0.5×(cos j° − cos(j+1)°) × SegAOIcor[glass][j] ×
  iso_sky_dif, where iso_sky_dif is the Perez **isotropic** diffuse component
  returned by `perezComp(dni, dhi, albedo, inc=zen, tilt=0.0, zen)` — the
  identical call bifacialvf makes for the horizontal surface. The
  0.5×(cos j° − cos(j+1)°) factor is the solid-angle weight of segment j.
- **Horizon brightening per segment:** for the lowest iHorBright segments
  (iHorBright = round(max(0, 6 − elvUP/DTOR)), same definition as bifacialvf),
  add 0.5×(cos j° − cos(j+1)°) × SegAOIcor[glass][j] × F2DHI/0.052264, where
  F2DHI is the horizon diffuse component returned by `perezComp(dni, dhi,
  albedo, inc, tiltr=90°, zen)` for a vertical surface — the identical call
  bifacialvf makes.
- **Circumsolar + beam (not per segment):** (beam + circ_dif) ×
  aOIcorrection(1.526, inc_rear), where beam and circ_dif come from
  `perezComp(dni, dhi, albedo, inc, tiltr, zen)` for the rear (downward-facing)
  tilt — the identical call bifacialvf makes. The circumsolar component is
  therefore carried by the beam term, not distributed over sky segments, on
  both sides.
- **Segment bounds:** iStopIso = round((beta − elvUP)/DTOR) and iStartGrd =
  round((beta + elvDOWN)/DTOR), computed from the same geometry as
  bifacialvf; for rowType "single" elvUP = elvDOWN = 0, so iStopIso =
  iStartGrd = round(beta/DTOR).
- **Ground segments:** unchanged from A6 G1 (albedo × view-factor-weighted
  ground irradiance per segment, shadow OFF, F_sky = 1) × SegAOIcor[glass][j].
- **Extended identity checks (registered):** (i) with SegAOIcor = 1.0 for all
  segments and aOIcorrection = 1.0, the segment-wise sum reproduces SRVF's
  uncorrected rear exactly (within 0.1% monthly) — re-partition, not a new
  model (A6 G1, retained); (ii) SRVF's sky-segment sum before AOI must equal
  iso_sky_dif × F_sky,rear within 0.1% — proving the sky allocation is the
  same isotropic distribution bifacialvf uses; (iii) SRVF's beam+circumsolar
  term must equal bifacialvf's (beam + circ_dif) × aOIcorrection evaluated at
  the same inc_rear within 0.1% at the three probe cells (A6 G1). Checks (ii)
  and (iii) test equivalence of the AOI-corrected sky term, not only
  re-partitioning.

## H2 — E5 criterion made two-sided (A5-review defect 7, remainder)

The A6 G5 per-month criterion is one-sided: a large negative change would
pass. Replaced by the absolute value: for each of the 10 Pike validation
months, |(monthly integrated front ground-reflected POA with the E5 treatment
− monthly integrated front ground-reflected POA with the old fixed-albedo
treatment)| / (that month's integrated total front POA) < 2%. The check is
that the treatment change is small in magnitude in either direction. All of
A6 G5 otherwise stands (explicit numerator/denominator, component balance
identity, per-hour bounds, h = 20 m unobstructed limit).

## What does NOT change (from A6)

- G1 (except the sky specification replaced by H1), G2, G3, G4, G5 (except
  the criterion replaced by H2), G6; H1, H2, H3, H5 and Diagnostic D1; dense
  h grid {0.40…1.00} m; predictive interval construction; A3 D1 unit tests;
  validation data, day masks, temperature coefficients; Morris specification
  (A2 C6); Singh consistency check; Hunutlu case-study status; figures/tables
  plan; citation target (≥25, target 30–40); deliverable filename;
  reproducibility package; stop rules; transparency requirement.

## What A7 asks the domain review to judge

Whether H1 and H2 fix the two remaining points of the A6 review: (1) the sky
segments are now specified as Perez-angularly weighted with identical
`perezComp` calls, segment bounds, horizon brightening, and beam+circumsolar
handling, plus identity checks that test equivalence of the AOI-corrected sky
term; (2) the E5 criterion is now two-sided with absolute value; and whether
gates (a) and (b) still pass. If any defect remains, verdict REVISE with the
specific defect named. If sound, APPROVE.
