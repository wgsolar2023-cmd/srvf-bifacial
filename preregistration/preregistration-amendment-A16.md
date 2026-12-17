# Stage 3 expert test — Amendment A16 to the pre-registration

## Status

Amendment A16 is a **delta** to A1–A15. It corrects a defect in the SRVF
model implementation that the Gemini final review (2026-12-11, independent
review of the draft manuscript) identified and that the author
independently confirmed: the ground-sky diffuse factor used the unweighted
solid-angle fraction `1 − Ω/(2π)` to scale horizontal sky-diffuse irradiance,
where the isotropic-sky integral requires the cosine-weighted projected solid
angle `Φ/π`. No acceptance criterion is changed. No hypothesis is changed.
The validation is re-run under the corrected model and all affected numbers
are updated. Written 2026-12-11, after the Stage 3 expert test had passed
(A15, 2026-12-10) and after the draft had been sent for independent review —
this is a post-validation model correction, recorded as such, not a
pre-registered criterion.

## The defect

`SRVFGeometry._build_fsky` (in `srvf.py`) computed, for each ground cell, the
fraction of the sky hemisphere not blocked by the four module rectangles as
`1 − Ω/(2π)`, where Ω is the solid angle subtended by the modules. That is
the unweighted solid-angle fraction. Sky-diffuse irradiance on a horizontal
surface is proportional to the cosine-weighted (projected) solid angle:
the integral of cos θ dΩ over the blocked directions, divided by π, where θ
is measured from the zenith. The two differ when the obstruction is
directional — modules overhead as seen from under-row ground cells block
directions near the zenith, where cos θ is largest, so the unweighted
fraction understates the obstruction and overstates the ground diffuse
irradiance, hence overstates Qrear.

## The correction

`_build_fsky` now computes the cosine-weighted factor by a 4×4 subtriangle
centroid quadrature of (1/π)∫cos θ dΩ over each module rectangle, and keeps
the old value as `f_sky_unweighted` for the record. Verification, all
2026-12-11: quadrature convergence n=2/4/8 gives the W-weighted rear
constant 0.65156/0.65171/0.65176 (n=4 converged to <0.001); an independent
Monte Carlo ray-cast (200,000 directions) confirms the cosine-weighted values;
an independent projected-solid-angle implementation (edge formula, in the
independent reviewer's recomputation package) agrees with the quadrature
implementation to 0.0001 in the W-weighted factor
(0.8580 vs 0.8581) and to 0.0036 max per cell. Effect at h = 0.70 m, tilt 60°:
W-weighted c_fsky_rear 0.6752 → 0.6517 (−3.48%), c_fsky_front 0.2435 → 0.2445
(+0.42%).

## Effect on the validation (re-run, both this correction and A17)

Sky-only (this correction alone, GMT+9 kept): at h = 0.70 m, gain RMSE
4.99 → 4.74 pp, bias +4.45 → +4.19 pp, coverage 3/10 → 4/10; Qrear RMSE
1.90 → 1.84 pp, bias +0.86 → +0.70 pp, coverage 8/10. H1 still FAILS, H2
still PASSES. Full per-clearance numbers in
`comparison-table-v4-vs-both-fixes.md`. The unit-test bands in
`test_srvf.py` / `component_tests.py` were updated for the corrected factor
(beneath-centre at h = 0.2 m: verified new value 0.4948, band [0.55, 0.75] →
[0.45, 0.55]); all 5 component tests still PASS.
