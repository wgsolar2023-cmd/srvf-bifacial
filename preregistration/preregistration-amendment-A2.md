# Stage 3 expert test — Amendment A2 to the pre-registration

## Status

Amendment A2 is a **delta** to Amendment A1 (`preregistration-amendment-A1.md`).
It does not replace A1; it corrects the six points the second review
(GPT-5.6 Sol, `prereg-review-A1-gpt.md`, verdict **REVISE**, gates (a)/(b) FAIL)
found still wrong or incomplete. Everything in A1 not changed here stands.
No computation or drafting has been done under any version. A2 must pass a third
review before any computation or drafting begins.

Second-review summary (accepted in full): 12 required changes — 7 addressed,
5 partly addressed (items 1, 3, 7, 8, 12). Gate (a) FAIL (registered physical
limits not all correct; benchmark acceptance only at the central cell).
Gate (b) FAIL (clearance unmeasured; H1/H2 can pass at an assumed central value
even when the verdict changes over the range). H1/H2 testable but need a
range-robustness rule; H3 testable; H4 not testable as a hypothesis;
H5 partly testable (Morris domains incomplete).

## C1 — The h→0 limit was wrong (A1 §Model / Correct limits)

The reviewer is right: at h→0 the lower edge touches the ground but the upper
edge is at height L·sinθ (1.43 m at 60° tilt), and the upper portion of the rear
retains a view of sunlit ground beyond the shadow's far edge, the extent
depending on solar direction. The beam-reflected component therefore does NOT
generally vanish at h→0.

**Replaced limit statement:** as h decreases, the module's shadow covers an
increasing fraction of the view-factor-weighted ground, so the module-averaged
beam-reflected rear irradiance decreases monotonically with h at fixed sun
position; the h→0 value is computed by the model, not asserted. The h→∞ limit
stands (shadow subtends a vanishing angle; ground-reflected → ρ·GHI·
F_ground,rear). **Unit test (replaces the old h→0 zero test):** the
module-averaged beam-reflected rear irradiance decreases monotonically with h
over h ∈ {0, 0.2, 0.5, 1.0, 2.0} m at three sun positions (low morning sun,
solar noon, low evening sun), and the h→∞ value equals ρ·GHI·F_ground,rear
within numerical tolerance. The θ=0 and θ=90° unobstructed view-factor limits
in A1 are confirmed correct by the reviewer and stand.

## C2 — Shaded ground must not receive full DHI (A1 §Model / Computation step 3)

The reviewer is right: a ground cell in the module's shadow also has part of its
sky hemisphere obstructed by the module itself, so it receives less than full
DHI. This matters most at low clearance.

**Replaced ground-illumination rule:** each ground cell receives
DHI × F_sky,ground(cell), where F_sky,ground(cell) = 1 − F_module(cell) is the
fraction of the sky hemisphere not obstructed by the module row as seen from
that cell, computed analytically from the solid angle subtended by the four
module rectangles (3D). Sunlit cells receive DNI·cosθ_z + DHI×F_sky,ground(cell);
shaded cells receive DHI×F_sky,ground(cell) only. The diffuse sky is treated as
isotropic (stated limitation; anisotropy of diffuse remains a residual risk,
§C7). **Unit test:** F_sky,ground → 1 far from the row (>10 m); F_sky,ground
< 0.5 directly beneath the module centre at h = 0.2 m. The rest of step 3
(shadow parallelograms, sunlit/shaded test) stands.

## C3 — Benchmark criterion applies to the full grid, not the central cell
## (A1 §Reference-model benchmark)

**Replaced criterion:** the criterion applies to **every cell of the pitch-10
grid** (3 h/L × 3 tilt × 3 albedo × 2 latitudes = 54 cells, each one month of
hourly data). The benchmark passes iff **every** cell meets monthly rear POA
irradiance (Qrear) within ±5% and monthly gain within ±2 pp (SRVF-2D vs
bifacialvf at pitch 10). Any failing cell is reported with its cause; a single
failing cell fails the benchmark. The pitch-3 rowed case remains a documented
limitation (expected divergence), not part of the pass criterion. The
bifacialvf substitution is accepted by the reviewer (assumptions and outputs
harmonized; tolerance enforced across the full grid).

## C4 — H1/H2 pass only if they hold across the full clearance range
## (A1 §Hypotheses H1, H2; gate (b))

**Replaced pass rule for H1 and H2:** the criteria (RMSE ≤ 3 pp, |bias| ≤ 2 pp,
coverage ≥ 8/10 months inside the predictive interval) must hold at **h = 0.40 m,
h = 0.70 m, AND h = 1.00 m** (the full registered clearance range, other inputs
at central values) for an **unconditional** validation claim. If the criteria
hold only over a sub-range, the validation is reported as **CONDITIONAL on that
h sub-range** (stated explicitly in the abstract, results, and conclusions),
not as an unconditional validation. If they hold at no h value, H1/H2 fail.

