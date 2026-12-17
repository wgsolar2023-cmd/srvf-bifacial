# Stage 3 expert test — Amendment A9 to the pre-registration

## Status

Amendment A9 is a **delta** to A1+A2+A3+A4+A5+A6+A7+A8. It is triggered by
the D0 result of 2026-12-10 (`repro/d0_isolation.md`,
`repro/computation_report.md`): D0b closed only **11/18** 60° cells within
±5% (worst −7.29%), so per A5 F1 D0c Part B failed and the pipeline stopped.
The residual is diagnosed, not unexplained: it is production-grid ground
truncation, quantified below — and fixing it changes the registered model,
so it goes through an amendment and domain review, not a unilateral change.
Everything in A1–A8 not changed here stands. No Part A/B, F4, E5, Pike
validation, Singapore application or drafting has been done. A9 must pass a
domain review before any further computation or drafting begins.

## J1 — Production ground grid replaced by the stretched grid (D0 diagnosis)

- **Evidence (D0b, `repro/d0_isolation.md`):** after the registered AOI
  harmonization (A6 G1 + A7 H1 + A8 I1), sky + beam agree exactly (albedo=0
  probe +0.00% at 10°/30°/60°; beam identity 0.000%; ground identity with
  AOI=1 0.000%; segment partition exact to 3.3e-16). The entire remaining
  diff sits in the ground component and tracks the W row-sum deficit: tilt
  10° −0.69%, 30° −2.53%, 60° −5.26% (h = 0.40 m), −6.72% (h = 0.70 m),
  −8.29% (h = 1.00 m) on the production grid (±12 m in x, ±38 m in y).
  The stretched-grid control (bands to ±3200 m, as in the A3 D1 h→∞ test)
  gives −0.00% to −0.06%. AOI is therefore NOT the residual source; the
  residual is pure far-ground truncation.
- **Change:** the production ground grid is replaced by the stretched grid
  (fine near the row, coarse far, to ±3200 m) for all benchmark and
  validation runs. A1 §Model step 3's claim ("beyond ±12 m the view-factor
  weight is <2%, verified in code") is **withdrawn as false at tilt 60°**
  (it is 5–8%).
- **Registered check:** W-matrix row sums vs the unobstructed ground view
  factor within 0.5% at every benchmark tilt (10°/30°/60°) and every h
  value used (0.40–1.00 m and the Pike h grid). The control already shows
  −0.00% to −0.06%.
- **Predicted outcome (to be verified by re-run, not assumed):** restoring
  the row sums to F_ground,rear (ground component rescaled by
  1/(1+deficit), sky/beam unchanged) puts all 18 D0b cells at −0.05% to
  −0.19%. D0b is re-run with the stretched grid; **if it still fails any
  cell beyond ±5%, D0c stops the pipeline again** — the prediction is not
  a pass.

## J2 — Correction to the benchmark record: GTIbackBroadBand (D0a evidence void)

- **Finding (D0, verified from the bifacialvf 0.2.0 source):** the original
  0/54 benchmark read `GTIbackBroadBand` from `bifacialvf.simulate()`.
  That column is the Marion–Perez rear-tilt POA (`gtiAllpc`: beam + iso +
  circ + horizon + ground, no AOI, no shadow, full ground GHI), NOT
  bifacialvf's AOI-corrected back-surface irradiance, which lives only in
  the `No_*_RowBackGTI` columns the benchmark never read. It is
  rowType-independent by construction, so the A5 F1 D0a evidence
  ("interior == single ⇒ front-reflected term is zero") is **void**.
  Direct low-level check (one noon hour, Fairbanks June, tilt 60°, h/L
  0.42, albedo 0.20, frontReflected = 0): `getBackSurfaceIrradiances`
  single = 137.52 W/m² vs interior = 126.88 W/m² — the rowTypes do differ.
  At the reference cell: Perez rear POA 63,933 vs low-level backGTI 57,238
  Wh/m².
- **Consequence: none for the Part B design.** Part B compares against the
  low-level call with rowType "single", for which the PV-reflected loop in
  `vf.py` never runs (gated on rowType "interior" or "first"), so the
  front-reflected term is zero on both sides by construction. D0a's
  conclusion stands for the Part B comparison; only its original evidence
  is corrected.
- **Paper obligation:** the paper must report that the original 0/54
  benchmark compared SRVF against Marion–Perez rear POA, not against
  bifacialvf's segment AOI model, with the numbers above — in Methods and
  in the limitations, alongside the A4 transparency requirement.

## J3 — A6 G1 (i) full-rear identity restated (wording fix)

- **Finding (D0 identity checks):** the A6 G1 (i) full-rear identity as
  literally worded — AOI=1 segment sum vs SRVF's isotropic-DHI uncorrected
  rear — does NOT hold: +1.49% (10°), +4.25% (30°), +1.55% (60%). This is
  correct behaviour, not an implementation error: A7 H1 replaced the sky
  with Perez iso + horizon and the beam with (beam + circumsolar), so the
  AOI=1 segment sum is a Perez rear, not SRVF's isotropic-DHI rear.
- **Restatement:** the full-rear AOI=1 check is the segment sum vs the
  Perez rear (same components), and the operative identities are the
  component ones, all verified: ground partition exact (3.3e-16), sky
  telescoping exact, beam identity 0.000%, ground identity (AOI=1)
  0.000%. The quantified Perez redistribution (+1.5%/+4.3%/+1.6%) is
  recorded, not hidden.

## Watch items (no change, registered for the validation phase)

- `pvBackSH` (from `getGroundShadeFactors('single', …)`) reaches 1.0 at
  midday in every 60° cell. It is applied identically on both sides and
  the beam identity is still 0.000%, but the morning/evening rear-beam
  behaviour under `pvBackSH` deserves a look when validation resumes,
  since Pike is a 60° site with summer morning/evening sun in the north.
- bifacialvf emits `RuntimeWarning: divide by zero` at `vf.py:300`
  (`tan(0)` for the first ground segment); handled inside the library,
  values verified via the component checks.

## What does NOT change (from A8)

- H1, H2, H3, H5 and Diagnostic D1 (wording, tolerances, domains); dense h
  grid {0.40…1.00} m; predictive interval construction; unit tests (A3 D1);
  validation data, day masks, temperature coefficients; Morris specification
  (A2 C6); Singh consistency check; Hunutlu case-study status; figures/tables
  plan; citation target (≥25, target 30–40); deliverable filename;
  reproducibility package; stop rules (D0c, Part A/B fail → stop; H1/H2 fail
  at all h → stop with failure report; no parameter ever tuned to the
  validation targets); transparency requirement (report the 0/54 benchmark,
  the evidence, and the A4–A9 changes, with numbers).

## What A9 asks the domain review to judge

Whether J1–J3 fix the D0 failure honestly: (1) the stretched grid is the
correct fix for a diagnosed numerical truncation (not a tuning of the
model to the gate), with the registered row-sum check and the D0b re-run
still required to pass; (2) the GTIbackBroadBand correction is accurate
and the Part B design survives it; (3) the A6 G1 (i) restatement is
correct and the component identities are the operative checks; and whether
gates (a) and (b) still pass. If any defect remains, verdict REVISE with
the specific defect named. If sound, APPROVE.
