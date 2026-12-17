**Verdict: REJECT**

The pre-registration does not pass either gate in its current form. The proposed clearance dependence is based on incorrect geometry, and the claimed validation consists of one weak measured comparison plus one model-dependent inferred comparison. Drafting from this design would produce conclusions that the method cannot support.

**1. The two gates**

**Gate (a), genuinely new finding or method: FAIL.**

- Rear-side ground view factors and clearance-dependent bifacial irradiance models are established topics. A simpler analytic approximation can still be publishable, but only if it is mathematically valid and shown to add something beyond existing view-factor formulations.
- Correcting the use of `(1-cos θ)/2` to `(1+cos θ)/2` is elementary surface-orientation geometry. Unless the paper documents that this error exists in published methods, rather than only in the authors' Stage 2 work, correcting it is not a research contribution.
- The proposed model does not currently generate a physically valid clearance dependence. Consequently, the claimed method contribution has not been established.
- “Computable by hand without ray tracing” is a convenience, not novelty by itself. It needs a demonstrably new approximation, error bound, or validated domain of applicability.

**Gate (b), validation against published measured data: FAIL as designed.**

- Singh provides one approximate, text-stated measured gain, with unreported bifaciality and apparently no time-resolved data available here. It is evidence, but weak validation.
- Hunutlu does not provide a measured bifacial-versus-measured-monofacial gain. The 13.6% figure divides measured bifacial production by a simulated monofacial baseline. That is a model-dependent inferred quantity, not a measured validation target.
- The 10.3% Hunutlu result is itself simulated. The interval 10.3–13.6% is not an uncertainty interval around a measurement. Treating it as an acceptance interval is invalid.
- Hunutlu clearance is not reported and is proposed as an assumed 0.5–1.0 m range. Unknown geometry cannot independently validate a clearance model.
- Two heterogeneous points do not justify RMSE or MAE. With effectively one measured comparison, those statistics would be decorative and potentially misleading.
- Tonita and Grommes error figures are not directly comparable unless the same output, temporal resolution, filtering, and normalization are used.

**2. Hypothesis assessment**

| Hypothesis | Testable as stated? | Assessment |
|---|---:|---|
| H1 | No | The bifaciality range makes the criterion ambiguous. Does the full prediction band need to lie within 7–13%, its midpoint, or merely one selected BF value? An overlap test allows success through an unknown fitted parameter. The model also must use weather and dates matching Singh, not an annual Singapore TMY. |
| H2 | No | The target is not measured gain, clearance is assumed, BF may be unknown, and the acceptance interval mixes a simulation with a simulation-normalized measurement. This is not an independent validation test. |
| H3 | Partly | It is a model-output claim, not empirical validation. It lacks a fixed BF domain, module dimensions, climate/irradiance definition, sampling or optimization procedure, and treatment of the discontinuity at zero clearance. It is also unlikely to survive a physically correct treatment for all stated conditions. |
| H4 | Partly | The view-factor ratio is directly testable, but the wording overclaims. The factor of about 130 applies to the two geometric view factors, not necessarily to total rear irradiance once albedo, diffuse sky, shading, and beam components are included. It is known geometry, not validation of the proposed model. |
| H5 | No | “Sensitivity” is undefined. OAT changes in centimetres, albedo units, and BF units are not directly rankable. The baseline, perturbation sizes, response metric, and aggregation over the domain are unspecified. The ranking may also reverse with clearance because the response should saturate. |

For H1, a defensible criterion would require independently fixed parameter distributions and a predeclared rule such as: “The measured value must lie within the model’s 95% predictive interval, and the absolute error of the central estimate must be ≤3 percentage points.” Even that would remain weak with only one datum.

For H5, use normalized elasticities, variance-based sensitivity indices, or explicitly defined full-range effects. Do not rank arbitrary OAT perturbations with different units.

**3. Fatal problems in the 2D model**

The proposed limit checks contradict one another:

- The stated elevated limit gives  
  `F_ground,rear = (1+cos θ)/2`.  
  At `θ=0`, this equals `1`, not `0.5`.
- The proposed `θ=0` check says rear and front ground view factors are both `0.5`. For a horizontal module, the upward-facing front sees ground factor zero and the downward-facing rear sees ground factor one, assuming unobstructed hemispheres.
- The `h→0` check says the rear ground view factor tends to zero, while the `θ=0` check says it is 0.5. At the joint limit these cannot both hold.
- For a zero-thickness isolated panel above an infinite planar roof, translating the panel vertically does not change the view factor from a surface element to the infinite ground plane. The ground occupies the same directional lower hemisphere at every positive height.
- A flat panel does not geometrically block the ground directly beneath itself from its own rear surface. Rays leaving a planar rear surface do not cross the same zero-thickness plane again. “Self-blocking” therefore cannot create the proposed clearance curve.

