APPROVE

1. **Stretched-grid replacement is a justified numerical correction, not gate tuning.** The diagnosis is sufficiently isolated: sky agrees at **+0.00%**, beam identity at **0.000%**, ground identity with AOI=1 at **0.000%**, and segment partition to **3.3×10⁻¹⁶**. The remaining discrepancy tracks the production-grid row-sum loss, increasing from **−0.69% at 10°** and **−2.53% at 30°** to **−5.26%, −6.72%, and −8.29% at 60°** as height increases. Its disappearance on the independent ±3200 m control (**−0.00% to −0.06%**) is compelling evidence of far-ground truncation.

   The fix is governed by a physical/geometric conservation check—row sums within **0.5%**—rather than by agreement with the ±5% D0 gate or measured validation targets. Retaining the full D0b re-run and stopping again if any of the **18 cells** exceeds **±5%** is correct. The predicted **−0.05% to −0.19%** result remains explicitly non-dispositive.

2. **The `GTIbackBroadBand` correction is accurate, and Part B survives.** The amendment correctly distinguishes the Marion–Perez rear-plane broadband quantity (`gtiAllpc`) from the segment-level AOI-corrected `No_*_RowBackGTI` outputs. Thus the original **0/54** result did not benchmark the intended bifacialvf segment/AOI rear model and cannot establish rowType invariance. The reported low-level difference—**137.52 W/m² single versus 126.88 W/m² interior**, and **63,933 versus 57,238 Wh/m²** at the reference cell—properly voids that evidence.

   Part B remains valid because its comparator is the low-level **`rowType="single"`** call, where the PV/front-reflection loop is not executed. The zero front-reflected contribution therefore follows from the registered configuration and code path, not from the invalid 0/54 observation. The required disclosure in Methods and limitations is appropriate.

3. **The A6 G1(i) restatement is technically correct.** After A7 introduced Perez isotropic, horizon, beam, and circumsolar terms, an AOI=1 segment sum is not expected to equal an isotropic-DHI SRVF rear quantity. The observed differences of **+1.49%, +4.25%, and +1.55%** are therefore model-definition differences, not failed conservation. The appropriate full-rear comparison is against a Perez rear assembled from identical components, while the operative implementation checks are the exact sky telescoping, **0.000%** beam identity, **0.000%** AOI=1 ground identity, and **3.3×10⁻¹⁶** ground partition closure.

4. **The gates still pass.**
   - **One-new-thing:** passes. A9 repairs numerical support and corrects benchmark/identity descriptions; it does not add a second scientific mechanism or alter the registered research claim.
   - **Validation against measured data:** passes. Pike measured-data validation, masks, coefficients, predictive intervals, and stop rules remain intact. Neither the stretched-grid choice nor its acceptance criterion uses Pike target outcomes.

**Residual risks to carry**
- Row-sum closure is necessary but does not alone prove convergence of the spatially weighted/AOI-weighted integral. Preserve the D0b result and, preferably, a domain/refinement sensitivity around the ±3200 m grid.
- The stretched grid must replace truncation through explicit integration; no separate post hoc ground-component rescaling should be applied unless independently registered.
- Lock and report **bifacialvf 0.2.0** and the exact output-column provenance.
- Continue the registered review of `pvBackSH=1.0` behavior for Pike’s 60° morning/evening conditions.
- Retain and document the `tan(0)` warning and finite-value/component checks.