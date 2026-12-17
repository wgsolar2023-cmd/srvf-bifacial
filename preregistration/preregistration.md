# Stage 3 expert test — pre-registration

## Topic

**Bifacial gain on Singapore rooftops: a clearance-parameterized analytic bound validated against tropical and temperate field measurements.**

Queue topic #2 ("Bifacial gain and albedo effects in Singapore"), reframed. Marked used in `files/papers/topics.md` on 2026-12-10.

## Why this topic passes the two gates (and the queue alternatives do not)

- Gate (a) — one new thing: a **clearance-parameterized analytic bound** for rooftop bifacial gain. Stage 2 found that the standard first-order rear-irradiance formula uses the FRONT surface's ground view factor (1−cos θ)/2 for the rear, which is physically wrong, and derived two bounds (close-mounted 0.09–0.29%, elevated 12–36% at tilt 10°) without clearance as a continuous parameter. This paper turns that into a method: a transparent 2D view-factor model that gives predicted bifacial gain as a continuous function of mounting clearance, tilt and albedo, computable by hand without ray tracing, plus a documented correction of the front-factor error and its magnitude. That is a method contribution, not a restatement of known physics.
- Gate (b) — validation against published measured data: Singh et al. 2012 (Singapore NUS rooftop, bifacial vs monofacial same technology, 100 cm clearance, albedo ~0.18, ~10% measured gain at 10° tilt, text-stated) and Hunutlu et al. 2026 (13.18 MWp plant, Turkey, 12 months measured, simulated bifacial gain 10.3% at 21° / 9.5% at 25°, measured-implied gain 13.6% at 21° with a simulated monofacial baseline). Two independent measured datasets, two climates, two mounting regimes.
- Queue alternatives assessed and rejected: PVsyst/pvlib sensitivity for Singapore (queue #8) is Stage 2 plus Saber 2014 measured data — the sensitivity finding is already known, so gate (a) fails. Residential storage sizing (queue #3) would need Figgener 2024's 146 GB Zenodo dataset — not downloadable, so gate (b) fails. Soiling, PID/LeTID, sodium-ion, floating PV, warranty, structural, tariffs are review topics with no measured-validation path available to us — gate (b) fails. Bifacial is the only queue topic that passes both gates.

## Research question

Can a transparent analytic bound predict measured rooftop bifacial gain from mounting clearance alone, without a ray-tracing simulation — and where does it fail?

## Hypotheses (quantitative pass criteria, registered before any computation)

- **H1:** The clearance-parameterized model predicts Singh et al.'s measured 10° bifacial gain (~10%, clearance 100 cm, albedo 0.18, south-facing, Singapore) within ±3 percentage points, using the module bifaciality factor as a range 0.70–0.90 (Singh does not report it).
- **H2:** The same model predicts Hunutlu et al.'s measured-implied annual bifacial gain at 21° (10.3% simulated / 13.6% measured-implied, albedo 0.40, ground-mount, clearance taken as 0.5–1.0 m range) within the 10.3–13.6% interval, i.e. the prediction falls inside the measured-implied range.
- **H3:** Close-mounted (clearance ≤10 cm) predicted gain is <1% for all tilts 0–30° and albedos ≤0.5. This is a model prediction, not a directly measured claim; it is reported as such, with H1/H2 as its validation basis.
- **H4:** Using the front view factor (1−cos θ)/2 for the rear surface underestimates rear irradiance by more than a factor of 10 at tilt 10° relative to the correct unobstructed rear view factor (1+cos θ)/2. Verifiable by direct computation; the ratio is (1+cos 10°)/(1−cos 10°) ≈ 130 before the diffuse term.
- **H5:** Predicted gain is more sensitive to clearance than to albedo or bifaciality factor over the tested ranges (clearance 0–150 cm, albedo 0.1–0.5, bifaciality 0.65–0.95). Sensitivity ranking by one-at-a-time perturbation at tilt 10°.

## Methods (registered)

### Data sources (all published, all opened or to be opened before citing)
- Singh, Walsh & Aberle 2012, EU PVSEC, pp. 3263–3266 (no DOI). Singapore NUS rooftop field test, Dec 2011, south-facing, 100 cm clearance, 10 s sampling, roof weighted albedo ~0.18. Full text read via ResearchGate upload. Measured gain ~10% at 10° (text-stated). Vertical E-W PRhor ~20% lower (absolute) than 10° south. Data period weeks/months only — stated limitation.
- Hunutlu, Eke & Tezcan 2026, Sustainability 18(16):8549, DOI 10.3390/su18168549 (OA). 13.18 MWp, Kırşehir, Turkey (1750 kWh/m²/yr), 580 Wp modules, 22.50% efficiency, albedo 0.40 (calcite), 12 months measured (Apr 2025–Mar 2026), 35 inverters + 3 met stations. Annual: simulated 21° bifacial 22,816,114 kWh; simulated 21° monofacial 20,684,179 kWh; simulated 25° bifacial 22,771,738 kWh; simulated 25° monofacial 20,829,158 kWh; adjusted measured bifacial 23,499,604 kWh; monthly MAE 4.93%, RMSE 6.28%, MBE −2.91%. No no-calcite bifacial control group — cannot isolate the calcite contribution; stated limitation. Monofacial baseline is simulated, not measured — stated limitation for H2.
- Tonita et al. 2025, IEEE J. Photovoltaics 15(4), DOI 10.1109/JPHOTOV.2025.3561395 (OA). Vertical bifacial model validation, 5 models, Golden CO + Fairbanks AK. Sub-hourly RMSE 11–28% (4–13% after filtering). Literature benchmark for what "good" bifacial modelling accuracy looks like.
- Grommes et al. 2023, EPJ Photovoltaics 14:11, DOI 10.1051/epjpv/2023003 (OA). Ray tracing + view factor, USA Golden + Germany. Mode 1 total-yield deviation 4.4% (USA). Literature benchmark; also the reference for "ray tracing is the correct treatment" (our bounds are the cheap analytic alternative).
- Oliveira et al. 2026, Prog. Photovoltaics 34:84–103, DOI 10.1002/pip.3892 (preprint read). Bifacial thermal-model validation, Brazil, 4 albedo surfaces 0.26–0.52, full year. Supports the albedo input range and the thermal-model caveat.
- Stage 2 repro package (PVGIS-ERA5 TMY for Singapore 1.35°N, 103.82°E; compute.py; bifacial_bounds.py/json) — reused for the front-side yield and the two bound endpoints. The Singapore climate input is the TMY; the validation data are the two field datasets above, not the TMY.

### Model: clearance-parameterized rear irradiance (2D view-factor integration)
- Geometry: a tilted panel as a 2D line segment of slope length L (≈1.7 m for a standard module), lower edge at vertical clearance h above the roof, tilt θ from horizontal, south-facing. Rear surface discretized into strips; for each strip, the ground visible from the rear is the ground beyond the panel's own footprint (the panel blocks the ground directly beneath it); the sky visible from the rear is the remainder of the hemisphere. View factors computed by angular integration (F = (sin β2 − sin β1)/2 in 2D), integrated over the rear surface.
- Rear irradiance: G_rear = albedo × GHI × F_ground_rear(h, θ) + DHI × F_sky_rear(h, θ), with F_sky_rear = 1 − F_ground_rear (rear sees ground + sky only, mounting structure neglected — stated). Beam on the rear neglected for south-facing tilts (stated).
- Effective irradiance: G_eff = G_front + BF × G_rear, BF = bifaciality factor. Yield via the Stage 2 linear temperature model (NOCT 44 °C, single 14% loss factor) driven by the Singapore TMY, so the front-side treatment is identical to Stage 2 and the only new piece is the rear model.
- Limit checks (unit tests in code, must pass before any result is used): h → ∞ gives F_ground_rear → (1+cos θ)/2 (unobstructed, reproduces the Stage 2 upper bound); h → 0 gives F_ground_rear → 0 (rear touches roof); θ = 0 gives F_ground_rear = F_front_ground = 0.5 by symmetry; the v4 lower-bound formula is reproduced as the close-mounted limit.
- Prediction: bifacial gain = (yield_bifacial − yield_monofacial) / yield_monofacial, computed at Singh geometry (h = 100 cm, θ = 10°/30°/45°, albedo 0.18, BF 0.70–0.90) and Hunutlu geometry (h = 0.5–1.0 m range, θ = 21°/25°, albedo 0.40, BF for the Talesun module as reported or 0.70–0.90 range if unreported).

### Validation design
- Predicted vs measured gain scatter with y = x line and error bars; RMSE and MAE over the measured points (Singh 10° text value ±2 pp reading precision; Hunutlu 21° measured-implied 13.6% with the simulated-baseline caveat; Hunutlu 25° simulated gain 9.5% shown as a cross-model check, not a validation point). n is small (2 measured points) — stated plainly as the top limitation; the framework is presented as validated at two geometries, not statistically established.
- Literature benchmark: Tonita 2025 and Grommes 2023 published errors reported alongside our errors for scale.

### Uncertainty
- Sensitivity: one-at-a-time perturbation of clearance (±20 cm), albedo (±0.05), bifaciality factor (0.65–0.95), and the Singh reading precision (±2 pp). Report predicted gain as a band, not a point.
- The front-side yield uncertainty (±62 kWh/kWp from Stage 2) cancels in the gain ratio to first order (same front side for mono and bifacial) — stated with the caveat that temperature-model differences between mono and bifacial (rear heating) are neglected.

### Figures (≥4) and tables (≥2)
- Fig 1: validation scatter, predicted vs measured gain, y = x, error bars.
- Fig 2: predicted gain vs clearance (0–150 cm) at tilts 10°/21°/30°, albedo 0.18 and 0.40 — the framework's main figure.
- Fig 3: rear ground view factor vs clearance, with the two limit lines (h→0, h→∞).
- Fig 4: sensitivity tornado for predicted gain at Singh geometry.
- Fig 5 (optional): gain vs tilt at fixed clearances, with Singh's three tilt points marked.
- Table 1: parameter/method table (model parameters, datasets, instrument precision as reported).
- Table 2: validation results (predicted vs measured gain per point, RMSE/MAE).
- Table 3: literature benchmark (Tonita/Grommes published errors vs ours).
- Table 4: hypothesis verdicts.

### Citations
- ≥25 (target 30–40). Base: Stage 1 pool (Singh, Hunutlu, Tonita, Grommes, Oliveira, Sun 2018, D2/D3/D9/D10 methods exemplars, Veldhuis 2015, Saber 2014) plus targeted new reads (Sng et al. 2019 Glasgow eprints PDF; the Kerala PVsyst bifacial study if verifiable; bifacial_radiance/pvfactors primary references via Tonita/Grommes). Every citation verified (author/title/venue/year/DOI). No aggregator sites, no vendor pages as evidence, no second-hand citations.

## What would falsify the framework
- If the predicted gain at Singh geometry (100 cm, 10°, albedo 0.18) falls outside 7–13% (measured ~10% ±3 pp), H1 fails and the framework as stated is rejected; the paper reports the failure and the likely cause (e.g. view-factor geometry wrong, bifaciality range wrong) instead of re-tuning the model to fit.
- If the predicted gain at Hunutlu geometry falls outside 10.3–13.6%, H2 fails; same treatment.

## Deliverable
- English full version: `files/papers/2026-12-10-bifacial-clearance-bounds-singapore-expert-test-en.md`, header TRAINING / EXPERT TEST, DRAFT, not published, not peer reviewed. Chinese version only after the English passes.
- Repro package: `hidden_files/papers/2026-12-10-bifacial-expert-test/repro/` (code, data, results) + `figs/`.
