# Stage 3 expert test — Amendment A8 to the pre-registration

## Status

Amendment A8 is a **delta** to A1+A2+A3+A4+A5+A6+A7. It is triggered by the
A7 domain review (GPT-5.6 Sol, `prereg-review-A7-gpt.md`, 2026-12-10, verdict
**REVISE**). The review found H2 fixed (absolute-value E5 criterion) and
gates (a) and (b) still pass, but raised one remaining defect: H1's
horizon-brightening normalization — the stated segment weights do not sum to
the stated normalization, allocating only ~5.25% of F2DHI. A8 corrects the
record: the reviewer's 5.25% figure uses the wrong segments (j=0..5, the TOP
of the sky arc), not the horizon segments. Everything in A1–A7 not changed
here stands. No computation or drafting has been done beyond the benchmark. A8
must pass a domain review before any further computation or drafting begins.

## I1 — Horizon-brightening specification corrected (A7-review defect, remainder)

The A7 review states: "For the lowest six 1° segments, the weights sum to
0.5(1−cos 6°) ≈ 0.00274, while the denominator is 0.052264. Thus, as written,
those segments allocate only about 5.25% of F2DHI." That arithmetic is
correct for segments j=0..5 — but j=0..5 are NOT the horizon segments.
Verified against the bifacialvf source (`vf.py`
`GetBackSurfaceIrradiances`, read 2026-12-10) and by direct computation from
its loop formula (2026-12-10, `repro/horizon_check.py`):

- **Segment indexing:** j=0 is the uppermost view of the sky (vf.py comment:
  "beginning with the angle providing the upper most view of the sky (j=0)").
  The sky arc is j ∈ [0, iStopIso), iStopIso = round((beta − elvUP)/DTOR).
  The horizon-brightening condition is `(iStopIso − j) <= iHorBright`, so the
  horizon segments are the LAST iHorBright segments of the sky arc,
  j ∈ [iStopIso − iHorBright, iStopIso) — not j=0..5.
- **Telescoping proof of the indexing:** the sky weights sum to the rear sky
  view factor exactly at every tilt — Σ_{j=0}^{iStopIso−1} 0.5×(cos j° −
  cos(j+1)°) = 0.5×(1 − cos beta°) = F_sky,rear — computed 10°: 0.00760 =
  0.00760; 30°: 0.06699 = 0.06699; 60°: 0.25000 = 0.25000; 90°: 0.50000 =
  0.50000. This identity holds only if j=0 is the top of the arc.
- **Denominator:** 0.052264 = 0.5×(cos 84° − cos 90°) is the solid-angle
  weight of the full 6° horizon band (j=84..89), exact for a vertical surface
  (beta=90°). It is a FIXED normalization in bifacialvf, not recomputed per
  tilt.
- **Allocated fraction of F2DHI (before SegAOIcor), single row, elvUP=0:**
  beta=10°: horizon segments j=[4,10), weight sum 0.00638, fraction 12.2%;
  beta=30°: j=[24,30), sum 0.02376, fraction 45.5%; beta=60°: j=[54,60),
  sum 0.04389, fraction 84.0%; beta=90°: j=[84,90), sum 0.05226, fraction
  100%. The fraction varies with tilt because a flatter rear sees less of the
  horizon band — geometric, not an error. The reviewer's 5.25% is the weight
  of the TOP six segments (j=0..5), which receive no horizon brightening at
  all.
- **Corrected specification (registered):** for j ∈ [iStopIso − iHorBright,
  iStopIso), iHorBright = round(max(0, 6 − elvUP/DTOR)), add 0.5×(cos j° −
  cos(j+1)°) × SegAOIcor[glass][j] × F2DHI/0.052264, where F2DHI is the
  horizon diffuse component from `perezComp(dni, dhi, albedo, inc,
  tiltr=90°, zen)` for a vertical surface — the identical call and identical
  loop as bifacialvf. No other change to H1.
- **Registered identity check (as the A7 review requested):** SRVF's
  horizon-segment sum must reproduce bifacialvf's horizon term within 0.1%
  at the three probe cells (tilt 10°/30°/60°, Fairbanks June, h/L 0.42,
  albedo 0.20). bifacialvf's horizon term is evaluated independently from
  its own loop formula using the same `perezComp` outputs (same SegAOIcor
  table, same bounds, same 0.052264 denominator) — not from SRVF's code. The
  check output reports the allocated fraction of F2DHI at each probe tilt
  (expected 12.2% / 45.5% / 84.0% before SegAOIcor) so the normalization is
  on the record. If the check fails, Part B stops and the discrepancy is
  reported, not worked around.

## What does NOT change (from A7)

- H1 (except the horizon specification corrected by I1), H2, and all of
  A1–A6 (G1–G6, H1–H5, D1, dense h grid, predictive interval, A3 D1 unit
  tests, validation data, day masks, temperature coefficients, Morris
  specification, Singh consistency check, Hunutlu case-study status,
  figures/tables plan, citation target, deliverable filename,
  reproducibility package, stop rules, transparency requirement).

## What A8 asks the domain review to judge

Whether I1 resolves the A7-review defect: (1) the horizon segments are
correctly identified as the last iHorBright segments of the sky arc (proved
by the telescoping sum = F_sky,rear at every tilt), the 0.052264 denominator
is the full 6° horizon-band weight, and the tilt-dependent allocation
fractions (12.2% / 45.5% / 84.0% / 100%) are geometric; (2) the registered
identity check tests the horizon-segment sum against bifacialvf's horizon
term at the three probe cells. And whether gates (a) and (b) still pass. If
any defect remains, verdict REVISE with the specific defect named. If sound,
APPROVE.
