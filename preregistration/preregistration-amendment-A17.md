# Stage 3 expert test — Amendment A17 to the pre-registration

## Status

Amendment A17 is a **delta** to A1–A16. It corrects two time-alignment
defects that an independent recomputation commissioned by the author
(2026-12-11, review tool: Claude Opus 5.5 (Anthropic)) found and
that this agent verified by re-running: the Fairbanks weather timezone and
the Singapore PVGIS irradiance time offset. No acceptance criterion is
changed. No hypothesis is changed. The validation is re-run under the
corrected code and all affected numbers are updated. Written 2026-12-11,
after the Stage 3 expert test had passed (A15, 2026-12-10) — this is a
post-validation model correction, recorded as such, not a pre-registered
criterion.

## Defect 1 — Fairbanks weather one hour off

The package CSV is labelled LST, but its 2019-06-01 hourly GHI values match
the NASA POWER UTC series shifted by 10 h (24/24 hours) and not by 9 h
(3/24). NASA POWER's LST is the longitude-rounded zone; longitude −147.7°
gives UTC−10. `srvf.py prepare_weather_nasa_power` used `Etc/GMT+9` (the
Alaska civil zone, UTC−9), so the weather was one hour out of phase with the
solar position. Correction: default `tz='Etc/GMT+10'`, hour-midpoint
convention kept. Verified by re-running the reviewer's `corrected_run`
(all 7 clearances match the recorded values exactly) and by the NASA UTC
series in the recomputation package (`nasa_utc.json`).

Effect (time fix alone): at h = 0.70 m, gain RMSE 4.99 → 4.15 pp, bias
+4.45 → +3.63 pp, coverage 3/10 → 8/10; Qrear RMSE 1.90 → 1.72 pp, bias
+0.86 → +0.45 pp, coverage 8/10 → 9/10. H1 still FAILS, H2 still PASSES.
Seven clearances: gain RMSE 3.41–4.62, bias +2.83 to +4.12.

## Defect 2 — Singapore PVGIS irradiance time offset not applied

The PVGIS file metadata states `irradiance_time_offset: 0.5`, which the code
did not apply, so the Singapore irradiance was half an hour out of phase
with the solar position. Correction: `singapore_qrear.py load_tmy_singapore`
now shifts the Singapore-local index by +30 min. Effect (time fix alone):
main-grid annual Qrear 7.64%–28.40% (v4) → 7.64%–28.35%; close-mounted
tilt-10 h0.10/a0.20 5.63% → 5.59%; H5′ base 10.94% → 10.90%.

## Combined effect (A16 + A17, the adopted new basis)

At h = 0.70 m: gain RMSE 3.90 pp, bias +3.37 pp, coverage 8/10; Qrear RMSE
1.69 pp, bias +0.29 pp, coverage 9/10. Seven clearances: gain RMSE 3.14–4.42,
bias +2.52 to +3.90, coverage 8/10; Qrear RMSE 1.69–1.83, bias −0.36 to +0.70,
coverage 9/10. H1 FAILS, H2 PASSES at every clearance. Split comparison
(both fixes): bifacial +11.1%, monofacial +8.5% (v4 +9.8%/+6.4%; time-only
+11.3%/+8.5%). Singapore main grid (both fixes): 6.84%–27.84%; H5′ base
10.34%. Mesh convergence (both fixes, 10°, 0.10 m, albedo 0.20): standard
grid 4.733% → refined (0.0625 m) 4.722%; rear-to-ground view-factor sum /
theory 1.099 → 1.000. Full old-vs-new table in
`comparison-table-v4-vs-both-fixes.md`.

## Performance note

The re-run also adopted the shadow-computation optimisation from the
reviewer's control run in `pike_model.py` (precompute per-ground-cell mean view-factor weights once,
subtract only shaded cells per hour instead of a full W @ sunlit product per
hour; cache the ground-grid axes). It is mathematically identical and was
verified: the reviewer's control run with this optimisation reproduces the
original `pike_validation.json` byte-identically. It reduces one Precompute
from ~10 min to ~9 s and makes the full re-run practical.
