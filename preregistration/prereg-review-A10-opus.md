**REVISE**

**K1 — partly fixed**

(i) **Corrected rectangle: fixed.** With n_front = (−sin θ, 0, cos θ), the plane z = h + x·tan θ has unit normal (−tan θ, 0, 1)/sec θ = (−sin θ, 0, cos θ). The rectangle with upper edge at x = +L·cos θ is therefore the true south-facing panel. It is consistent with n_rear, the rear-beam formula and pvlib azimuth 180°. The orthogonality check (n_rear · slope = 0.0000 vs −0.866) confirms it.

(ii) **Attribution of the +5.34%: correct in mechanism, one numeric inconsistency unresolved.**
- Sky + beam is identical (34,284.4 both), which excludes AOI and normal effects.
- The rear ground-reflected part is 26,499.5 vs 23,416.9 Wh/m², which is +13.16%. This matches the ground-unit sum change (+13.17%), so the whole delta is ground-reflected. That is consistent with under-shading.
- At June noon at 64.8°N (elevation ≈ 48.6°), the mirrored north-facing plane is about 11° from edge-on to the beam, so a thin shadow is expected.
- However, the reported x-ranges do not fit one sun vector and one module length. The lower edge gives k ≈ 0.886 (0.62/0.70). The mirrored range [0.62, 0.88] then implies L ≈ 0.97 m, while the corrected range [0.62, 2.62] implies L ≈ 1.58 m.
- At L ≈ 1 m the analytic corrected far edge is ≈ 1.88 m, not 2.62 m.
- The cell-count ratio (143/32 = 4.5) matches the analytic width ratio (≈ 4.75), not the range ratio (≈ 7.7). The 2.62 is therefore probably a coarse stretched-grid cell edge, but this is not shown.
- Grid convergence has only been demonstrated shadow-OFF (D0b). So "not grid" is asserted rather than demonstrated for the shadow-ON case.

(iii) **Re-run requirement: partly complete.**
- The listed items (D0b, Part B, F4, E5, Pike, Singapore) are correct.
- Part A's exemption is justified, because front POA comes from pvlib at azimuth 180° and does not use the rectangle.
- However, the list does not name H3, H5/Morris, Diagnostic D1, the Singh consistency check or the Hunutlu case study. All of these consume SRVF rear output. "Singapore application" does not unambiguously cover all of them.
- No new regression test is registered, even though "unit tests (A3 D1)" are frozen. This is the class of check that failed four reviews.

**Gate (a): PASS.** The single new claim remains the SRVF model with H1/H2/H3/H5 unchanged. A10 corrects an implementation inconsistency so the model matches its own registered normals; it does not add or alter a claim.

**Gate (b): PASS (conditional).**
- Pike data, masks, BF 0.94, coefficients, predictive intervals and stop rules are unchanged.
- The fix direction is dictated by the registered normals and front azimuth, not by any validation target.
- The condition: the paper must state that no Pike H1/H2 comparison was computed or viewed under the mirrored geometry. The E5 stop implies this but it must be declared.

**4. Blocking defects**

1. **Re-run list incomplete.** It must explicitly enumerate H3, H5 (Morris μ* rankings), Diagnostic D1, the Singh consistency check and the Hunutlu case study as corrected-geometry-only. It must also state that no mirrored-geometry number appears in any results table.
2. **No permanent regression tests.** Add as pre-registered unit tests:
   - |n · e| < 1e-9 for both in-plane edge vectors at all tilts.
   - The upper edge lies on the side opposite the front-normal horizontal component.
   - An analytic shadow-footprint test (2D projection of the rectangle along the sun vector, at least 3 sun positions including off-meridian) against the gridded shadow mask, within one local cell width.
3. **Shadow range unreconciled.** The corrected noon shadow range must be reconciled with the analytic projection (state L, sun elevation/azimuth at the "noon" timestep, and cell edges). A shadow-ON grid-convergence check of the June rear sum must also be added, for example a doubled stretched grid with |Δ| ≤ 0.5%, matching the D0b tolerance. Without it, part of the +5.34% / −5.07% could be shadow-edge discretization rather than geometry.

These are documentation and test additions; none changes a hypothesis or tolerance.

**5. Residual risks the paper must state**

- **Late discovery.** The geometry error survived A1–A9 and four domain reviews, because row-sum and shadow-OFF uniform-ground benchmarks are blind to mirror symmetry. Part B agreement (shadow-OFF) therefore does not validate shadow geometry.
- **E5 and A11 evidence.** The E5 failure (Mar–Jun, 2.6–8.0%) and any A11 re-registration informed by it were computed under the mirrored geometry. A11 thresholds must be justified independently of those numbers, and E5 must be re-evaluated under the corrected geometry.
- **Effect size.** The correction lowers June rear irradiance by ~5% (~1 pp Qrear, 1–1.5 pp gain). That is a third to half of the |bias| ≤ 2 pp budget, so H1/H2 outcomes may be sensitive to remaining shadow-edge discretization on the stretched grid.
- **Seasonal dependence.** The impact will vary by month and latitude, being largest at low sun elevations near the module tilt. Singapore (high sun, low tilt) may be much less affected, and the paper should report the corrected-vs-mirrored delta for both sites.
- **Transparency.** The paper must disclose that A1's registered text contained the mirrored rectangle verbatim, together with the A10 numbers (+5.34% rear, +13.17% ground, 32 vs 143 shadow cells).