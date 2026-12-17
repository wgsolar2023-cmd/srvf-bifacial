# Stage 3 expert test — Amendment A15 to the pre-registration

## Status

Amendment A15 is a **delta** to A1+A2+A3+A4+A5+A6+A7+A8+A9+A10+A11+A12
+A13+A14. It fixes the three blocking defects the A14 domain review
(Claude Opus 5.5, `prereg-review-A14-opus.md`, verdict **REVISE**,
gates (a) PASS, (b) PASS) found in Amendment A14, plus the four
non-blocking fixes the reviewer listed. No new computation has been run
to write this amendment; the Singapore rear-irradiance computation in
A14 R3 (as amended here) runs only after A15 approval. No drafting has
been done. A15 must pass a domain review before any further computation
or drafting begins.

## Fix 1 — Clearance wording (blocking defect 1)

Every occurrence in A14 of "inside the validated h range" and
"validated h 0.40–1.00 m" is replaced by the following wording, in the
H3′ grid, in the mandatory label, and in the paper:

> "The Pike installation clearance is uncertain; H2 passes for every
> assumed clearance in 0.40–1.00 m. This shows robustness to that
> uncertainty and does not validate the model's clearance dependence."

Consequences, stated explicitly:

- The H3′ grid h {0.40, 0.70, 1.00} m is now described as "the swept
  range over which H2 passes", never as "the validated h range".
- The close-mounted h {0.10, 0.20, 0.30} m values are labelled as
  extrapolation beyond the swept range (unchanged in substance,
  corrected in wording).
- No sentence in the paper may claim the model is validated "as a
  function of clearance" or "across clearances". The validated claim
  is Qrear at each assumed clearance separately.

## Fix 2 — Extrapolation label (blocking defect 2)

The mandatory label in A14 R3 (Abstract, Results, Conclusions) is
extended with the solar-geometry and climate extrapolation, and now
reads in full:

> "The rear-irradiance model is validated at 60° tilt in Fairbanks
> (64.8°N), for every assumed clearance in 0.40–1.00 m and monthly
> albedo 0.13–0.83. Singapore values at 0–30° tilt are model
> predictions outside the validated tilt range; close-mounted values
> are outside the swept clearance range. The application also
> extrapolates in latitude, solar geometry and climate (64.8°N to
> 1.35°N: near-zenith sun, a different under-module shadow position,
> and a high diffuse fraction), which matter for rear irradiance as
> much as tilt. The tilt-dependence of the rear model was checked only
> as a cross-model comparison (benchmark Parts A/B vs bifacialvf
> harmonised components, agreement within ±5%/±2% at tilts
> 10°/30°/60°), which is not validation."

## Fix 3 — P1 component list (blocking defect 3)

The phrase "separate bifacial/monofacial temperature coefficients" is
**struck from P1** in A14 R1. The P1 component list is now: ground
discretised cell by cell with module shadow and sky obstruction,
finite-row 3D view factors, rear beam. The amendment states explicitly,
and the paper must state in Methods:

> "The temperature coefficients (−0.28 %/°C bifacial, −0.42 %/°C
> monofacial) and the Faiman temperature model enter only the
> irradiance-to-gain conversion, which is the rejected chain (P2).
> They play no role in the Qrear derivation: Eq. 4 uses modelled and
> measured irradiance quantities only. The 'irradiance validated /
> conversion not' split is therefore exact, not approximate."

## Non-blocking fixes (all adopted)

- **Inversion numbers in R2.** The R2 reporting bullet now carries
  the record numbers: Jun-19 measured +4.0 pp vs model +8.9 pp;
  Mar-20 measured −11.0 pp vs model −5.4 pp. The permitted phrase
  reads **"+3.6 to +4.9 pp"**, not "~+4–5 pp". (The "~+4–5 pp"
  shorthand is retained only inside the sentence "the gain conversion
  fails by +3.6 to +4.9 pp of systematic over-prediction", nowhere
  else.)
- **Fig 5 sizings.** The reviewer stated "+5 K is not confirmed". This
  is incorrect on the record: `repro/gain_gap_diagnostic.json`
  contains `gain_with_t_bi_plus_5K_pct` for all 10 months, and
  `repro/pike_validation.md` tabulates it. The +5 K sizing closes
  1.04–1.90 pp per month (Jun-19 32.86→30.96; Aug-19 24.29→22.57;
  Mar-20 20.63→19.59); the +3 K sizing closes 0.63–1.14 pp per month;
  ~+13 K is the extrapolated requirement for the mean +4.45 pp bias.
  Fig 5 may use the +3 K and +5 K sizings (both in the record) and
  must label ~+13 K as an extrapolation, not a computed value.
- **Albedo range source.** "Albedo 0.13–0.83" is the range of the
  monthly albedo column of `repro/pike2021_validation_data.csv`
  (0.13 in May 2020, 0.83 in Mar 2020), digitised from the dashed
  line in Pike Fig. 5 (±0.05). The paper cites this source.
- **Absolute rear irradiance.** The paper states that the absolute
  rear irradiance (kWh/m²/yr) in H3′ inherits the E5 front-POA
  treatment and was not itself validated; H2 validated the Qrear
  share only.

## Residual risks (adopted as mandatory paper statements)

The five residual risks from the A14 review are adopted as statements
the paper must carry, in Discussion or Limitations:

1. **How measured Qrear was obtained.** Measured Qrear is Pike's own
   reported quantity (printed integer labels on Pike Fig. 5 bars,
   ±0.5 pp), derived by Pike from their measurements; modelled Qrear
   is Eq. 4 from modelled irradiance quantities. The paper explains
   why H2 passes while H1 fails: Qrear is an irradiance share, while
   gain passes through the full conversion chain (bifaciality factor,
   temperature, clipping), and the failure sits in that chain — or
   acknowledges the tension explicitly if the explanation is
   incomplete.
2. **Validation strength.** H2 rests on 10 monthly points from one
   site, one tilt (60°) and an uncertain clearance, with coverage
   exactly at the ≥8/10 threshold. That is marginal evidence, not a
   broad validation.
3. **Untested Singapore conditions.** Singapore predictions sit
   outside the validated tilt, latitude, sun geometry and climate,
   and the close-mounted values also sit outside the swept clearance.
   Structural model error there is untested.
4. **Unexplained gain gap.** The gap of +3.6 to +4.9 pp may originate
   partly in Qrear-to-POA effects that monthly Qrear aggregation
   masks, such as rear non-uniformity, mismatch or spectral effects.
   The paper cannot rule out that P1's validity is
   aggregation-dependent.
5. **No energy-yield inference.** Readers must not convert Singapore
   Qrear into gain using BF × Qrear. The paper states explicitly that
   this conversion is exactly the step shown to fail.

## What does NOT change

- Everything in A14 except the items fixed above: the three claims
  (P1/P2/P3), the H1 failure report, the H3′ grid and H5′ sensitivity,
  the withdrawn items (H3, H5 Morris, Singh/Hunutlu as validation
  claims), the figures/tables/citations plan, the deliverable
  filename, the transparency requirement, the stop rules. The daily
  paper cron remains paused.

## What A15 asks the domain review to judge

Whether Fix 1–3 repair the three blocking defects exactly as
specified (clearance wording, extrapolation label, P1 component
list), whether the four non-blocking fixes are correctly applied
(including the +5 K record correction, with values), and whether
gates (a) and (b) still pass. If any defect remains, verdict REVISE
with the specific defect named. If sound, APPROVE.