**Basis of the h range (photogrammetric, stated):** the range 0.40–1.00 m is the
estimate from Pike Fig. 1, using the module's projected vertical extent
(1.65·sin60° = 1.43 m) as the scale: the lower edge sits roughly one-third to
two-thirds of that extent above the snow surface (~0.5–1.0 m), widened to
0.40–1.00 m for perspective, terrain, and snow-depth uncertainty. The range is
not narrowed by this estimate. Clearance remains the dataset's one unmeasured
input; the range-robustness rule above is the response, not a claim that the
photograph measures h precisely.

## C5 — H4 withdrawn as a hypothesis; reclassified as Registered Diagnostic D1
## (A1 §Hypotheses H4)

H4 had no falsifiable criterion (the identity is predetermined; the diagnostic
had no threshold). **H4 is withdrawn as a hypothesis and reclassified as
Registered Diagnostic D1:** the unobstructed rear/front ground view-factor
ratio at θ = 10° is (1+cos10°)/(1−cos10°) ≈ 130 (geometric identity, no
pass/fail); the paper additionally reports the ratio of total rear irradiance
from the SRVF model to that from the front-factor formula (1−cosθ)/2 at
Singapore 10° tilt as a diagnostic of the Stage 2 error magnitude (reported,
no threshold). The hypotheses are now **H1, H2, H3, H5** (H5 keeps its number
to avoid renumbering confusion). The falsification section of A1 is updated:
failure of H1, H2, H3, or H5, or of the benchmark (C3), rejects the model as
stated.

## C6 — H5 Morris analysis fully registered (A1 §Hypotheses H5, §Uncertainty)

**Registered Morris specification (replaces the incomplete H5 text):**

- Method: Morris elementary effects, r = 20 trajectories, p = 4 levels,
  step Δ = 1/(p−1) = 1/3 of the parameter range. All parameters normalized to
  [0,1] before computing elementary effects, so effects are comparable across
  units. Elementary effect EE_i = [y(x + e_i·Δ) − y(x)]/Δ in normalized units.
  Reported per parameter per baseline: mean |EE| (μ*) and standard deviation
  (σ). Ranking by μ*.
- Parameters and ranges: h; albedo; BF; GHI scale; module gap; Δγ (the
  bifacial–monofacial temperature-coefficient difference, γ_mono − γ_bi).
- Two baselines: low clearance (h0 = 0.20 m; h varied in [0.05, 0.40] m) and
  high clearance (h0 = 1.00 m; h varied in [0.60, 1.50] m). Other parameters
  varied identically at both baselines: albedo ∈ [0.10, 0.90]; BF ∈ [0.65, 0.95];
  GHI scale ∈ [0.95, 1.05]; gap ∈ [0, 0.50] m; Δγ ∈ [0.10, 0.18] %/°C
  (central 0.14 = 0.42 − 0.28).
- Response metric: June 2019 monthly gain (same as A1).
- Signed/near-zero rule: normalized OAT elasticities are reported signed (sign
  = direction); ranking uses |elasticity| for the OAT cross-check and μ* for
  the Morris pass metric; any parameter with |elasticity| < 0.05 is reported as
  "negligible" and excluded from the ranking; ties are broken by Morris μ*.
- **H5 pass rule (restated with the defined metric):** at the low-clearance
  baseline, μ*(h) > μ*(albedo) and μ*(h) > μ*(BF); at the high-clearance
  baseline, μ*(albedo) > μ*(h). H5 passes iff both inequalities hold. The OAT
  normalized elasticities (±10% perturbations) are reported alongside as a
  cross-check, not as the pass metric.

## C7 — Residual risks (accepted; carried into the paper as stated limitations)

All five residual risks from the second review are accepted and will be stated
as limitations in the paper:

1. Clearance is inferred from a photograph and may be confounded by
   perspective, terrain, and snow depth. (Mitigated, not removed, by C4.)
2. The shaded-ground treatment neglects module obstruction and anisotropy of
   diffuse sky irradiance. (Module obstruction is now modelled, C2; anisotropy
   remains a limitation.)
3. Validation is one site and one instrument chain, using different mono/bifacial
   module technologies and interpreted temperature coefficients (the paper's
   "−28%/°C" read as −0.28 %/°C).
4. NASA POWER hourly irradiance, residual snow, soiling, mismatch, and
   nearby-array shading can create correlated monthly errors.
5. Truncated ground extent, neglected multiple scattering, and the isolated-row
   assumption limit transfer to dense or high-albedo arrays.

## What A2 asks the third review to judge

Whether C1–C6 fix the five partly-addressed required changes (1, 3, 7, 8, 12)
and whether gates (a) and (b) now pass. If any item is still not addressed, the
verdict should be REVISE with the specific remaining defect named. If the
design is now sound, APPROVE (with any residual risks to carry, per C7).
