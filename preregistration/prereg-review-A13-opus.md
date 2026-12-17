**APPROVE**

**2. N1: fixed.** All elements match the A11 specification in substance:
- the fixed denominator D (old-treatment total front POA, albedo 0.25, reported GHI, explicitly not the E5 total at measured albedo);
- (a1) S(ρ_m) − U(ρ_m, G_con), with albedo and irradiance held equal, bounded <2% two-sided;
- (a2) U(ρ_m, G_con) − U(ρ_m, G_rep), reported with the monthly closure ratio;
- (a3) U(ρ_m, G_rep) − U(0.25, G_rep), reported;
- the net (a1+a2) bounded <2% two-sided;
- exact additivity with residual < 0.01 pp, which telescopes algebraically and so serves as an implementation check;
- the part (b) identity (ρ_m/0.25 − 1) × old ground term / D within 0.1% in every month;
- the stop rule on (a1) or (a1+a2) under the A10/A12-corrected geometry;
- coverage per month and per h ∈ {0.40, 1.00} m.

The superseded mirrored-geometry L1 values are correctly withdrawn.

**3. Gates**
- **Gate (a): PASS.** The SRVF model remains the single registered research claim. N1 only re-specifies an internal consistency check on the E5 treatment change and alters no model element or hypothesis.
- **Gate (b): PASS.** The following are explicitly unchanged:
  - Pike 2021 measured-data validation (10 monthly points, BF 0.94, monthly measured albedo, NASA POWER weather);
  - day masks;
  - temperature coefficients;
  - predictive intervals;
  - H1/H2 tolerances at all 7 h values;
  - stop rules.

  The decomposition uses only measured albedo and reported or derived irradiance, so nothing is tuned to the gain/Qrear validation targets.

**4. Blocking defects:** None.

**5. Residual risks the paper must state**
- **Dependence on A12.** The (a1) and (a1+a2) bounds, the A6 G5 balance identity and the h = 20 m limit are only meaningful under the A10/A12-corrected geometry. If A12 is not approved, or its regression tests T-a/T-b/T-c fail, the A13 check cannot be executed. The paper must not report any (a) values until A12 passes.
- **No stated failure consequence for the two diagnostic checks.**
  - Failure of additivity (> 0.01 pp) or of the (b) identity (> 0.1%) has no stated consequence.
  - The paper should state that either failure is treated as an implementation error that halts E5 until resolved. It must not be reported as a result.
  - The paper should also specify whether "0.1%" is relative to the predicted albedo part or in percentage points of D.
- **Large (a2) is reported, not bounded.** Given the reported closure gaps of up to 68%, (a2) alone may be large in some months. Readers should be told that the net (a1+a2) bound, not (a2), carries the constraint. The paper should also say whether a large closure ratio indicates a NASA POWER GHI/DNI/DHI inconsistency that affects the validation inputs themselves.
- **Limited h coverage.** The h-independence of D and of the pvlib ground term means the per-h check tests only the SRVF term. The paper should state this, and state that (a1) is checked at h = 0.40 and 1.00 m only, not at all 7 grid values used for H1/H2.
- **Transparency of the record.** The paper must report:
  - the original E5 wording;
  - the 4/10 failure with numbers;
  - the mirrored-geometry L1 values marked as superseded;
  - the A11→A13 re-registration history.

  This is needed so that the redefinition of check (a) after the fact is visible to readers.