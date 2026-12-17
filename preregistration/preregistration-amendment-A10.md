# Stage 3 expert test — Amendment A10 to the pre-registration

## Status

Amendment A10 is a **delta** to A1+A2+A3+A4+A5+A6+A7+A8+A9. It is triggered
by a finding of the A9 computation run (`repro/mirror_diagnostic.md`,
2026-12-10): the registered SRVF geometry is internally inconsistent — the
module rectangle is the mirror image of a south-facing panel, and it
overestimates June rear irradiance by +5.34%. The finding was made while
writing the F4/T1 shadow test; the pipeline correctly did not fix it
unilaterally (a model change that moves a gate outcome needs an amendment).
Everything in A1–A9 not changed here stands. No drafting has been done. A10
must pass a domain review before any further computation or drafting begins.
A11 (E5 check re-registration) is a separate amendment, reviewed
independently; the computation re-run after A10/A11 approval re-runs D0b,
Part B, F4, E5, Pike validation and the Singapore application under the
corrected geometry.

## K1 — Mirror-geometry fix (the inconsistency, quantified)

- **Evidence (`repro/mirror_diagnostic.md`):** `SRVFGeometry` builds module
  rectangles with the upper edge at x = −L·cos θ (plane z = h − x·tan θ),
  while its normals are n_front = (−sin θ, 0, cos θ) (south-up) and
  n_rear = (sin θ, 0, −cos θ) (north-down) — the normals of a true
  south-facing panel, whose plane is z = h + x·tan θ with the upper edge at
  x = +L·cos θ. The normals are **not perpendicular to the rectangle**:
  n_rear · slope direction = **−0.866 at 60°** (should be 0; corrected
  geometry: 0.0000). Equivalently, the rectangle as built is a north-facing
  panel (geometric normal (sin θ, 0, cos θ), north-up), while n_front/n_rear,
  the rear-beam formula, and the pvlib front POA (surface azimuth 180°) all
  describe a south-facing panel. A1 registered the mirrored rectangle
  verbatim ("upper edge at (x = −L·cos θ, z = h + L·sin θ)").
- **Quantified impact (June 2019, Fairbanks, 3D row, h = 0.70 m, tilt 60°,
  albedo 0.21, shadow ON, stretched grid):** monthly rear sum 60,783.9
  (registered) vs 57,701.3 Wh/m² (corrected) = **+5.34%**; monthly
  ground-unit sum 126,188.1 vs 111,508.8 = +13.17%; sky + beam sum
  34,284.4 vs 34,284.4 = 0.00%; noon shadow cells 32 vs 143; noon shadow
  x-range [0.62, 0.88] vs [0.62, 2.62] m. Mechanism: the mirrored panel
  leans toward the sun at noon, so its shadow is a thin strip instead of
  the true wide shadow; the ground the rear sees is under-shaded, so the
  ground-reflected rear irradiance is overestimated. Roughly +1 pp on
  Qrear and +1–1.5 pp on gain — material against the H1/H2 tolerances
  (RMSE ≤ 3 pp, |bias| ≤ 2 pp).
- **Why it was not caught:** W row sums are identical (0.7499 vs 0.7493 —
  both normals have the same angle to the vertical), so no row-sum check
  can catch it; the harmonized benchmark runs shadow-OFF with a uniform
  ground field, where only row sums matter; four domain reviews (A1–A3)
  plus A4–A9 did not catch it.
- **Change:** the rectangle upper edge moves to x = +L·cos θ (plane
  z = h + x·tan θ), slope points likewise; the normals are unchanged (they
  were already the true south-facing normals). No other model change.
- **Re-run requirement:** after the fix, D0b, Part B, F4 and E5 are
  re-run under the corrected geometry and must pass again; Pike validation
  and the Singapore application are run only under the corrected geometry.
  No result computed under the mirrored geometry is carried forward as a
  passing verdict (the D0b 18/18, Part B 54/54 and F4 5/5 under A9 stand
  only as evidence the machinery works). Part A is retained without
  re-run: SRVF front POA is computed by pvlib with surface azimuth 180°
  and does not use the rectangle, so it is invariant to this fix.

## What does NOT change (from A9)

- H1, H2, H3, H5 and Diagnostic D1 (wording, tolerances, domains); dense h
  grid {0.40…1.00} m; predictive interval construction; unit tests (A3 D1);
  validation data, day masks, temperature coefficients; Morris specification
  (A2 C6); Singh consistency check; Hunutlu case-study status; figures/tables
  plan; citation target (≥25, target 30–40); deliverable filename;
  reproducibility package; stop rules (D0c, Part A/B fail → stop; E5 fail →
  stop; H1/H2 fail at all h → stop with failure report; no parameter ever
  tuned to the validation targets); transparency requirement (report the
  0/54 benchmark, the evidence, and the A4–A10 changes, with numbers).
  The E5 check itself is addressed by the separate amendment A11.

## What A10 asks the domain review to judge

Whether K1 fixes the geometry honestly: (1) the corrected rectangle
(upper edge x = +L·cos θ) is the true south-facing panel consistent with
the registered normals, front POA azimuth and rear-beam formula; (2) the
quantified +5.34% June overestimate is correctly attributed to the mirror
(under-shading, not AOI or grid); (3) the re-run requirement is complete
(no mirrored-geometry verdict carried forward); and whether gates (a) and
(b) still pass. If any defect remains, verdict REVISE with the specific
defect named. If sound, APPROVE.
