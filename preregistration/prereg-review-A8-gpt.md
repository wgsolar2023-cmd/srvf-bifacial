APPROVE

A8 resolves the remaining A7 defect.

1. **Segment indexing is correct.** With \(N=iStopIso\),

\[
\sum_{j=0}^{N-1}\tfrac12[\cos(j^\circ)-\cos((j+1)^\circ)]
=\tfrac12[1-\cos(N^\circ)].
\]

For the stated single-row case with `elvUP=0` and registered integer tilts, \(N=\beta\), giving the rear sky view factor \((1-\cos\beta)/2\): 0.00760, 0.06699, 0.25000, and 0.50000 at 10°, 30°, 60°, and 90°. Thus `j=0` is the top of the sky arc, while horizon brightening applies to the last `iHorBright` segments, `j=[iStopIso−iHorBright, iStopIso)`. The reviewer’s calculation,

\[
\tfrac12(1-\cos6^\circ)=0.002739,
\]

is indeed for the **top six segments**, `j=0..5`, and \(0.002739/0.052264\approx5.24\%\).

2. **The denominator and tilt-dependent fractions are correct.**  

\[
0.052264=\tfrac12(\cos84^\circ-\cos90^\circ)
\]

is the full projected weight of the 6° horizon band for a vertical surface. Applying that fixed bifacialvf normalization to the visible horizon-end segments gives:

- 10°: 0.00638 / 0.052264 = **12.2%**
- 30°: 0.02376 / 0.052264 = **45.5%**
- 60°: 0.04389 / 0.052264 = **84.0%**
- 90°: 0.052264 / 0.052264 = **100%**

These are geometric visibility fractions before `SegAOIcor`, not a normalization error.

3. **The registered identity check is adequate.** It explicitly compares SRVF’s horizon-segment sum with bifacialvf’s independently evaluated horizon loop at the three probe cells (10°/30°/60°), using matching `perezComp` output, bounds, `SegAOIcor`, and denominator, with a 0.1% tolerance and stop rule. Reporting the pre-AOI expected fractions makes the disputed normalization directly auditable.

**Gates:**  
- **(a) One-new-thing:** passes. A8 corrects and verifies the already registered H1 implementation; it adds no new scientific hypothesis or modelling degree of freedom.  
- **(b) Validation against measured data:** passes unchanged; the prior validation design remains in force.

**Residual risks to carry:**
- The exact view-factor equality assumes `elvUP=0` and integer-degree tilts consistent with `round`; nonzero obstruction elevations or noninteger tilts inherit bifacialvf’s 1° discretization/rounding behavior.
- The identity check establishes code parity with bifacialvf, not independent physical validity of the Perez horizon-brightening model; measured-data validation remains necessary.
- Implementation must preserve identical angle units, rounding, loop bounds, Perez inputs, and `SegAOIcor` indexing.