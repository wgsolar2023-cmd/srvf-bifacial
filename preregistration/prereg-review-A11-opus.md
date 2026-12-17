**REVISE**

**2. L1: partly fixed**

(i) **Separation.** The split is the right structure, and the arithmetic closes as signed parts. Mar: 8.584 − 0.573 = 8.011. Apr: 5.596 − 0.193 = 5.403. May: 2.810 + 0.024 = 2.834. Jun: 2.605 + 0.015 = 2.620. However, the "field part" is not a pure field part. It compares SRVF, built from DNI·cos+DHI, against pvlib, built from *reported* GHI. So it mixes two things: the geometric change (shading and sky obstruction) and the irradiance-input change (reported GHI → DNI/DHI-consistent GHI). L2 itself documents a closure gap of up to 68%.

(ii) **Bounding.** The measured 0.015–0.573% bounds only the *net* treatment change. The shading reduction (negative) and the closure gain (positive when reported GHI < DNI·cos+DHI) can cancel, so a geometric change larger than 2% is not excluded. The sign flip is consistent with this kind of offset: negative in Mar/Apr, positive in May/Jun, even though a shaded, obstructed field should never exceed the unshaded field at the same irradiance. The numbers are also not evidence for the final design:
- They were computed under the mirrored geometry, which moves ground-shadow positions relative to rows and therefore changes the field part.
- They are illustrative only; (a) must be passed afresh under A10.
- The mirror error does not invalidate the split *logic*, which is an algebraic decomposition independent of geometry.
- The albedo part (pvlib, geometry-free numerator) stands, apart from any denominator change.

(iii) **No loosening.** No validation bar (H1/H2/H3/H5, intervals, masks, coefficients) is loosened, and no albedo tuning is introduced. Two points need tightening:
- Part (b) has no correctness check at all.
- The denominator ("integrated total front POA") is unspecified. If it is the E5 total at measured albedo, it inflates with albedo (Mar 0.83), mildly loosening (a) in exactly the high-albedo months.

**3. L2: fixed**

The model's ground field uses only DNI/DHI, so the DNI/DHI-consistent horizontal irradiance is the correct energy bound. The worst ratio of 0.9971 ≤ 1 is consistent with the 2.318× literal ratio, given 13.54/5.57 = 2.43 → 0.95 at that hour. The A3 D1 precedent is legitimate, provided the re-run is repeated under A10 geometry and the original 2.318×/1.676× failures are disclosed.

**4. Gates**

- **Gate (a): PASS.** The SRVF model and the registered H1/H2/H3/H5 claim are untouched; A11 only re-specifies an internal consistency check.
- **Gate (b): PASS.** The Pike 2021 data, day masks, BF 0.94, temperature coefficients, predictive intervals, and stop rules are unchanged. Monthly albedo is a measured input pre-registered by A4, not a parameter fitted to gain/Qrear targets.

**5. Blocking defect**

The defect is the conflation in check (a). As worded, it bounds the net change, which can hide a >2% geometric field change behind an opposite-signed irradiance-closure change of the same order. A11 must re-register (a) as a three-way decomposition per month and per h ∈ {0.40, 1.00}, all on one fixed common denominator.

- **The denominator** is the old-treatment total front POA at albedo 0.25 with reported GHI, so it is albedo-independent and matches the original registration.
- **Exact additivity** of the components to the registered value is verified, with residual < 0.01 pp.

The three components and their rules are:

| Component | Definition | Rule |
|---|---|---|
| (a1) Geometric field change | SRVF vs unshaded isotropic ground term, same measured albedo, same DNI·cos+DHI | **Bounded <2%, two-sided** |
| (a2) Irradiance-input change | Unshaded term with DNI·cos+DHI vs reported GHI, same albedo | Reported, with monthly closure ratio |
| (a3) Albedo correction | As (b) | Reported |

The net (a1+a2) should also stay bounded at <2%, so nothing currently registered is weakened.

Part (b) also needs an identity check: the albedo part must equal (ρ_m/0.25 − 1) × old ground term / denominator within 0.1%. This verifies the claimed linearity in every month, not only March.

Finally, A11 must state that failure of (a1) or (a1+a2) under A10 geometry triggers the existing E5 stop rule. These are cheap re-specifications, and approval should follow if they are adopted unchanged in substance.

**6. Residual risks the paper must state**

- **Post-hoc re-registration.** The E5 check was re-registered *after* it failed 4/10 months (worst 8.011%) and stopped the pipeline. The original wording, the failure, and the A11 split must be reported with numbers. A11's 0.015–0.573% figures were obtained under the mirrored (A10-defective) geometry and are superseded by the re-run.
- **Input non-closure.** NASA POWER GHI does not close with DNI·cos+DHI (up to 68% at low sun, Mar-20). The literal energy bound failed (2.318×; 1.676× for GHI > 50 W/m²), and the model's irradiance basis was chosen with that failure known. Weather-input uncertainty at 64.8°N low-sun hours propagates into front ground and rear terms and is not captured by the benchmark tests.
- **Albedo dominance at high latitude.** The albedo correction (up to ~8.6% of front POA in snow months, ρ = 0.83) is larger than any treatment effect. Validation residuals in Mar/Apr are therefore sensitive to the monthly measured albedo (spatial representativeness, snow-cover timing within the masked days), and this does not transfer to Singapore's low, stable albedo.
- **Cancellation not excluded by net checks.** Even after the decomposition, the 2% bound is on monthly integrals. Hourly geometric errors of opposite sign (e.g., morning vs evening shadow placement, the very error class A10 exposed) can cancel within a month.
- **Transfer limits.** The E5 checks are validated only on the Pike 10-month, 64.8°N configuration. Their passing does not establish the front-ground treatment for close-mounted Singapore rooftops (H3), where ground shading fraction and view obstruction are far larger.