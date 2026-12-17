# Stage 3 expert test — Amendment A13 to the pre-registration

## Status

Amendment A13 is a **delta** to A1+A2+A3+A4+A5+A6+A7+A8+A9+A10+A11+A12. It
fixes the one blocking defect the A11 domain review (Claude Opus 5.5,
`prereg-review-A11-opus.md`, verdict **REVISE**, gates (a) PASS, (b) PASS,
L2 fixed) found in Amendment A11: check (a) as worded bounds only the
*net* treatment change, so a >2% geometric field change can hide behind
an opposite-signed irradiance-closure change. A13 re-registers (a) as a
three-way decomposition on one fixed common denominator, exactly as the
reviewer specified. Everything in A1–A12 not changed here stands. No
drafting has been done. A13 must pass a domain review before any further
computation or drafting begins. The E5 re-run uses the A10/A12-corrected
geometry and the A13 check together. The L1 measured values (0.015–0.573%)
were computed under the mirrored geometry and are superseded; the (a1)
bound is re-verified under the corrected geometry.

## N1 — Check (a) re-registered as a three-way decomposition (the conflation)

Let U(ρ, G) be the unshaded isotropic ground term (pvlib ground term:
albedo × horizontal irradiance × F_ground,front) at albedo ρ with
horizontal irradiance G, and S(ρ) the SRVF front ground term at albedo ρ
(built from DNI·cos+DHI only). Let ρ_m be the month's measured albedo,
G_rep the reported GHI, G_con = DNI·cos+DHI the consistent horizontal
irradiance. The old treatment is U(0.25, G_rep); the E5 treatment is
S(ρ_m). The registered E5 change is S(ρ_m) − U(0.25, G_rep).

**Common denominator (fixed for all components, all months, all h):**
D = the old-treatment integrated total front POA at albedo 0.25 with
reported GHI, per month (and per h value where the check is per h).
D is albedo-independent and matches the original registration. It is
explicitly **not** the E5 total at measured albedo, which would inflate
with albedo and loosen (a) in exactly the high-albedo months.

**Three components, per month and per h ∈ {0.40, 1.00} m:**

| Component | Definition | Rule |
|---|---|---|
| (a1) Geometric field change | [S(ρ_m) − U(ρ_m, G_con)] / D — SRVF vs unshaded isotropic ground term, same measured albedo, same DNI·cos+DHI | **Bounded <2%, two-sided** |
| (a2) Irradiance-input change | [U(ρ_m, G_con) − U(ρ_m, G_rep)] / D — unshaded term with consistent vs reported GHI, same albedo | Reported, with the monthly closure ratio (monthly integral of G_con vs G_rep) |
| (a3) Albedo correction | [U(ρ_m, G_rep) − U(0.25, G_rep)] / D — as (b) | Reported |

**Net bound (nothing currently registered is weakened):** the net
(a1+a2) = [S(ρ_m) − U(ρ_m, G_rep)] / D — the field-plus-input change at
the same measured albedo — is also bounded <2%, two-sided, per month
per h.

**Exact additivity (verified and reported):** (a1 + a2 + a3) equals the
registered E5 value [S(ρ_m) − U(0.25, G_rep)] / D per month per h, with
residual < 0.01 pp. The additivity check is part of the E5 re-run output.

**Part (b) identity check (the missing correctness check):** the albedo
part (a3) must equal (ρ_m/0.25 − 1) × old ground term / D within 0.1% in
every month. This verifies the claimed linearity of the pvlib ground term
in albedo in every month, not only March (where
sum@0.83 / sum@0.25 = 3.3200 = 0.83/0.25 was verified).

**Stop rule:** failure of (a1) or (a1+a2) under the A10/A12-corrected
geometry triggers the existing E5 stop rule. The unchanged parts of E5
(A6 G5, both verified under the mirrored geometry and re-run under the
corrected geometry) are the component balance identity (max deviation
0.000% < 0.1%) and the h = 20 m unobstructed limit (−1.323% < 2%).

**What the split logic does and does not depend on:** the decomposition
is algebraic and geometry-independent, so the mirror error does not
invalidate the split logic — only the measured values, which are
re-computed under the corrected geometry. The albedo part (a3) has a
geometry-free numerator (pvlib term) and stands apart from any denominator
change, which is now fixed as D above.

## What does NOT change (from A12)

- H1, H2, H3, H5 and Diagnostic D1 (wording, tolerances, domains); dense h
  grid {0.40…1.00} m; predictive interval construction; unit tests (A3 D1
  plus the A12 regression tests T-a/T-b/T-c); validation data, day masks,
  temperature coefficients; Morris specification (A2 C6); Singh consistency
  check; Hunutlu case-study status; figures/tables plan; citation target
  (≥25, target 30–40); deliverable filename; reproducibility package; stop
  rules; transparency requirement (report the original E5 wording, the 4/10
  failure with numbers, and the A11/A13 re-registration). L2 (energy bound
  against DNI/DHI-consistent irradiance, worst 0.9971) stands as reviewed
  (fixed). These are re-specifications of an internal consistency check;
  no hypothesis, tolerance, validation bar, or treatment is loosened.

## What A13 asks the domain review to judge

Whether N1 fixes the blocking defect (check (a) bounding only the net
change) exactly as specified — fixed denominator D, three components with
their rules, net (a1+a2) bound, exact additivity < 0.01 pp, part (b)
identity check within 0.1%, stop rule on (a1) or (a1+a2) — and whether
gates (a) and (b) still pass. If any defect remains, verdict REVISE with
the specific defect named. If sound, APPROVE.
