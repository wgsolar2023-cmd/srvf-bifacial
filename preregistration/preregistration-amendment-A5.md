# Stage 3 expert test — Amendment A5 to the pre-registration

## Status

Amendment A5 is a **delta** to A1+A2+A3+A4. It is triggered by the A4 domain
review (GPT-5.6 Sol Pro, `prereg-review-A4-gpt.md`, 2026-12-10, verdict
**REVISE**, 7 defects). The reviewer found A4 "directionally sound" and the
measured-data thresholds preserved, but the replacement benchmark (A4 E2)
internally inconsistent with the known 60° residual, not demonstrably
same-physics, untested on the novel physics retained, and unharmonized with
E5; the claim wording (E3) and the E5 check needed tightening. Everything in
A1–A4 not changed here stands. No computation or drafting has been done beyond
the benchmark. A5 must pass a domain review before any further computation or
drafting begins.

## F1 — Residual isolation (D0), registered diagnostic before Part B evaluation (defects 1, 2, 6)

D0 isolates the ~8% residual at tilt 60° by mechanism, before Part B is
evaluated. The two candidate terms named in A4 are resolved from the
bifacialvf source itself (`venv/.../bifacialvf/vf.py`, `sun.py`), read
2026-12-10:

- **D0a (front-reflected term): ruled out, established.** bifacialvf adds
  PV-front-reflected irradiance (`PVreflectedIrr`) only for rowType interior /
  first, never for single / last. The benchmark ran interior and single and got
  identical results cell by cell (max diff 0.00 pp) on all 54 cells: at pitch
  10 the row behind is 16.5 m away and the reflected band vanishes. The
  front-reflected term contributes 0.00 on this grid. No further work.
- **D0b (AOI treatment): the identified candidate.** bifacialvf applies two AOI
  treatments SRVF lacks: (i) a 1-degree hemispherical segment AOI correction
  table for glass (`SegAOIcor`, index 0, values 0.058–0.988) to rear sky
  diffuse, horizon brightening, ground-reflected and PV-reflected components;
  (ii) `aOIcorrection` — the Sjerps-Koomen air-glass physical IAM model
  (n2 = 1.526, `sun.py`) — to rear beam + circumsolar. D0b computes SRVF rear
  at the 60° cells with the same AOI treatment applied: rear beam ×
  `aOIcorrection(1.526, AOI_rear)`, and rear diffuse (sky + ground-diffuse) ×
  the view-factor-weighted mean `SegAOIcor` over the rear field of view
  (weights = the W-matrix row sums per 1° segment; glass table, index 0).
  If the 60° gap closes to within ±5%, AOI is the identified source.
- **D0c:** if after D0b more than 5% remains unexplained at any 60° cell,
  Part B fails and the pipeline stops. The harmonization is defined by
  component identity using bifacialvf's own published tables and functions —
  no parameter is fitted to the benchmark result, no tolerance is widened, no
  cell is exempted.

## F2 — Part B redefined (defects 1, 2; replaces A4 E2 Part B)

Part B compares the **harmonized common-component rear irradiance**: SRVF rear
WITH the D0b AOI treatment applied vs bifacialvf rear, monthly Qrear within
±5% on the 54-cell grid. The compared components are enumerated: (i)
ground-reflected beam + diffuse with shadow OFF and F_sky = 1; (ii) rear sky
diffuse; (iii) rear beam — all with the same AOI treatment (D0b). The
front-reflected term is excluded from both sides (zero on this grid per D0a).
**E5's ground-field treatment is DISABLED during Part B:** the front ground
term uses the same fixed-albedo pvlib treatment as the benchmark run, so Part
B tests the rear only; E5 applies to the Pike validation runs (F7). If Part B
fails → stop, no field-validation claim.

## F3 — Part A redefined (defect 4; replaces A4 E2 Part A)

Part A compares front POA with the ground-reflected component **excluded on
both sides** (beam + sky diffuse only — pure Perez transposition), within ±2%
on the 54-cell grid. The front ground-reflected component is reported
separately per cell (diagnostic, not pass/fail), because the ground treatments
intentionally differ after E5. Full front POA is no longer used as the
comparison quantity.

## F4 — Component tests for the retained novel physics (defect 3; new, preregistered)

The following tests must pass before any result is used. They test the
implementation of the physics A4 E2 could not test (spatial shadowing, sky
obstruction, view-factor machinery) — not just the code's convergence:

