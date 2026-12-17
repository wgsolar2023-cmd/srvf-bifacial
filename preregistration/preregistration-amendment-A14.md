# Stage 3 expert test — Amendment A14 to the pre-registration

## Status

Amendment A14 is a **delta** to A1+A2+A3+A4+A5+A6+A7+A8+A9+A10+A11+A12+A13.
It re-scopes the paper after the Pike validation verdict, which the parent
(Juno, acting on Gavin's instruction not to wait for his decision) has
taken as option (b): **the paper is re-scoped to the validated
rear-irradiance result only (H2), with H1 reported honestly as a failed
validation.** No new computation has been run to write this amendment; the
Singapore rear-irradiance computation in R3 is registered here and runs
only after A14 approval. No drafting has been done. A14 must pass a domain
review before any further computation or drafting begins.

## Background (facts, not new claims)

- Pike validation (2026-12-10, `repro/pike_validation.md/.json`):
  **H1 (gain) FAILS at all 7 h values** (RMSE 4.23–5.47 pp, bias +3.64 to
  +4.94 pp, coverage 3/10; gain over-predicted in 9/10 months, worst Aug
  2019 +7.29 pp, mean bias +4.45 pp at h = 0.70 m); **H2 (Qrear) PASSES
  at all 7 h values** (RMSE 1.84–2.06 pp, bias +0.25 to +1.25 pp,
  coverage 8/10). No h passes jointly; per A2 there is no conditional
  claim. Per the A1 falsification rule the SRVF model **as stated is
  rejected** as a full-chain gain model.
- Gain-gap diagnostic (`repro/gain_gap_diagnostic.py/.json`, sizing only,
  no re-tuning): clipping EXCLUDED (model over-clips ~2.2× vs Pike's
  reported 1.3/1.4 kWh in Mar/Apr 2020; summer clipping negligible,
  0.012–0.041 kWh/month); a uniform bifacial temperature bias is
  quantitatively insufficient (+3 K closes only 0.63–1.14 pp per month;
  ~+13 K would be needed for the mean +4.45 pp bias); inversion signs
  reproduced but magnitudes off ~5 pp both seasons (Jun-19 measured
  +4.0 pp vs model +8.9 pp; Mar-20 measured −11.0 pp vs model −5.4 pp);
  BF = 0.94 is measured (Sandia flash test) and its ±5% band is already
  in the predictive interval. **The cause of the gain gap is unexplained.**
- What stands: D0b 18/18, Part A 54/54, Part B 54/54, F4 5/5, E5 A13
  PASS, unit tests 7/7 (all under the A10/A12-corrected geometry), and H2
  at all 7 h. The rear-irradiance model is validated; the
  irradiance-to-gain conversion is not.

## R1 — Claims re-scoped (the new paper)

The paper makes exactly three claims, and no others:

- **P1 (validated): the SRVF rear-irradiance model.** A spatially
  resolved view-factor model for bifacial rear irradiance (ground
  discretised cell by cell with module shadow and sky obstruction,
  finite-row 3D view factors, rear beam, separate bifacial/monofacial
  temperature coefficients), validated against 10 months of concurrent
  measured bifacial/monofacial data at 64.8°N (Pike et al. 2021):
  Qrear RMSE 1.84–2.06 pp, bias +0.25 to +1.25 pp, coverage 8/10, at
  every h ∈ {0.40…1.00} m. This is the paper's "one new thing" together
  with P2.
- **P2 (documented failure): the full-chain gain conversion fails.**
  The same model, extended through bifaciality factor, Faiman
  temperature model and inverter clipping to AC energy gain, fails H1
  at every h (numbers in R2). The failure is a result, not a caveat:
  it is reported in the Abstract, the Results and the Conclusions, with
  the diagnostic evidence and the explicit statement that the cause is
  unexplained and no parameter was re-tuned. The paper does not claim
  the SRVF model as a validated gain model, in any wording, anywhere.
- **P3 (model predictions, not validation): Singapore rear-irradiance
  bounds.** SRVF-computed Qrear for Singapore rooftop conditions (R3),
  reported as model predictions with the validation domain stated
  explicitly. No gain, yield or energy claim for Singapore.

Proposed title (final wording by the drafter, scope fixed here):
"A spatially resolved view-factor model for bifacial rear irradiance:
validation against concurrent measured data at 64.8°N, and the failure
of the irradiance-to-gain conversion."

## R2 — H1 reported as a failed validation (no dilution)

- The paper reports, in the Abstract (one sentence with numbers), in
  the Results (full per-h table and per-month table) and in the
  Conclusions: H1 fails at all 7 h on all three criteria (RMSE
  4.23–5.47 pp vs ≤3 pp; bias +3.64 to +4.94 pp vs ≤2 pp; coverage 3/10
  vs ≥8/10); gain over-predicted in 9/10 months (worst Aug 2019
  +7.29 pp; mean bias +4.45 pp at h = 0.70 m); the most pessimistic
  registered corner (BF 0.89, h 0.40 m, albedo −0.05, GHI ×1.05) still
  over-predicts 7/10 months.
- The diagnostic evidence is reported with the same prominence:
  clipping excluded (model Mar 2020 2.835 kWh vs Pike 1.3 kWh; Apr
  3.076 vs 1.4 kWh; summer 0.012–0.041 kWh/month); uniform temperature
  bias insufficient (+3 K closes 0.63–1.14 pp/month; ~+13 K needed);
  inversion signs reproduced, magnitudes off ~5 pp both seasons;
  BF measured, not fitted. The sentence "the cause of the gain gap is
  unexplained" appears in the Discussion and the Conclusions.
- **No re-tuning, no softening:** no parameter was changed to fit the
  Pike data, and none will be. The H1 numbers in the paper are the
  registered validation numbers, not a re-run. Any sentence that could
  be read as "the gain model is approximately right" is forbidden; the
  permitted wording is "the gain conversion fails by ~+4–5 pp of
  systematic over-prediction".

## R3 — Singapore application H3′ (rear-irradiance bounds only)

H3 (close-mounted gain bound) and H5 (Morris sensitivity of predicted
gain) are **withdrawn** — both are gain-chain claims and the gain chain
is rejected. They are replaced by:

- **H3′ — Singapore Qrear bounds (model predictions).** SRVF-computed
  Qrear (rear irradiance share, same Eq. 4 definition as H2) and
  absolute rear irradiance (kWh/m²/yr) for Singapore (PVGIS-ERA5 TMY,
  1.35°N, 103.82°E, reused from Stage 2): tilt {0°, 10°, 20°, 30°} ×
  clearance h {0.40, 0.70, 1.00} m (inside the validated h range) ×
  albedo {0.20 (typical roof), 0.50 (bright roof)}. Additionally h
  {0.10, 0.20, 0.30} m (close-mounted) at the same tilts/albedos,
  **labelled as extrapolation beyond the validated h range** (validation
  was h 0.40–1.00 m). No gain, no yield, no energy claim is computed
  or stated for Singapore. The front POA uses the E5 treatment (A13).
- **H5′ — Qrear sensitivity (one-at-a-time, replaces Morris on gain).**
  Qrear sensitivity to h (±0.30 m), albedo (±0.05) and tilt (±10°) at
  Singapore 10° tilt, h 0.70 m, albedo 0.20, reported as a tornado
  figure and a table. Morris is dropped: it was specified on gain, and
  a one-at-a-time sensitivity on the validated quantity is the honest
  replacement. (If a reviewer requires Morris on Qrear, it is a
  further amendment, not a silent substitution.)
- **Labelling (mandatory, in Abstract, Results and Conclusions):**
  "The rear-irradiance model is validated at 60° tilt in Fairbanks
  (h 0.40–1.00 m, albedo 0.13–0.83). Singapore values at 0–30° tilt
  are model predictions outside the validated tilt range, and
  close-mounted values are outside the validated clearance range;
  they carry the model's structural uncertainty. The tilt-dependence
  of the rear model was checked only as a cross-model comparison
  (benchmark Parts A/B vs bifacialvf harmonised components, agreement
  within ±5%/±2% at tilts 10°/30°/60°), which is not validation."
  The Singapore section is titled "Model application", never
  "Validation".
- The Singapore computation runs only after A14 approval, with the
  corrected geometry, the A9 stretched grid, and the E5 treatment.
  Outputs: `repro/singapore_qrear.py`, `singapore_qrear.json`,
  `singapore_qrear.md`, and the figures in R5.

## R4 — Withdrawn items (what disappears entirely)

- H3 (Singapore close-mounted gain bound <1%) — withdrawn, gain-based.
- H5 (Morris μ* inequalities on predicted gain) — withdrawn, gain-based.
- Singh 2012 consistency check **as a validation claim** — withdrawn.
  Singh et al. 2012 remains a cited literature reference (Singapore
  rooftop, ~10% measured gain at 10° tilt, 100 cm clearance) and may be
  discussed as context, but the paper makes **no gain prediction at
  Singh geometry** and reports no Singh comparison as a verdict.
- Hunutlu 2026 case study **as a validation claim** — withdrawn (its
  monofacial baseline is simulated, not measured). Hunutlu et al. 2026
  remains a cited literature reference only.
- Diagnostic D1 (H4, the front-factor error) stands as a diagnostic,
  unchanged: the original paper's rear formula used the front view
  factor, and the corrected bounds are reported in Methods.
- The original preregistration title ("clearance-parameterized analytic
  bound for rooftop bifacial gain") is superseded by the R1 title. The
  deliverable filename is unchanged:
  `files/papers/2026-12-10-bifacial-srvf-rear-irradiance-expert-test-en.md`.

## R5 — Figures, tables, citations (updated plan)

- Figures (≥4, all from real computed data unless labelled schematic):
  Fig 1 SRVF geometry schematic (method diagram, labelled schematic);
  Fig 2 Pike validation scatter, measured vs modelled Qrear, y = x
  (the validation figure); Fig 3 Pike gain failure, measured vs
  modelled gain scatter, y = x, plus monthly gain-error bars; Fig 4
  Singapore Qrear bounds vs tilt, h/albedo grid (model predictions,
  labelled); Fig 5 gain-gap diagnostic (monthly gain error with the
  +3 K/+5 K temperature sizing, and clipping bars). Figure data from
  `repro/pike_validation.json`, `repro/gain_gap_diagnostic.json`,
  `repro/singapore_qrear.json`.
- Tables (≥2): Table 1 parameters/methods (model parameters, datasets,
  validation criteria, instrument precision as reported); Table 2 H1/H2
  per-h verdicts (all 7 h, RMSE/bias/coverage); Table 3 Singapore Qrear
  bounds (tilt × h × albedo); Table 4 hypothesis verdicts (H1 FAIL, H2
  PASS, H3′ bounds, H5′ sensitivity, D1 diagnostic).
- Citations ≥25 (target 30–40), verified one by one; a literature
  brief is being prepared from the Stage 1 pool plus targeted new
  reads (bifacial modelling, validation, temperature, clipping,
  albedo). No aggregator sites, no vendor webpages as evidence, no
  second-hand citations.

## What does NOT change

- H2 (wording, tolerances, numbers, verdict); the Pike validation
  data, day masks, temperature coefficients, BF = 0.94, predictive
  interval construction; D0b/Part A/Part B/F4/E5 passes; unit tests
  (A3 D1 + A12 T-a/T-b/T-c); the A1 falsification rule and the stop
  rules; the transparency requirement (the paper reports the full
  history: benchmark 0/54 and its withdrawal, the mirror-geometry
  defect and fix, the E5 re-registration, the H1 failure); the
  deliverable filename; the reproducibility package; the Paper
  standard hard gates (the paper is scored against them, with the
  validation gate judged on H2 and the H1 failure reported, not
  hidden). The daily paper cron remains paused.

## What A14 asks the domain review to judge

Whether R1–R5 re-scope the paper soundly: the three claims are
exactly as stated and no gain claim survives anywhere; H1 is reported
as a failed validation with its numbers and diagnostic evidence and
no dilution; the Singapore application is predictions-only with the
validation domain and extrapolation labelled; the withdrawn items are
fully withdrawn; and gates (a) and (b) still pass. If any defect
remains, verdict REVISE with the specific defect named. If sound,
APPROVE.
