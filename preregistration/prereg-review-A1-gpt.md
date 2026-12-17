REVISE

| Required change | Status | Assessment |
|---|---|---|
| 1. Replace erroneous clearance physics | Partly addressed | Correct mechanism, but the stated \(h\to0\) limit is generally false |
| 2. Define a substantive model contribution | Addressed | SRVF, finite-row geometry, shading, and rear beam form a substantive contribution |
| 3. Benchmark against an established model | Partly addressed | Appropriate reference, but acceptance applies only to one central grid cell |
| 4. Use stronger measured validation data | Addressed | Ten concurrent monthly bifacial/monofacial observations replace weak points |
| 5. Separate validation from consistency checks | Addressed | Pike validates; Singh and Hunutlu are correctly demoted |
| 6. Establish bifaciality and other key inputs | Addressed | BF, albedo, orientation, dimensions, weather, and coefficients are bounded |
| 7. Resolve missing mounting geometry | Partly addressed | Photo estimate is transparent but does not support unconditional validation |
| 8. Make H1-H5 testable | Partly addressed | H4 has no falsifiable criterion; H5 Morris domains are incomplete |
| 9. State novelty and falsification clearly | Addressed | Elementary geometry is disclaimed and model failure rules are explicit |
| 10. Propagate uncertainty and sensitivity | Addressed | Bounding runs, elasticities, and sensitivity variants are registered |
| 11. Define validation statistics and sample limits | Addressed | Metrics, monthly errors, and within-site limitation are specified |
| 12. Register objective pass/fail rules | Partly addressed | H1-H3/H5 are explicit, but benchmark scope and H4 remain incomplete |

Gate (a) FAIL: The contribution is potentially substantive, but its registered physical limits are not all correct and model equivalence is accepted only at the central benchmark case rather than across the claimed domain.

Gate (b) FAIL: The Pike dataset is substantially stronger, but clearance remains unmeasured and H1/H2 can pass at an assumed central value even when their verdict changes over the registered plausible range.

H1: Testable: yes; pass criteria: well-defined, but should require robustness across the registered clearance range for an unconditional validation claim.

H2: Testable: yes; pass criteria: well-defined, with the same clearance qualification as H1.

H3: Testable: yes; pass criteria: well-defined on the stated discrete grid.

H4: Testable: no as a hypothesis; the identity is predetermined and the diagnostic has no registered pass/fail threshold.

H5: Testable: partly; the two inequalities define passage, but Morris parameter ranges, levels, scaling, and treatment of signed or near-zero elasticities are not fully registered.

The \(\theta=0^\circ\) and \(90^\circ\) unobstructed view-factor limits are correct, as is height independence of the infinite-ground view factor. The finite-row 3D integration, module-shadow illumination field, and rear-beam term are physically appropriate mechanisms. The \(h\to\infty\) finite-row shadow contribution vanishing is sound, but \(h\to0\) does not generally force all beam-reflected rear irradiance to zero for a tilted finite module: elevated portions of the module can still view directly illuminated ground, depending on solar direction. Shaded cells also should not automatically receive full DHI because the module obstructs part of their sky view; this matters most at low clearance.

The photograph-based \(h=0.70\) m estimate with a fixed \(0.40\)–\(1.00\) m range is acceptable for conditional exploratory comparison, but it does not fully resolve required change 7 as written. H1/H2 use the uncertain central estimate for formal passage and merely report a conditional result if the verdict changes; unconditional validation should require the criteria to hold across the registered range, or clearance must be established by defensible photogrammetry or site records.

The bifacialvf substitution is acceptable, provided assumptions and outputs are harmonized and the registered tolerance is enforced across the full pitch-10 benchmark grid, not only the central case.

- Clearance is inferred from a photograph and may be confounded by perspective, terrain, and snow depth.
- The shaded-ground treatment neglects module obstruction and anisotropy of diffuse sky irradiance.
- Validation is one site and one instrument chain, using different mono/bifacial module technologies and interpreted temperature coefficients.
- NASA POWER hourly irradiance, residual snow, soiling, mismatch, and nearby-array shading can create correlated monthly errors.
- Truncated ground extent, neglected multiple scattering, and the isolated-row assumption limit transfer to dense or high-albedo arrays.