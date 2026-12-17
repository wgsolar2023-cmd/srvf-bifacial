REVISE

**Defect (2) remains: the sky-diffuse AOI weighting is not specified as Perez-angularly weighted.** G1 correctly withdraws the view-factor-weighted mean and defines 1° segments, but says each segment’s sky irradiance is “DHI × sky view fraction in segment.” A geometric sky view fraction does not, by itself, allocate angularly nonuniform Perez diffuse radiance among segments. Thus the claimed segment-by-segment equivalence to bifacialvf is not yet demonstrated. Specify how Perez radiance is integrated or weighted within each segment, separately from the ground contribution, and ensure the same angular distribution is used in both models. The all-ones identity check verifies re-partitioning, not equivalence of the AOI-corrected sky term.

**Defect (3) appears resolved.** T1 supplies geometries and a 0.25 m tolerance; T2 gives executable bounds and locations; T3 adds closure and reciprocity with a <1% deviation limit; T4 replaces the loose plausibility bound with a per-hour component-sum identity and 0.1% tolerance; and T5 makes the \(h\to0\) beam test bounded and pass/fail. These are materially more complete component tests.

**Defect (7) is only partly resolved.** G5 now defines the monthly integration and denominator, and its component-balance identity would catch a zero or severely underestimated ground component. But the stated criterion is still one-sided:
\[
(\text{E5 monthly ground POA} - \text{old-treatment monthly ground POA})/
\text{monthly total front POA} < 2\%.
\]
A large negative change passes. If the intended check is that the *magnitude* of the change is below 2%, use the absolute value of the numerator (or otherwise state and justify a directional criterion).

**Gates:** Gate (a), one-new-thing, still passes on the information provided: G1–G5 are modelling and validation clarifications, not additional claimed research contributions. Gate (b), validation against measured data, also still passes with the G6/A5 limitation: Pike remains the measured-data validation, claims stay within what Pike supports, and H1/H2 are not presented as independent corroborations where H2 is derived from H1’s inputs.