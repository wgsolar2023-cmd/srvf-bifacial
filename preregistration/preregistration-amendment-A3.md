# Stage 3 expert test — Amendment A3 to the pre-registration

## Status

Amendment A3 is a **delta** to Amendment A2 (`preregistration-amendment-A2.md`,
which amends A1). It corrects the two points the third review
(GPT-5.6 Sol, `prereg-review-A2-gpt.md`, verdict **REVISE**, gates (a)/(b) FAIL)
found still wrong. The reviewer states: "None that is intrinsically irreparable."
Everything in A1/A2 not changed here stands. No computation or drafting has been
done under any version. A3 must pass a fourth review before any computation or
drafting begins.

Third-review summary (accepted in full): C2, C3, C5, C6 fixed. C1 partly fixed
(the false h→0 limit is removed, but universal monotonicity with clearance is
asserted without proof and need not hold for every solar geometry). C4 partly
fixed (three clearance values do not establish robustness over the continuous
0.40–1.00 m range). H1, H2, H3, H5 testable; H1/H2 not yet as unconditional claims
over the full continuous range.

## D1 — Monotonicity assertion withdrawn; replaced by a numerical-convergence
## unit test (A2 §C1)

The reviewer is right: universal monotonicity of the beam-reflected rear
irradiance with clearance is not proved and need not hold for every solar
geometry (the shadow geometry and the view-factor weighting can interact
non-monotonically at some sun positions).

**The monotonicity unit test in A2 §C1 is withdrawn in full.** No monotonicity
of any model output with h is asserted anywhere in the design. The h-dependence
of predicted gain and Qrear fraction is a **computed output** (reported as a
curve over the h grid, §D2), not an assumed property.

**Replacement unit tests (registered, must pass before any result is used):**

1. Numerical convergence: halving the ground-cell size (0.25 m → 0.125 m) and
   doubling the slope points (8 → 16) changes the module-averaged rear
   irradiance by <1% at the central geometry (h = 0.70 m, θ = 60°, albedo 0.21,
   solar noon, June 2019 weather). If the change exceeds 1%, the grid is
   refined further until it does not.
2. h→∞ limit: at h = 20 m the module-averaged ground-reflected rear irradiance
   equals ρ·GHI·F_ground,rear within 1% (the shadow subtends a vanishing angle).
3. Energy conservation / sanity: predicted rear irradiance is non-negative at
   every hour; predicted Qrear fraction lies in [0, 1] for every month; the
   h = 0 case is computed by the model and reported, not asserted to be zero.

## D2 — H1/H2 evaluated on a registered dense clearance grid (A2 §C4)

**Replaced pass rule for H1 and H2:** the criteria (RMSE ≤ 3 pp, |bias| ≤ 2 pp,
coverage ≥ 8/10 months inside the predictive interval) must hold at **every
value of the registered dense clearance grid h ∈ {0.40, 0.50, 0.60, 0.70, 0.80,
0.90, 1.00} m** (7 values, 10 cm spacing, spanning the full registered range
0.40–1.00 m; other inputs at central values) for an **unconditional** validation
claim. If the criteria hold only over a contiguous sub-range of the grid, the
validation is reported as **CONDITIONAL on that h sub-range** (stated explicitly
in the abstract, results, and conclusions), not as an unconditional validation.
If they hold at no grid value, H1/H2 fail. The three-value rule in A2 §C4 is
superseded; the photogrammetric basis of the range (A2 §C4) stands unchanged.

The predictive interval for the coverage rule is unchanged from A1 (propagated
from BF ∈ [0.89, 0.99], h ∈ [0.40, 1.00] m, albedo ±0.05, GHI scale 0.95–1.05).
The dense-grid evaluation is cheap: the view-factor matrix is computed once per
h value; the 10-month hourly run is then a matrix operation.

## What A3 asks the fourth review to judge

Whether D1 and D2 fix the two remaining defects (C1 monotonicity, C4
range-robustness) and whether gates (a) and (b) now pass. If any defect remains,
the verdict should be REVISE with the specific remaining defect named. If the
design is now sound, APPROVE (with any residual risks to carry, per A2 §C7).
