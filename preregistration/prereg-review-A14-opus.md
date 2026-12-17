**REVISE**

**R1 — partly.** The three claims and the title fit the re-scope, and no gain claim survives, but P1's component list includes "separate bifacial/monofacial temperature coefficients." Those belong to the rejected gain chain. Remove them from P1, or, if they enter the Eq. 4 Qrear derivation, state this explicitly, because that would blur the "irradiance validated / conversion not" split.

**R2 — sound (minor fix).** Every H1 number matches the validation record: RMSE 4.23–5.47 pp; bias +3.64 to +4.94 pp; coverage 3/10; 9/10 months over-predicted; worst month Aug 2019 at +7.29 pp; mean bias +4.45 pp at h 0.70 m; pessimistic corner still over-predicts 7/10. The diagnostics also match: clipping 2.835/1.3 and 3.076/1.4 kWh (≈2.2×); summer 0.012–0.041 kWh/month; +3 K closes 0.63–1.14 pp; ~+13 K needed. The "cause unexplained" statement, no re-tuning and the forbidden-wording rule are present. However, the R2 reporting bullet gives the inversion result only as "~5 pp" and must carry the record numbers (Jun-19 +4.0 vs +8.9 pp; Mar-20 −11.0 vs −5.4 pp). The permitted phrase should read "+3.6 to +4.9 pp," not "~+4–5 pp."

**R3 — partly.** The grid, the extrapolation tagging of h 0.10–0.30 m, H5′ replacing Morris, the mandatory labels and the "Model application" title are all correct. The tilt-extrapolation statement (validated at 60° only; Parts A/B are cross-model, not validation) is honest. The validation-domain statement has two problems:

- **Clearance is overstated.** In Pike, h 0.40–1.00 m was a swept range for an *uncertain installation clearance*; it also appears as an uncertainty corner. H2 passing at all 7 h therefore shows robustness to unknown h, not a validated h-dependence. "Inside the validated h range" overstates this.
- **Sun and climate extrapolation is missing.** The label omits the solar-geometry and climate extrapolation from 64.8°N to 1.35°N: near-zenith sun, the under-module shadow position, and a high diffuse fraction. For rear irradiance this matters as much as tilt.

**R4 — complete.** H3, H5 (Morris on gain), and Singh 2012 and Hunutlu 2026 as validation claims are all withdrawn. Both papers remain as context only, with an explicit ban on any gain prediction at Singh geometry. D1 is retained as a diagnostic, and the old title is superseded.

**Gate (a): PASS.** The one new thing remains: the H2-validated SRVF rear-irradiance model together with the quantified, diagnosed-but-unexplained failure of the irradiance-to-gain conversion.

**Gate (b): PASS.** H2 is unchanged, H1 is reported in full with registered (not re-run) numbers, no parameter is re-tuned, and the Singapore outputs are confined to "Model application" as predictions. The R3 clearance wording must still be fixed so that it does not imply more validation than exists.

**8. Blocking defects.** Approval is blocked by three text-level defects; none needs new computation.

1. **Clearance wording (R3 label and H3′).** Replace "inside the validated h range / validated h 0.40–1.00 m" with wording such as: "the Pike installation clearance is uncertain; H2 passes for every assumed clearance in 0.40–1.00 m. This shows robustness to that uncertainty and does not validate the model's clearance dependence."
2. **Extrapolation label (R3).** Add latitude, solar-elevation and diffuse-fraction extrapolation (Fairbanks 64.8°N to Singapore 1.35°N) to the mandatory label in the Abstract, Results and Conclusions.
3. **P1 component list (R1).** Strike the temperature coefficients from P1, or declare their role in Eq. 4.

Also fix, though not individually blocking:

- Put the inversion numbers in R2 and use "+3.6 to +4.9 pp" in the permitted phrase.
- In Fig 5, use only sizings that exist in `gain_gap_diagnostic.json`: the record shows +3 K and ~+13 K, and "+5 K" is not confirmed.
- Cite the source of "albedo 0.13–0.83" in the Pike monthly albedo record.
- State that the absolute rear kWh/m²/yr in H3′ inherits the E5 front-POA treatment and was not itself validated (H2 validated the Qrear share).

**9. Residual risks the paper must state**

- **How measured Qrear was obtained.** If measured Qrear was derived from Pike energy data via BF or temperature correction, the H2 pass and H1 fail share inputs. The paper must explain why one passes while the other fails, or acknowledge the tension.
- **Validation strength.** H2 rests on 10 monthly points from one site, one tilt (60°) and an uncertain clearance, with coverage exactly at the ≥8/10 threshold. That is marginal evidence, not a broad validation.
- **Untested Singapore conditions.** Singapore predictions sit outside the validated tilt, latitude, sun geometry and climate, and the close-mounted values also sit outside the swept clearance. Structural model error there is untested.
- **Unexplained gain gap.** The gap of roughly +4 to +5 pp may originate partly in Qrear-to-POA effects that monthly Qrear aggregation masks, such as rear non-uniformity, mismatch or spectral effects. The paper cannot rule out that P1's validity is aggregation-dependent.
- **No energy-yield inference.** Readers must not convert Singapore Qrear into gain using BF × Qrear. The paper should state explicitly that this conversion is exactly the step shown to fail.