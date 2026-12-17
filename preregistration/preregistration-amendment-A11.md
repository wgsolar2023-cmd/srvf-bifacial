# Stage 3 expert test — Amendment A11 to the pre-registration

## Status

Amendment A11 is a **delta** to A1+A2+A3+A4+A5+A6+A7+A8+A9+A10. It is
triggered by the E5 result of 2026-12-10 (`repro/e5_check.md`,
`repro/e5_decomposition.json`): the registered per-month <2% check failed
in 4 of 10 months (worst 8.011%, March 2020), and the pipeline stopped per
the registered stop rule. Decomposition proves the failure is entirely the
albedo correction — which E5 is *supposed* to apply — not the ground-field
change the check was meant to bound. The registered check conflates two
changes and is unachievable as worded in high/low-albedo months. A11
re-registers the check as two separate checks. Everything in A1–A10 not
changed here stands. No drafting has been done. A11 must pass a domain
review before any further computation or drafting begins. A10 (mirror
geometry fix) is a separate amendment, reviewed independently; the E5
re-run uses the A10-corrected geometry and the A11 check together.

## L1 — The E5 per-month check is split (the conflation, quantified)

- **Evidence (`repro/e5_check.md`, `repro/e5_decomposition.json`):**
  the registered check (A6 G5 + A7 H2) compares the E5 front ground term
  (SRVF's own shaded, sky-obstructed ground field at the month's measured
  albedo) against the old treatment (pvlib ground term at fixed albedo
  0.25, unshaded GHI), per month, two-sided <2%. It failed in 4/10 months:
  Mar-20 **8.011%** (albedo 0.83), Apr-20 **5.403%** (0.55), May-20
  **2.834%** (0.13), Jun-20 **2.620%** (0.15); h = 0.40/1.00 m fail the
  same way (worst 7.863%/8.086%), so the failure is not h-dependent.
  Decomposition (pvlib's ground term is exactly linear in albedo —
  verified: March sum@0.83 / sum@0.25 = 3.3200 = 0.83/0.25) splits each
  month's registered value into a field part and an albedo part. The
  **field part** (E5 vs old treatment at the SAME monthly measured albedo)
  is **0.015–0.573% in every month** — far below 2%. The **albedo part**
  (old treatment at actual albedo vs old treatment at 0.25) is Mar
  **8.584%**, Apr **5.596%**, May 2.810%, Jun-20 2.605%. The check fails
  only because of the albedo correction, which A4 E5's own motivation
  requires ("fixed albedo 0.25 … not the actual albedo"). A check that the
  treatment change is <2% cannot pass in a month whose actual albedo is
  0.83 when the old value was 0.25.
- **Re-registration (replaces A6 G5 + A7 H2 per-month check):**
  - **(a) Field-change check (the operative bound):** for each of the 10
    Pike validation months, |(monthly E5 front ground POA − monthly old
    front ground POA at the SAME monthly measured albedo)| / (that month's
    integrated total front POA) < 2%, two-sided. Measured values under the
    current geometry: 0.015–0.573% (all pass); the check is re-run under
    the A10-corrected geometry and must pass there.
  - **(b) Albedo correction (reported, not bounded):** the change from
    fixed albedo 0.25 to the monthly measured albedo is reported
    separately per month (albedo value + induced front-ground change as
    % of that month's total front POA: Mar 8.584%, Apr 5.596%, May 2.810%,
    Jun-20 2.605%, and the other six months from the re-run). It is an
    intended correction of the input, not a treatment change to be
    bounded, and carries no 2% limit.
- **Unchanged parts of E5 (A6 G5, both verified):** component balance
  identity (front ground POA = Σ W_front × ρ × G_ground, max deviation
  0.000% < 0.1%) and the h = 20 m unobstructed limit (error −1.323% <
  2%) — both PASS and are re-run under the corrected geometry.

## L2 — Energy bound restated against the consistent horizontal irradiance

- **Evidence:** the A6 G5 bound as literally worded (front ground-reflected
  irradiance ≤ albedo × reported GHI × F_ground,front) FAILS: worst ratio
  **2.318×** (2020-05-10 20:30 local, May, zenith 84°, front ground 0.42
  W/m², reported GHI 5.57 vs DNI·cos+DHI 13.54 W/m²); worst ratio among
  hours with GHI > 50 W/m² is **1.676×** (March). Cause: NASA POWER GHI
  does not close with DNI·cos+DHI — up to 68% discrepancy at low-sun
  March hours. The model builds its ground field from DNI/DHI only and
  never uses reported GHI for it, so this is a weather-input closure
  discrepancy, not model energy creation.
- **Restatement:** the bound is against the DNI/DHI-consistent horizontal
  irradiance: front ground-reflected irradiance ≤ albedo ×
  (DNI·cos+DHI) × F_ground,front at every hour. Measured worst ratio
  **0.9971** ≤ 1 — PASS. Precedent: the h→∞ unit test (A3 D1) already uses
  the DNI/DHI-consistent target instead of reported GHI for the same
  reason. The NASA POWER closure gap is documented in the paper's Methods
  (with the numbers above) and in the reproducibility package.

## What does NOT change (from A10)

- H1, H2, H3, H5 and Diagnostic D1 (wording, tolerances, domains); dense h
  grid {0.40…1.00} m; predictive interval construction; unit tests (A3 D1);
  validation data, day masks, temperature coefficients; Morris specification
  (A2 C6); Singh consistency check; Hunutlu case-study status; figures/tables
  plan; citation target (≥25, target 30–40); deliverable filename;
  reproducibility package; stop rules (D0c, Part A/B fail → stop; E5 fail →
  stop; H1/H2 fail at all h → stop with failure report; no parameter ever
  tuned to the validation targets); transparency requirement (report the
  0/54 benchmark, the evidence, and the A4–A11 changes, with numbers).
  The mirror-geometry fix is the separate amendment A10.

## What A11 asks the domain review to judge

Whether L1–L2 fix the E5 failure honestly: (1) the split check correctly
separates the field change (bounded <2%, measured 0.015–0.573%) from the
albedo correction (intended, reported, unbounded); (2) the energy bound
restated against DNI/DHI-consistent irradiance is the correct bound given
the documented NASA POWER non-closure (worst 0.9971 vs 2.318× as
literally worded); (3) nothing in the re-registration loosens a validation
bar or hides a treatment change; and whether gates (a) and (b) still pass.
If any defect remains, verdict REVISE with the specific defect named. If
sound, APPROVE.
