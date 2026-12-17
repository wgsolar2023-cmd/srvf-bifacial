**APPROVE**

**2. Fix 1: fixed.** The specified sentence replaces every occurrence of the old wording in the H3′ grid, the mandatory label and the paper; the grid is renamed "the swept range over which H2 passes"; and claims of validation "as a function of / across clearances" are explicitly banned. One wording caution: the line "validated claim is Qrear at each assumed clearance separately" must not be paraphrased in the paper as validation at seven distinct clearances.

**3. Fix 2: fixed.** The label now names latitude, solar-geometry and climate extrapolation, quoting 64.8°N to 1.35°N, near-zenith sun, under-module shadow position and high diffuse fraction. It is mandated in the Abstract, Results and Conclusions, and it keeps the cross-model-is-not-validation statement for tilt.

**4. Fix 3: fixed.** The temperature coefficients are struck from P1, and the Methods statement confines them, and the Faiman model, to the rejected gain conversion with no role in Eq. 4. One caveat: "exact, not approximate" holds only for the modelled side; see 8 and 9.

**5. Non-blocking fixes: partly.**

- **Inversion numbers, albedo source and absolute-rear statement:** correctly applied.
- **Permitted phrase:** "+3.6 to +4.9 pp" is correctly adopted. However, the parenthetical saying "~+4–5 pp" is "retained only inside the sentence 'the gain conversion fails by +3.6 to +4.9 pp…'" contradicts itself, because that sentence does not contain "~+4–5 pp". The parenthetical must be deleted so that "~+4–5 pp" appears nowhere.
- **+5 K claim:**
  - I cannot open `gain_gap_diagnostic.json`. The record as summarised to me ("uniform temperature bias insufficient"; +3 K closes 0.63–1.14 pp; ~+13 K needed) neither confirms nor contradicts a +5 K entry. My A14 wording was "not confirmed", not "absent".
  - The quoted values are internally consistent. The three months close 1.90, 1.72 and 1.04 pp, matching the stated 1.04–1.90 range. The range scales linearly from +3 K (0.63×5/3 ≈ 1.05; 1.14×5/3 ≈ 1.90).
  - The ~+13 K figure only reproduces if the mean bias (+4.45 pp) is divided by the Aug-19 rate (≈0.34 pp/K). The mean +3 K rate (≈0.29 pp/K) implies ≈15–16 K. The paper must state how ~+13 K was extrapolated.
  - I accept the +5 K correction on condition that the authors confirm the key and values exist verbatim in the JSON before Fig 5 is drawn. If they do not, Fig 5 reverts to +3 K plus extrapolation only.

**6. Gate (a): PASS.** The one new thing is unchanged: the H2-validated SRVF rear-irradiance model plus the documented, quantified (+3.6 to +4.9 pp) and still-unexplained failure of the irradiance-to-gain conversion. Fix 3 sharpens the split rather than altering it.

**7. Gate (b): PASS.** The validation is intact:

- H2 is unchanged.
- H1 is reported with the record numbers and no softening; the inversion numbers are now included.
- No parameter is re-tuned, and no computation was run for A15.
- The Singapore outputs stay predictions under an expanded extrapolation label.

**8. Remaining blocking defects: none.**

All three A14 blocking defects are repaired as specified. The remaining items are non-blocking conditions to be honoured in drafting:

- Delete the self-contradictory "~+4–5 pp" parenthetical.
- Gate the Fig 5 +5 K sizing on a verbatim check of the JSON key.
- State the ~+13 K extrapolation method.
- Qualify "exact, not approximate" as applying to the modelled Qrear chain. Whether Pike's measured Qrear is temperature- or BF-independent depends on Pike's method, which A15 describes only as "derived by Pike from their measurements".

**9. Additional residual risks the paper must state** (beyond the five adopted in A15)

- **Pike's measured-Qrear method.** The paper must state concretely whether Pike's Qrear comes from rear/front irradiance sensors or is inferred from bifacial and monofacial energy. If inferred, the "exact split" holds only on the model side, and H2 and H1 share measured inputs. Residual risk 1 currently leaves this vague.
- **Digitisation uncertainty in the validation targets.** Measured Qrear comes from printed integer labels (±0.5 pp), and albedo is digitised at ±0.05. Against an H2 RMSE of 1.84–2.06 pp and coverage at exactly 8/10, this quantisation can move one or two months across the coverage boundary. The paper should say so.
- **Derivation of the ~+13 K figure.** The paper must state how ~+13 K was obtained from the per-K closure rates. A linear extrapolation from +3/+5 K assumes a constant temperature sensitivity of gain, which was not tested beyond +5 K.
- **Clearance and albedo confounding.** The paper should say whether H2's pass across 0.40–1.00 m reflects true insensitivity of Qrear to h at 60° tilt and high albedo, or compensating errors. Steep tilt and snow albedo may suppress h-dependence that will matter at Singapore's 0–30° tilts and low albedo.
- **Absolute-rear values.** Because absolute rear kWh/m²/yr inherits the unvalidated E5 front-POA treatment, Singapore absolute values should be reported with the share (Qrear), the quantity H2 actually tested, given primacy.