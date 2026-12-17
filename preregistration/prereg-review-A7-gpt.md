REVISE

**Remaining defect — H1 horizon-brightening normalization.** The stated segment weights do not sum to the stated normalization. For the lowest six 1° segments, the weights sum to  
\(0.5(1-\cos 6^\circ)\approx0.00274\), while the denominator is 0.052264. Thus, as written, those segments allocate only about **5.25% of F2DHI**, not the full horizon-diffuse component. This conflicts with H1’s claim of exact agreement with bifacialvf and leaves the horizon contribution’s angular allocation unverified. Correct the weighting/normalization from the source and register an identity check that the horizon-segment sum reproduces the corresponding bifacialvf horizon term.

The other points pass:

- **H1 otherwise:** It distinguishes isotropic sky, horizon brightening, beam/circumsolar, and ground contributions; specifies shared Perez calls and segment bounds; and adds relevant identity checks. The horizon inconsistency prevents approving the full sky specification.
- **H2:** The absolute-value numerator closes the one-sided E5 defect. The criterion now constrains changes in either direction to **<2%** of monthly integrated total front POA.
- **Gate (a), one-new-thing:** Still passes. A7 corrects the specified sky weighting and E5 criterion; it does not introduce a separate modelling change.
- **Gate (b), validation against measured data:** Still passes. H1 and H2 do not change the registered validation data or its role.