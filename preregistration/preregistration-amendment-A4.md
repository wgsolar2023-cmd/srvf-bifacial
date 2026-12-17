# Stage 3 expert test — Amendment A4 to the pre-registration

## Status

Amendment A4 is a **delta** to A1+A2+A3 (the approved design). It is triggered
by the benchmark result of 2026-12-10: the 54-cell SRVF-2D vs bifacialvf
benchmark **FAILED 0/54** (`repro/benchmark.md`), and per the registered stop
rule (A2 C3) the pipeline stopped. Everything in A1/A2/A3 not changed here
stands. No computation or drafting has been done beyond the benchmark. A4 must
pass a domain review before any further computation or drafting begins.

## Why the benchmark failed, in one paragraph (evidence, benchmark.md)

Front POA agrees within 1.3% at tilt 10° — the models agree on the front and
disagree only on the rear. Removing the two physics terms bifacialvf omits —
module shadow on the ground and sky obstruction of ground diffuse (F_sky, A2
C2) — from SRVF reproduces bifacialvf within 1.4% at tilt 10°. Direction
check: SRVF gain 8.9% at tilt 10°, 40 cm clearance vs Singh 2012 ~10% measured
at 100 cm (correct direction); bifacialvf gives 19.1% at 40 cm (physically
backwards). Energy bound: bifacialvf gain 106.1 pp at Singapore tilt 30°,
albedo 0.85 (Qrear/Qfront = 1.13) exceeds the ~0.79 physical maximum. Residual
~8% gap remains at tilt 60° after removing both terms (likely bifacialvf's
front-reflected term / AOI treatment; not isolated — open item).

## E1 — The full-grid agreement criterion is withdrawn (A2 C3)

The registered criterion (every one of 54 cells: Qrear ±5% and gain ±2 pp vs
bifacialvf) is withdrawn in full. It assumed bifacialvf is a correct reference
for rear irradiance; the benchmark evidence shows it is not: it omits ground
shadow and sky obstruction and overestimates rear irradiance at low tilt and
high albedo. Keeping the criterion would require SRVF to reproduce a
known-wrong reference. The criterion is replaced, not relaxed: see E2.

## E2 — Replacement benchmark (two parts, both must pass)

**Part A (shared front):** SRVF front POA vs bifacialvf front POA within ±5%
on the same 54-cell grid (3 h/L × 3 tilt × 3 albedo × 2 latitudes, one month
hourly each). This tests the transposition both models share; the benchmark
already shows 1.3% agreement at tilt 10°.

**Part B (same-physics rear limit):** SRVF with both disputed terms disabled
(no module shadow; F_sky = 1 for all ground cells) must reproduce bifacialvf
monthly Qrear within ±5% on the same 54-cell grid. This is the limit in which
the two models use the same physics; the benchmark demonstrated 1.4% at tilt
10°, and E2 requires it across the grid.

If either part fails, the implementation is not trusted and no
field-validation claim is made — the stop rule stands, only its test changes.
The pitch-3 rowed case remains a documented limitation, not part of the
criterion (A2 C3 unchanged on this point).

## E3 — Rear-irradiance arbitration moves to the Pike 2021 measured data (H1/H2 unchanged)

The rear model is now arbitrated by the Pike 2021 measured data alone, through
H1 and H2 exactly as registered (A1 §Hypotheses as amended by A2 C4 and A3
D2): RMSE ≤ 3 pp, |bias| ≤ 2 pp, coverage ≥ 8/10 months inside the predictive
interval, at every value of the dense h grid {0.40, 0.50, 0.60, 0.70, 0.80,
0.90, 1.00} m for an unconditional claim, conditional sub-range otherwise,
fail if no grid value passes. Nothing about H1/H2 changes — no tolerance is
loosened, no grid value is dropped, no month is dropped. The validation bar is
unchanged; only the failed reference-model gate is replaced. If H1/H2 fail at
all h values, the pipeline stops with an honest failure report and no
re-tuning (A1 falsification section unchanged).

## E4 — The 60° residual is carried as a stated limitation with a bound

The ~8% residual gap at tilt 60° (after removing both disputed terms) is not
explained. Pike is a 60°-tilt site, so the residual is directly relevant to the
validation. A4 registers the following handling: (a) the paper will report the
residual and its likely sources (bifacialvf front-reflected term / AOI
treatment) as an open item; (b) the H1/H2 tolerances and predictive intervals
are the guardrail — if the residual biases SRVF at 60°, it will show up as
H1/H2 failure, which is reported, not hidden; (c) the paper will state that
the residual is a discrepancy between two models, not a measured error, and
that only the Pike measured data can arbitrate it. No parameter is tuned to
close the residual.

## E5 — Front ground term computed from SRVF's own ground field (benchmark.md, Known limitation)

SRVF's front POA currently uses pvlib's ground term with fixed albedo 0.25 and
unshaded GHI, not the actual albedo and SRVF's own (shaded, sky-obstructed)
ground field. From A4 on, the front ground term is computed from SRVF's own
ground field (W_front matrix, same machinery as the rear) with albedo = 0
passed to pvlib. **Check:** at the Pike geometry (60°, albedo 0.21) the change
in monthly front POA must be <2%; if it exceeds 2%, stop and investigate
before any validation run. At the Pike site the expected change is <1%
(benchmark.md).

## What does NOT change

- Hypotheses H1, H2, H3, H5 and Diagnostic D1 (wording, tolerances, domains)
  — unchanged.
- Dense h grid {0.40…1.00} m, predictive interval construction (BF [0.89,
  0.99], h range, albedo ±0.05, GHI scale 0.95–1.05) — unchanged.
- Unit tests (A3 D1: convergence <1%, h→∞ limit, sanity) — unchanged, must
  still pass.
- Validation data (Pike 2021 digitized data, NASA POWER weather), day masks,
  temperature coefficients — unchanged.
- Morris specification (A2 C6), Singh consistency check, Hunutlu case-study
  status — unchanged.
- Figures/tables plan, citation target (≥25, target 30–40), deliverable
  filename, reproducibility package — unchanged.
- Stop rules: new benchmark fails → stop; H1/H2 fail at all h → stop with
  failure report; no parameter is ever tuned to the validation targets.

## Transparency requirement

The paper must report the benchmark failure (0/54), the evidence that
bifacialvf omits real physics, and the A4 change itself, in the Methods and in
the limitations — a reader must be able to see that the reference-model gate
was replaced and why, with the numbers (1.4% same-physics agreement, 106.1 pp
bound violation, 19.1% backwards gain).

## What A4 asks the domain review to judge

Whether E1–E5 fix the failed benchmark honestly: is the replacement benchmark
(E2) a sound implementation check; is transferring rear arbitration to the Pike
measured data (E3) valid without loosening the validation bar; is the 60°
residual handled honestly (E4); is the front ground-term fix (E5) sound and
bounded; and whether gates (a) (one new thing) and (b) (validation against
measured data) still pass. If any defect remains, verdict REVISE with the
specific defect named. If sound, APPROVE.