Real clearance dependence arises mainly through factors omitted here:

- Spatial variation in roof irradiance caused by module and row shading.
- Sky view and direct-beam availability at each roof location.
- Row pitch and adjacent-row masking.
- Roof edges, parapets, supports, and finite geometry.
- Nonuniform rear irradiance and electrical mismatch.
- Anisotropic diffuse irradiance.
- Ground-reflected multiple scattering.
- Angle-of-incidence and spectral effects.

Using `albedo × GHI` as uniform roof radiance specifically removes the principal mechanism by which clearance affects reflected irradiance. A valid clearance model must first calculate how the roof is illuminated spatially, then integrate reflected radiance over the rear surface.

There is another serious Singapore-specific omission: rear beam irradiance cannot simply be neglected for a south-facing module near the equator. Singapore’s solar position moves north of the site for part of the year. A 10° south-facing module can receive direct irradiance on its north-facing rear under relevant solar positions. A purely south-facing temperate assumption is not valid there.

The 2D approximation is not automatically fatal, but the proposed 2D geometry is. A viable 2D model would need, at minimum, explicit row cross-sections, pitch, module length, roof boundaries, spatially resolved shading and reflection, solar position, and diffuse treatment. Its approximation error should then be benchmarked against an established model such as pvfactors or bifacial_radiance before field validation.

**4. The new-thing claim**

The claim is not presently defensible.

The following are known physics, not new findings:

- Rear and front surfaces have complementary unobstructed sky/ground view factors.
- Rear irradiance increases with albedo and bifaciality.
- Low-clearance mounting can reduce rear irradiance.
- Clearance effects saturate as obstructions become less important.
- A front-surface ground view factor should not be applied to the rear surface.

A defensible contribution could instead be one of these:

1. A newly derived closed-form approximation for a clearly defined finite-row geometry, with a formal or numerical error bound against a validated reference model.
2. A reduced-order model that includes spatial roof shading and predicts rear irradiance within a registered tolerance across a specified parameter domain.
3. A Singapore-specific empirical finding based on measured bifacial and monofacial systems with known BF, geometry, weather, and concurrent operation.

None of those contributions has yet been demonstrated.

**5. Required changes before drafting**

1. Replace the current view-factor derivation. Define the physical geometry unambiguously and derive all limits before computation. The model must not claim height dependence from self-obstruction of an isolated zero-thickness panel over an infinite plane.

2. Model the actual clearance mechanism. Include spatially resolved roof illumination, direct and diffuse shading, solar position, and reflected radiance. Include row pitch or explicitly restrict the method to an isolated module over a finite roof.

3. Add reference-model verification before field validation. Register a grid over `h/L`, tilt, pitch, albedo, latitude, and diffuse fraction, then compare the analytic approximation against pvfactors or bifacial_radiance. Define a quantitative error criterion in rear irradiance or annual gain.

4. Obtain genuine measured validation data. At least one dataset must have concurrent measured bifacial and monofacial output, known clearance, module dimensions, BF, albedo, orientation, measurement period, and weather. Singh may be usable only if those inputs can be recovered. Hunutlu should be labeled a model-dependent case study, not a measured validation point.

5. Match model inputs to measurement periods. Do not compare an annual Singapore TMY prediction with a December or short-period field result. Use the measured dates and contemporaneous irradiance, or restrict the comparison to a quantity that can validly be normalized.

6. Remove the Hunutlu 10.3–13.6% acceptance interval. It is not a measurement uncertainty interval. Keep simulated bifacial/monofacial results as cross-model comparisons only.

7. Resolve unknown BF and clearance independently. Unknown parameters cannot be swept until the prediction overlaps the target. Use manufacturer data, measured values, or preregistered uncertainty distributions with a strict coverage rule.

8. Rewrite H3 with complete domains: BF, `h/L` rather than centimetres alone, module dimensions, irradiance dataset, numerical resolution, and exact “for all” verification procedure.

9. Rewrite H4 as a geometric identity. State that the view-factor ratio is about 130 at 10°, while the rear-irradiance ratio is separately calculated. Do not present correction of an internal Stage 2 mistake as publication novelty.

10. Replace H5 with a defined sensitivity analysis. Use normalized derivatives or Sobol/Morris indices, specify parameter distributions and baseline, and allow sensitivity ranking to vary across clearance regimes.

11. Drop RMSE and MAE unless substantially more independent validation cases are added. With one or two heterogeneous values, report signed and absolute errors per case.

12. Do not compare the resulting percentage-point gain errors directly with published sub-hourly irradiance RMSE or annual-yield deviations. Align metrics and temporal scales first.

The project could be reconsidered after the geometry is rebuilt and a genuine measured mono/bifacial validation dataset is secured. Under the current registration, proceeding to computation would test an internally inconsistent model against insufficient and partly simulated targets.