- **T1 shadow geometry:** at solar noon with sun due south, the analytic
  shadow-edge position vs the model's shadow mask — agreement within one
  ground cell (0.25 m) at the central geometry (h = 0.70 m, θ = 60°).
- **T2 F_sky bounds:** 0 ≤ F_sky ≤ 1 for all ground cells; F_sky → 1 far from
  the row (>10 m); F_sky beneath the module centre at h = 0.2 m within the
  verified [0.55, 0.75] (restates A3 D1).
- **T3 view-factor closure:** for each slope point, F_sky,rear + F_ground,rear
  = 1 (unobstructed); the W-matrix row sums equal the unobstructed ground view
  factor within 0.5%.
- **T4 energy conservation:** rear irradiance ≤ albedo·GHI + DHI + DNI at
  every hour; Qrear fraction ∈ [0, 1] every month; rear irradiance ≥ 0.
- **T5 limits:** h = 20 m rear ground-reflected → ρ·GHI·F_ground,rear within
  1%; h → 0 with sun overhead, beam-reflected → 0 (computed, reported)
  (restates A3 D1).

## F5 — Claim wording (defect 5; E3 restated)

The paper will state that Pike's concurrent measured bifacial/monofacial
output (NME ratio → gain) supports or rejects the SRVF-based predictions; it
will **not** state that rear irradiance itself was directly measured. Qrear
fraction is computed from measured quantities via Eq. 4 as printed; the paper
will state its provenance explicitly as verified against the Pike text at
drafting time (whether a rear radiometer was used or Qrear is derived from
measured NME and front POA). If the Pike text does not confirm a rear
radiometer, H2 is reported as a derived-quantity check, not a direct
measurement. H2's numerical criteria are unchanged either way.

## F6 — E4 rewritten (defect 6)

The residual is reported; D0 harmonization (F1) is the resolution path. If D0
leaves >5% unexplained, Part B fails and the pipeline stops at the benchmark —
E4 no longer waits for Pike validation to arbitrate the same discrepancy. Any
residual remaining after harmonization within tolerance is reported as an open
item with its magnitude. E4's transparency requirements stand: report the
residual, no tuning, model disagreement — not measured error.

## F7 — E5 revised (defect 7)

The <2% check applies **separately to each of the 10 Pike validation
months**, denominator = that month's front POA. Plus a component-level test:
the front ground component from SRVF's ground field must satisfy (a) energy
conservation — front ground-reflected irradiance ≤ albedo × GHI ×
F_ground,front at every hour; (b) unobstructed limit — at h = 20 m it equals
ρ·GHI·F_ground,front within 2%.

## Gates (a) and (b) — unchanged, per the A4 review

Gate (a) (one new thing: reduced-order SRVF model with spatial shading,
validated against measured data) and gate (b) (validation against measured
data) remain intact, with claims limited to what Pike validates (F5). E5 is
part of making the same SRVF model internally consistent, not a separate
research contribution.

## What does NOT change (from A4)

- H1, H2, H3, H5 and Diagnostic D1 (wording, tolerances, domains); dense h
  grid {0.40…1.00} m; predictive interval construction; unit tests (A3 D1);
  validation data, day masks, temperature coefficients; Morris specification
  (A2 C6); Singh consistency check; Hunutlu case-study status; figures/tables
  plan; citation target (≥25, target 30–40); deliverable filename;
  reproducibility package; stop rules (new benchmark fails → stop; H1/H2 fail
  at all h → stop with failure report; no parameter ever tuned to the
  validation targets); transparency requirement (report the 0/54 benchmark
  failure, the evidence, and the A4/A5 changes, with numbers).

## What A5 asks the domain review to judge

Whether F1–F7 fix the seven defects of the A4 review: (1) D0 isolates the
60° residual by mechanism and Part B no longer fails by design; (2) Part B
is demonstrably same-physics with enumerated components and E5 disabled
during it; (3) the component tests F4 test the retained novel physics;
(4) Part A compares common direct/sky components with the ground component
reported separately; (5) the claim wording (F5) says only what Pike
validates; (6) E4 is procedurally consistent with the new Part B; (7) the
E5 check is per-month with a defined denominator plus a component-level
test; and whether gates (a) and (b) still pass. If any defect remains,
verdict REVISE with the specific defect named. If sound, APPROVE.
