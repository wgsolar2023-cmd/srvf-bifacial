**APPROVE** (with three non-blocking conditions to be written into `repro/test_srvf.py` and the Methods before computation; see 6).

**M1: fixed.** The enumeration now names every item I required as corrected-geometry-only: D0b, Part B, F4 T1–T5 plus the new tests, E5, Pike H1/H2 (10 months × 7 h), H3, H5 Morris, Diagnostic D1, Singh and Hunutlu. Part A is correctly retained as rectangle-invariant, mirrored numbers are confined to a labelled Methods/transparency section, and my gate (b) condition is adopted verbatim with a stated factual basis (the pipeline stopped at E5).

**M2: fixed against the A10 specification, with one weakness that is not a defect.**
- **T-a and T-b catch the mirror.** Their tolerances (1e-9; sign test) are executable. They would have caught the mirror at every tilt below 90°. I verified the reported values:
  - Mirrored n_rear·e_slope = −sin2β gives −0.342, −0.866, −0.866 and 0 at 10°, 30°, 60° and 90°.
  - T-b gives ±L·cosβ·sinβ = ±0.825 × 0.866 = ±0.714 at 60°.
- **T-c does not catch the mirror.** Its analytic polygon is projected from the rectangle under test, so it checks only projection and masking consistency. The authors' own diagnostic shows the mirrored geometry passing T-c (gap 0.163 m ≤ 0.25 m).
- **T-c timing is not fully pre-specified.** The morning and evening timestamps are not stated, so T-c is not yet fully executable as registered.
- **This does not block approval.** The suite as a whole catches the error, and T-c matches the literal A10 request.

**M3: fixed.** I verified the arithmetic:
- **Sun vector.** tan(41.529°) = 0.8856; × cos(172.234°) = −0.9908 → −0.8775; × sin = 0.1351 → 0.1197.
- **Analytic edges.**
  - Near edge 0.614 m implies h = 0.70 m.
  - Corrected far edge: 0.614 + 1.65(cos60° + 0.8775·sin60°) = 0.614 + 1.65 × 1.260 = 2.693 m.
  - Mirrored far edge: 0.614 + 1.65(−0.5 + 0.760) = 0.614 + 0.429 = 1.043 m.
  - Solving the two widths jointly gives sinβ = 0.866, i.e. β = 60° exactly, so both ranges fit one sun vector, one L and one tilt.
- **Cell-centre quantisation explains the reported ranges.**
  - The cell centres at 0.125 + 0.25k give the mirrored range {0.625, 0.875} (2 columns) and the corrected range {0.625 … 2.625} (9 columns).
  - The column ratio of 4.5 matches the cell-count ratio 143/32 = 4.47; the residual comes from the y-skewed parallelogram.
- **My earlier error is correctly identified.** My L ≈ 0.97 / 1.58 m inferences came from fitting cell-centre-quantised ranges. My L ≈ 1 m assumption is correctly identified as wrong; L = 1.65 m (1652 mm slope length) closes the arithmetic.
- **Shadow-ON convergence passes.** The values +0.197% and +0.091% are both ≤ 0.5%.
- **The rear difference is geometry, not grid.** It moves from +5.34% to +5.45% under grid doubling (0.11 pp), which supports that attribution.

**Gate (a): PASS.** The SRVF model remains the single registered research claim, and A12 adds only tests, documentation and a re-run list, with no hypothesis or tolerance change.

**Gate (b): PASS.** The Pike 2021 validation, day masks, BF 0.94, temperature coefficients, predictive intervals and stop rules are unchanged, and no parameter is tuned to the validation targets. My gate (b) condition is now adopted. The `shadow_reconcile` diagnostic used only model-internal shadow geometry and model rear sums, with no comparison to Pike measured gain/Qrear; the paper must state this explicitly (condition 3).

**6. Remaining blocking defect: none.** Three non-blocking conditions must be recorded in the test file and Methods before the computation phase. They need no further review cycle, provided the authors add them as stated:
1. **Pin T-c timestamps.** State the exact morning and evening timestamps on 2019-06-20, including sun zenith and azimuth to 0.001°, so T-c is fully executable.
2. **Add an independent reference case to T-c.** Include a case anchored to hard-coded physical geometry rather than the rectangle under test, so that T-c alone would fail the mirror:
   - Inputs: h = 0.70 m, L = 1.65 m, β = 60°, and the noon sun vector above.
   - Expected corrected edges: [0.614, 2.693] m, tolerance 0.005 m.
   - Add an assertion that the n_front horizontal component points to azimuth 180° (south), so a consistently flipped north-facing rectangle cannot pass T-a and T-b.
3. **Compute gaps from unrounded centres.** Gap values should use unrounded cell centres (0.875 / 2.625 → 0.168 / 0.068 m), not the rounded reported 0.88 / 2.62. The paper must also declare that the A12 diagnostic involved no Pike measured-data comparison.

Separately, A12's E5 re-run depends on A13. Computation must not begin until A13 is also approved.

**7. Residual risks the paper must state:**
- **Partial test independence.** T-a and T-b are convention-dependent sign and orthogonality checks, and T-c (as originally specified) is self-referential. The regression suite protects against the mirror class of error but not against a jointly flipped azimuth convention, unless condition 2 is adopted.
- **Single diagnostic configuration.** The shadow reconciliation was demonstrated at one configuration (h = 0.70 m, β = 60°, one June noon). The shadow-ON convergence must be confirmed in the registered re-run, and the paper should report whether it holds at h = 0.40 m, where the shadow is closest to the array and edge discretisation matters most.
- **Superseded E5/D0b/Part B passes.** The A9 passes were obtained under the mirrored geometry. All of them, and E5 (pending A13), must be re-earned; any failure under corrected geometry triggers the registered stop rules, not re-tuning.
- **Module and geometry assumptions.** L = 1.65 m assumes portrait mounting of the Suniva OPT270-60 at the Pike site. The paper should cite the source for orientation and slope length, since rear-irradiance view factors are sensitive to L/h.
- **Pre-approval diagnostics.** Diagnostic computations were made before approval (the A9/D0 precedent). The paper's transparency section must list them, their scope (shadow geometry only) and the fact that no validation-target quantity was examined.