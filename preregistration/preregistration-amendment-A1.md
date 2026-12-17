# Stage 3 expert test — Amendment A1 to the pre-registration

## Status

This amendment **supersedes** the original pre-registration
(`preregistration.md`, 2026-12-10) in full. The original design was reviewed by
GPT-5.6 Sol and **REJECTED** (`prereg-review-gpt.md`): the clearance mechanism was
physically wrong (vertical translation of an isolated panel over an infinite plane
does not change the ground view factor), the validation was one weak text-stated
gain plus one model-dependent inferred gain, and H1–H5 were untestable as stated.
Nothing in the original design is carried forward except the topic (bifacial rear
irradiance) and the queue-topic choice. No computation or drafting has been done
under either version; this amendment must pass a second review before any
computation or drafting begins.

## What changed, in one paragraph

The model is rebuilt from the geometry up: a **spatially resolved view-factor
(SRVF) model** in which the clearance dependence lives in the **illumination field
of the ground** (the module's own shadow), not in the view factor. The ground is
discretized, each patch is tested sunlit/shaded by analytic projection of the
module rectangle, reflected radiance is integrated over the rear surface with a
finite-row 3D view factor, rear beam irradiance is included, and the temperature
model uses the two measured module temperature coefficients. Validation is now
against **Pike et al. 2021** — ten monthly points of concurrent measured bifacial
and monofacial output with known bifaciality factor (0.94), known module
dimensions, measured monthly albedo, and matched-period hourly weather
(NASA POWER, cross-checked against the site's own pyranometer). Singh 2012 is
demoted to a consistency check (bifaciality factor unrecoverable, confirmed by
re-reading the full text). Hunutlu 2026 is demoted to a model-dependent case study
(monofacial baseline simulated, clearance unreported). The reference-model
benchmark uses **bifacialvf** (pvfactors 1.5.1 cannot run on Python 3.12 — see
§7). H1–H5 are rewritten with complete domains, defined sensitivity metrics, and
a strict coverage rule.

## Topic (revised)

**A spatially resolved view-factor model for bifacial rear irradiance:
validation against concurrent measured bifacial and monofacial data at 64.8°N
and application to Singapore rooftops.**

Queue topic #2 (bifacial gain and albedo effects in Singapore), reframed. The
validation site is Fairbanks, Alaska (Pike et al. 2021); the application site is
Singapore (Singh 2012 consistency check + clearance-parameterized gain curves).
Marked used in `files/papers/topics.md` on 2026-12-10.

## Gate (a) — the contribution, restated (reviewer required changes 1, 2, 9)

The contribution is **not** the correction of the front-view-factor error (that is
elementary geometry, documented in §6 as an internal Stage 2 error, not claimed
as novelty) and **not** "computable by hand". The contribution is:

1. A **reduced-order SRVF model** that includes spatially resolved ground
   illumination (module self-shading), finite-row 3D view factors, rear beam
   irradiance, and the temperature-coefficient difference between bifacial and
   monofacial modules — benchmarked against bifacialvf (NREL view-factor model)
   on a registered grid within a registered tolerance (§5), and validated
   against ten months of concurrent measured bifacial/monofacial data (§4).
   This is contribution type 2 in the reviewer's list (a reduced-order model
   with spatial shading, predicting rear irradiance within a registered
   tolerance across a specified parameter domain).
2. A **quantified temperature-coefficient confound** in bifacial gain: Pike's
   data show monthly gain ABOVE the rear-irradiance fraction in summer
   (Jun-19: gain 27% vs Qrear 23%) and BELOW it in spring
   (Mar-20: gain 17% vs Qrear 28%). The paper tests whether the model
   reproduces this inversion from the measured temperature coefficients alone
   (bifacial −0.28 %/°C vs monofacial −0.42 %/°C). If it does, the inversion is
   explained without any fitted parameter; if it does not, the model fails H1.
3. A **transferability test**: the same model, validated at 64.8°N, is applied
   to Singapore rooftops (1.35°N) and checked for consistency against Singh
   2012's measured ~10% gain. Transfer across 63° of latitude with no
   re-tuning is a substantive claim; the paper reports the consistency check
   as a check, not as validation.

## Gate (b) — validation data (reviewer required changes 4, 5, 6, 7)

### Primary validation dataset: Pike et al. 2021

Pike, Whitney, Wilber & Stein, "Field Performance of South-Facing and
East-West Facing Bifacial Modules in the Arctic", *Energies* 2021, 14, 1210,
DOI 10.3390/en14041210 (open access). Full text read in full (15 pages,
PDF + rendered page images). Digitized validation data saved as
`repro/pike2021_validation_data.csv` with digitization uncertainties stated
per column.

| Input | Value | Source | Status |
|---|---|---|---|
| Concurrent measured bifacial AND monofacial output | Yes, 1-min, 408 days, 587,524 min | Pike §2, Table 2 | Measured |
| Orientation | South-facing, 60° tilt | Pike §2, Fig. 1 | Known |
| Bifacial module | Sunpreme Maxima GxB-310, flash front Pmp 286/290 W | Pike Table 1–2 | Known |
| Monofacial module | Suniva OPT270-60-4-1B0, flash front Pmp 251/251 W | Pike Table 1–2 | Known |
| Bifaciality factor | 0.94, all bifacial modules (Sandia flash test, back/front Pmp) | Pike §2.1 | Known; flash-tester uncertainty ±5% → BF band [0.89, 0.99] propagated |
| Module dimensions | 1.652 × 0.982 m (Suniva datasheet, Optimus 60-cell, Rev. 23, 2015-06-25; also PVsyst .PAN 0.982 × 1.652 m). Sunpreme GxB-310 is a 60-cell module; L = 1.65 m, W = 0.99 m used for both, ±0.05 m sensitivity | Suniva datasheet (search-verified); Sunpreme 72-cell GxB 1959 × 990 mm confirms the 990 mm width family | Known to ±0.05 m |
| Albedo | Monthly measured (SRA-20 albedometer); 0.13–0.24 snow-free, 0.82–0.88 snow-covered; monthly means digitized from Fig. 4/Fig. 5 | Pike Fig. 4, Fig. 5 | Measured; ±0.05 digitization |
| Measurement period | 1 Jun 2019 – 31 Jul 2020; gain months as in the CSV day masks (Mar-20: 15–31 Mar; Jun-20: 1–12 Jun; Jul-20: 2–31 Jul; Nov-19–Feb-20 excluded) | Pike §2.4, §3 | Known exactly |
| Weather | NASA POWER hourly (CERES SYN1deg GHI/DHI/DNI, MERRA-2 T2M/WS10M), 64.8°N, 147.7°W, 1 Jun 2019 – 31 Jul 2020, 10,248 hours, 0 missing values | NASA POWER API, saved as `/tmp/nasa_fbx_hourly.csv` (to be copied into `repro/`) | Reanalysis; cross-checked against the site pyranometer (below) |
| Temperature coefficients | Bifacial −0.28 %/°C, monofacial −0.42 %/°C (paper prints "−28%/°C" / "−42%/°C", read as −0.28/−0.42 %/°C — a 28 %/°C coefficient is physically impossible) | Pike §4 | Known; ±0.02 %/°C sensitivity |
| Inverter | Enphase IQ6+, 290 W AC max; modelled clipping loss 1.3/1.4 kWh per south bifacial module, Mar+Apr 2020 | Pike §2.3, §4.1, Table 3 | Known; used as a secondary check |
| Mounting height h | **NOT reported in the paper or any companion publication** (checked: full text, OSTI cold-climate report on the same site, ACEP test-site pages). Estimated from the published site photograph (Fig. 1): the lower edge of the south-facing modules sits ~0.5–1.0 m above the ground (module vertical extent 1.43 m at 60° tilt as scale). Central value **h = 0.70 m, range 0.40–1.00 m, fixed BEFORE the validation computation and never fitted to the gain data.** | Pike Fig. 1 (photo) | **Estimated, not measured — the dataset's one known weakness, stated plainly.** The validation verdict is reported for h = 0.70 m and for the full range; if the verdict changes across the range, the validation is reported as conditional on h. |

**Weather cross-check (done, before computation):** NASA POWER monthly GHI vs the
site's own SR-30 pyranometer monthly GHI (Pike Fig. 2, digitized): Jun-19 175.9
vs ~183; Jul-19 138.2 vs ~147; Aug-19 104.5 vs ~110; Sep-19 72.5 vs ~75;
Oct-19 24.7 vs ~24; Mar-20 71.1 vs ~64; Apr-20 122.8 vs ~119; May-20 174.1 vs
~182; Jun-20 153.1 vs ~162; Jul-20 145.7 vs ~155 kWh/m². Mean bias −4.6%, all
validation months within ±6% except Mar-20 (+11%, full-month comparison; the
15–31 Mar sub-period is not separable from Fig. 2). The weather input is
therefore validated at monthly resolution against the site's own instrument.
Because the validation targets are ratios (gain, Qrear fraction), a uniform GHI
bias largely cancels; a GHI scale factor of 0.95–1.05 is propagated in the
sensitivity analysis (§8).

**Validation targets (10 monthly points each, digitized from the printed
figure labels — integer %, ±0.5 pp):**

| Month | Gain meas. (%) | Qrear meas. (%) | Albedo | Days modelled |
|---|---|---|---|---|
| Jun-19 | 27 | 23 | 0.21 | 1–30 Jun |
| Jul-19 | 27 | 21 | 0.22 | full |
| Aug-19 | 17 | 16 | 0.22 | full |
| Sep-19 | 14 | 13 | 0.23 | full |
| Oct-19 | 13 | 13 | 0.24 | full |
| Mar-20 | 17 | 28 | 0.83 | 15–31 Mar |
| Apr-20 | 20 | 25 | 0.55 | full |
| May-20 | 17 | 18 | 0.13 | full |
| Jun-20 | 24 | 22 | 0.15 | 1–12 Jun |
| Jul-20 | 25 | 22 | 0.18 | 2–31 Jul |

Overall measured gain for the whole filtered dataset: 21% (paper §4).
Oct-19, Mar-20, Apr-20 gains use S60B2/S60M2 only (S60M1 suspected MPPT fault).
Monthly NME values (Fig. 3 bar heights, ±2–3 kWh/kWp) are in the CSV as a
secondary absolute-energy check.

### Singh 2012 — consistency check only (not a validation point)

Singh, Walsh & Aberle 2012, EU PVSEC, pp. 3263–3266 (no DOI). Full text re-read
via the ResearchGate upload (474 lines). **Confirmed: no manufacturer, model, or
bifaciality factor is named anywhere in the paper** — BF is definitively
unrecoverable. Other facts confirmed: 100 cm clearance, south-facing, 10 s
sampling, roof weighted albedo ~18%, bifacial PRhor at 10° close to 100%,
~10% gain over monofacial, Isc gain maximum at 45°, vertical E-W PRhor ~20%
lower (absolute), high-reflectance roof (>80%) boosts 10° considerably but
vertical only marginally. Data period weeks/months only; authors call it
preliminary. The Singapore application (§9) is compared against the ~10% gain
as a **consistency check with the BF range shown as a band (0.70–0.90)**,
labelled as a check, not validation.

### Hunutlu 2026 — model-dependent case study only (not a validation point)

Hunutlu, Eke & Tezcan 2026, *Sustainability* 18(16):8549,
DOI 10.3390/su18168549 (OA). Full text read. Numbers confirmed: simulated 21°
bifacial 22,816,114 kWh; simulated 21° monofacial 20,684,179 kWh (simulated gain
10.31%); simulated 25° bifacial 22,771,738 kWh; simulated 25° monofacial
20,829,158 kWh (simulated gain 9.54%); adjusted measured bifacial 23,499,604 kWh
(raw 22,793,323 kWh; 18 winter grid outages normalized empirically from measured
POA); measured-implied gain at 21° 13.61% (monofacial baseline **simulated**).
Monthly MAE 4.93%, RMSE 6.28%, MBE −2.91%. Albedo 0.40 adopted (calcite);
no no-calcite bifacial control group. Site Kırşehir, Turkey, 39°14′32″N,
34°6′39″E, 1175 m. **The 10.3–13.6% interval is removed as an acceptance
interval** (it is not a measurement uncertainty interval). Hunutlu is reported
as a cross-model comparison only: the SRVF model's predicted gain at Hunutlu
geometry (21°/25°, albedo 0.40, clearance stated as unknown) vs the simulated
gains, with the clearance unknown stated as the reason it cannot validate.

## Model: spatially resolved view-factor (SRVF) model (reviewer required changes 1, 2)

### Geometry (unambiguous, with all limits derived before computation)

- Coordinates: x positive north, z up, y east. Ground plane z = 0, Lambertian
  albedo ρ (monthly measured). One row of 4 south-facing modules, tilt θ = 60°
  from horizontal, slope length L = 1.65 m, width W = 0.99 m each, gaps g = 0.25 m
  (photo estimate; sensitivity 0–0.50 m), total row width 4.71 m. Lower edge of
  each module at (x = 0, z = h); upper edge at (x = −L·cosθ, z = h + L·sinθ).
  Module treated as a zero-thickness rectangle (stated). The vertical E–W array
  stands ~8–10 m west of the south row (Pike Fig. 1); its shadow on the south
  row's ground is neglected (stated limitation; affected hours are early morning
  at low irradiance, bounded <2% of monthly rear energy in §8).
- Front plane: tilt θ from horizontal, facing south-up. Rear plane: tilt
  180° − θ from horizontal, facing north-down.

### Correct limits (derived, replacing the contradictory limits of the original)

- Unobstructed view factors (no shading, infinite ground): front sky
  (1+cosθ)/2, front ground (1−cosθ)/2; rear sky (1+cos(180°−θ))/2 =
  (1−cosθ)/2, rear ground (1−cos(180°−θ))/2 = **(1+cosθ)/2**. At θ = 0:
  front ground 0, rear ground **1** (rear faces straight down) — the original
  "0.5/0.5" check was wrong and is withdrawn. At θ = 90°: both ground factors
  0.5. At θ = 60°: rear ground 0.75, rear sky 0.25.
- **The view factor does not depend on h** for an isolated panel over an
  infinite plane (reviewer §3, accepted). The h-dependence is in the
  **illumination of the ground the rear sees**: the module casts a shadow on
  the ground; the ground inside the shadow receives diffuse only, the ground
  outside receives GHI. As h → 0, the ground dominating the rear view is the
  module's own shadow, so the beam-reflected component → 0 while the
  diffuse-reflected component → ρ·DHI·F_ground,rear. As h → ∞, the shadow
  subtends a vanishing angle and the ground seen is uniformly sunlit, so the
  ground-reflected component → ρ·GHI·F_ground,rear. These are the correct
  limits; they are unit-tested in code before any result is used.
- The original "self-blocking" mechanism is withdrawn: rays leaving a planar
  rear surface do not cross the same zero-thickness plane again.

### Computation (per hour)

1. Solar position: pvlib SPA (validated implementation) from the NASA POWER
   hourly timestamps (LST = UTC−9). DNI, DHI, GHI, T2M, WS10M from NASA POWER.
2. Front POA: Perez transposition (pvlib) — standard, stated.
3. Ground illumination: the ground is discretized (0.25 m cells, x,y ∈ [−12,12] m;
   beyond ±12 m the view-factor weight is <2%, verified in code). For each hour,
   the shadow of each of the 4 module rectangles is projected onto z = 0 along
   the sun direction (analytic parallelogram). A ground cell is sunlit iff it
   lies outside all 4 shadow parallelograms; sunlit cells receive GHI, shaded
   cells receive DHI (isotropic sky; module-reflected light onto the ground
   neglected, second-order). Multiple scattering between ground and module rear
   is neglected (stated; second-order at ρ ≤ 0.9, bounded in §8 by a single
   extra bounce term).
4. Rear irradiance: for each of 8 points along the module slope, the rear
   irradiance is the 3D view-factor integral over ground cells
   (dF = cosβ_rear·cosβ_ground/(π·r²)·dA, Lambertian) of ρ·G_ground(cell), plus
   rear sky diffuse DHI·F_sky,rear (0.25 at 60°), plus **rear beam**
   DNI·max(0, cos AOI_rear) with AOI_rear against the rear normal (north, 30°
   below horizontal). Rear beam is non-zero on summer mornings/evenings at
   64.8°N (sun north of the site) and near the equator in Singapore (sun north
   of the site part of the year) — the original omission is corrected.
   Module-averaged rear irradiance = mean over the 8 slope points.
   Nonuniform rear irradiance and cell-string mismatch are neglected (stated;
   the paper's reference cell is a point measurement, the energy uses the
   module average).
5. Effective irradiance: G_eff = G_front + φ·G_rear, φ = 0.94.
6. Cell temperature: Faiman model, T_cell = T_amb + G_eff/(U0 + U1·WS),
   U0 = 25.0, U1 = 6.84 W/m²K (open-rack free-standing, Faiman 2008). NOCT model
   (NOCT 44 °C) as a pre-registered sensitivity variant, not a free choice.
7. Power: P_DC = P_flash·(G_eff/1000)·[1 + γ·(T_cell − 25)], γ_bi = −0.28 %/°C,
   γ_mono = −0.42 %/°C, P_flash bifacial 288 W (mean of 286/290), monofacial
   251 W. AC: P_AC = min(0.97·P_DC, 290 W) (Enphase IQ6+, 290 W AC max).
   Modelled clipping loss is reported against Pike's 1.3/1.4 kWh (Mar+Apr 2020)
   as a secondary check.
8. Monthly sums over the exact day masks in the CSV; NME = monthly kWh / P_flash
   (Eq. 1); gain via Eq. 2 (mean of the two bifacial NME / mean of the two
   monofacial NME − 1 — the two modules of each type are identical in the model);
   Qrear fraction via Eq. 4 **as printed** (φ·ΣQrear/(ΣQPOA + ΣQrear)) with the
   E_total-consistent form (φ·ΣQrear/(ΣQPOA + φ·ΣQrear)) reported as a
   sensitivity note (the two differ by <1 pp at these values).

### Snow

No snow clearing at the site; the 20 Wh/day filter removes snow-covered days and
the validation months are the filtered months. The model assumes clean modules
(stated). Residual snow effects in the validation months are part of the
measured-vs-modelled residual and are discussed month by month.

## Reference-model benchmark (reviewer required change 3)

**Before** field validation, the SRVF model in 2D mode (infinite row, same
assumption as the reference) is compared against **bifacialvf 0.2.0** (NREL
2D view-factor model, validated in Tonita et al. 2025) on a registered grid.
Substitution note: pvfactors 1.5.1 cannot run on Python 3.12 — it imports
`lgeos` from `shapely.geos`, removed in shapely 2.x, and requires pvlib <0.9
which requires numpy <2, conflicting with pandas 3 (verified: install succeeds,
import fails with `ImportError: cannot import name 'lgeos'`). bifacialvf 0.2.0
is the same modelling family (NREL 2D view-factor) and **has been smoke-tested
on the Fairbanks case** (tilt 60°, clearance_height 0.42, pitch 10, albedo 0.21,
bififactor 0.94, NASA POWER hourly input; runs in ~0.5 s for 72 hours and
returns hourly front/back POA irradiance `GTIfrontBroadBand` /
`GTIbackBroadBand`).

Registered grid: h/L ∈ {0.24, 0.42, 0.61} (h = 0.4, 0.7, 1.0 m; L = 1.65 m);
tilt ∈ {10°, 30°, 60°}; albedo ∈ {0.20, 0.50, 0.85}; latitude/weather:
Fairbanks 64.8°N (NASA POWER June 2019) and Singapore 1.35°N (PVGIS TMY June);
bifacialvf pitch = 10 (GCR 0.1, effectively isolated) and pitch = 3 (rowed case,
expected to diverge — adjacent-row shading is outside the isolated-row model and
is documented as a limitation, not a failure). Diffuse fraction: results
stratified by hourly DHI/GHI (<0.3 clear vs >0.7 overcast). **Pre-registered
criterion:** monthly rear POA irradiance (Qrear) within ±5% and monthly gain
within ±2 pp between SRVF-2D and bifacialvf at pitch 10, Fairbanks June 2019,
central geometry. If the criterion fails, the implementation is not trusted and
no field-validation claim is made. The SRVF-3D (finite-row) vs SRVF-2D
difference is reported separately as the finite-row correction (expected:
3D > 2D for the beam-reflected part, because ground beyond the row ends is
sunlit in 3D but shaded in the 2D infinite-row assumption).

## Hypotheses (rewritten; reviewer required changes 7, 8, 9, 10, 11, 12)

- **H1 (primary validation — energy gain):** At the central geometry (h = 0.70 m,
  BF = 0.94, monthly measured albedo, NASA POWER hourly weather for the exact
  measurement days), the SRVF model predicts Pike et al.'s measured monthly
  bifacial gain for the 10 available months with **RMSE ≤ 3 pp and |bias| ≤ 2 pp**,
  and the measured value lies within the model's predictive interval
  (propagated from BF ∈ [0.89, 0.99], h ∈ [0.40, 1.00] m, albedo ±0.05, GHI
  scale 0.95–1.05) in **at least 8 of 10 months**. Pass requires both the
  central-accuracy rule and the coverage rule.
- **H2 (primary validation — rear irradiance):** The model predicts the measured
  monthly Qrear fraction (Eq. 4 as printed) with **RMSE ≤ 3 pp and |bias| ≤ 2 pp**
  over the same 10 months, with the same coverage rule (≥8/10 months inside the
  predictive interval). Qrear is temperature-free, so H2 isolates the irradiance
  model from the temperature model; H1 tests the full chain including the
  temperature coefficients.
- **H3 (Singapore close-mounted bound — model output, not empirical validation):**
  At Singapore conditions (tilt 10°, albedo 0.20, BF ∈ [0.70, 0.90], PVGIS TMY,
  module 1.65 × 0.99 m, isolated row over a finite roof), the model predicts
  gain **< 2% for h ≤ 10 cm (h/L ≤ 0.06)** and **< 1% for h ≤ 5 cm (h/L ≤ 0.03)**.
  Verification procedure: evaluate the model on the registered grid
  h/L ∈ {0, 0.03, 0.06, 0.15, 0.30, 0.60, 0.90}, tilt ∈ {0°, 10°, 21°, 30°},
  albedo ∈ {0.20, 0.40}, BF ∈ {0.70, 0.80, 0.90}; report the full table; H3
  passes iff the stated cells (tilt 10°, albedo 0.20, all three BF values)
  satisfy the bounds. The "for all tilts 0–30° and albedos ≤0.5" claim of the
  original H3 is withdrawn.
- **H4 (geometric identity + diagnostic):** The unobstructed rear/front ground
  view-factor ratio at θ = 10° is (1+cos10°)/(1−cos10°) ≈ 130 — a geometric
  identity, not a model result and not claimed as novelty. Separately, the paper
  reports the ratio of total rear irradiance from the corrected SRVF model to
  that from the front-factor formula (1−cosθ)/2 at Singapore 10° tilt, as a
  diagnostic of the Stage 2 error magnitude. The Stage 2 front-factor error is
  documented as an internal error.
- **H5 (sensitivity, defined):** Normalized elasticities (one-at-a-time ±10% of
  central value; elasticity = (Δy/y)/(Δx/x)) and Morris elementary effects
  (r = 20 trajectories, response = June 2019 monthly gain) are computed for
  h, albedo, BF, GHI scale, module gap, and Δγ (the bifacial–monofacial
  temperature-coefficient difference). The ranking is reported **separately for
  low clearance (h = 0.20 m) and high clearance (h = 1.00 m)**. H5 states that
  the ranking differs between regimes: at h = 0.20 m the elasticity of gain to
  clearance exceeds that to albedo and BF; at h = 1.00 m the elasticity to
  albedo exceeds that to clearance. H5 passes iff both inequalities hold; if the
  ranking does not differ, H5 fails and the paper reports the actual ranking.

## Validation design and statistics (reviewer required changes 11, 12)

- n = 10 monthly points per target (gain, Qrear). RMSE and MAE are reported over
  the 10 points **and** signed/absolute errors are tabulated per month. Caveat
  stated: the 10 points share one site and one instrument chain, so the RMSE is
  a within-site monthly error, not a cross-site generalization error.
- Tonita 2025 and Grommes 2023 published errors are reported in a separate
  table with metric, output, temporal resolution, filtering, and normalization
  labelled, and are **not** directly compared with the gain errors (different
  metrics and scales).
- The monofacial NME (Fig. 3, ±2–3 kWh/kWp digitization) is a secondary
  absolute-energy check of the front-POA + temperature chain; the bifacial NME
  checks the full chain. Both are reported; neither is a hypothesis.

## Uncertainty and sensitivity (reviewer required change 10)

- Propagated (predictive interval for H1/H2): BF ∈ [0.89, 0.99], h ∈ [0.40, 1.00] m,
  albedo ±0.05, GHI scale 0.95–1.05 — full factorial over the corner values plus
  the central run; the interval is the min–max over these runs (stated as a
  bounding interval, not a statistical confidence interval).
- Sensitivity (H5): normalized elasticities + Morris (r = 20, June 2019).
  Additional one-at-a-time checks: module gap 0–0.50 m; module dimensions
  ±0.05 m; NOCT vs Faiman temperature model; Eq. 4 printed form vs
  E_total-consistent form; single-bounce ground–module multiple scattering
  (extra bounce term); vertical-array shadow neglected (bound <2%).
- Front-side yield uncertainty (±62 kWh/kWp from Stage 2) cancels in the gain
  ratio to first order (same front side for mono and bifacial) — stated with the
  caveat that the temperature-model difference between mono and bifacial is
  explicitly modelled here (different γ), not neglected.

## What would falsify the framework

- If H1 or H2 fails (RMSE > 3 pp, |bias| > 2 pp, or coverage < 8/10), the SRVF
  model as stated is rejected; the paper reports the failure, the months that
  fail, and the diagnosed cause (e.g. snow, clipping, temperature model, weather
  input) — without re-tuning any parameter to fit.
- If the bifacialvf benchmark fails (SRVF-2D vs bifacialvf monthly Qrear beyond
  ±5% or gain beyond ±2 pp at the central geometry), the implementation is not
  trusted and no field-validation claim is made.
- If the model does not reproduce the gain-vs-Qrear inversion (gain above Qrear
  in summer, below in spring), the temperature-coefficient explanation is
  reported as unsupported.
- Parameters are never tuned to the validation targets. h is fixed from the
  photograph before computation; BF, albedo, and γ are measured values.

## Figures (≥4) and tables (≥2)

- Fig 1: validation scatter, predicted vs measured monthly gain (10 points),
  y = x, predictive-interval bars; and the same for Qrear fraction (two panels).
- Fig 2: predicted gain vs clearance (h/L) at tilts 10°/21°/30°/60°, albedo 0.20
  and 0.40 — Singapore application (the framework's main figure), with the
  Singh consistency point marked.
- Fig 3: rear ground-reflected irradiance vs clearance, SRVF-3D vs SRVF-2D vs
  bifacialvf (benchmark panel), with the h → 0 and h → ∞ limits marked.
- Fig 4: sensitivity — normalized elasticities at low vs high clearance, and
  Morris mean/standard-deviation plot.
- Fig 5 (optional): monthly measured vs modelled gain and Qrear as time series
  (Jun-19–Jul-20) with the snow/albedo background.
- Table 1: parameter/method table (model parameters, datasets, instrument
  precision as reported, day masks).
- Table 2: validation results (per-month predicted vs measured gain and Qrear,
  signed/absolute errors, RMSE/MAE/bias, coverage).
- Table 3: benchmark results (SRVF-2D vs bifacialvf over the registered grid,
  with the criterion).
- Table 4: literature context (Tonita/Grommes errors with metric and scale
  labelled — not directly compared).
- Table 5: hypothesis verdicts.

## Citations

- ≥25 (target 30–40). Base: Stage 1 pool (Pike 2021, Singh 2012, Hunutlu 2026,
  Tonita 2025, Grommes 2023, Oliveira 2026, Sun 2018 bifacial, Veldhuis 2015,
  Saber 2014, Holmgren 2018 pvlib) plus targeted new reads: Faiman 2008
  (temperature model), Stein et al. (bifacial gain method, via Pike [16]),
  Waters et al. (E_total method, via Pike [23]), the bifacialvf primary
  reference (Ayala Pelaez & Deline, via Tonita/Grommes), the Suniva Optimus
  60-cell datasheet (dimensions), NASA POWER documentation (weather input).
  Every citation verified (author/title/venue/year/DOI). No aggregator sites,
  no vendor pages as evidence, no second-hand citations.

## Deliverable (renamed)

- English full version:
  `files/papers/2026-12-10-bifacial-srvf-rear-irradiance-expert-test-en.md`,
  header TRAINING / EXPERT TEST, DRAFT, not published, not peer reviewed.
  (Replaces the previously planned
  `2026-12-10-bifacial-clearance-bounds-singapore-expert-test-en.md` filename.)
- Chinese version only after the English passes.
- Repro package: `hidden_files/papers/2026-12-10-bifacial-expert-test/repro/`
  (code, NASA POWER hourly weather, digitized Pike data, results) + `figs/`.

## Appendix: evidence gathered for this amendment (all verified 2026-12-10)

- Pike et al. 2021 full text read (PDF 5,057,214 bytes, 15 pages; page images
  rendered at 130–300 dpi; Figs. 1–6 read visually). Digitized data in
  `repro/pike2021_validation_data.csv`.
- Singh 2012 full text re-read (ResearchGate upload, 474 lines): BF
  definitively unrecoverable (no manufacturer/model/BF named anywhere).
- Hunutlu 2026 full text re-read (MDPI OA): simulated gains 10.31% (21°) /
  9.54% (25°); measured-implied 13.61% (21°, simulated baseline); monthly MAE
  4.93%, RMSE 6.28%, MBE −2.91%; albedo 0.40; no no-calcite control.
- Suniva OPT270-60-4-1B0 dimensions 1652 × 982 mm (Suniva Optimus 60-cell
  datasheet Rev. 23, 2015-06-25; PVsyst .PAN 0.982 × 1.652 m). Sunpreme GxB
  72-cell 1959 × 990 mm (datasheet Rev. 1.1) confirms the 990 mm width family.
- Mounting height: not reported in Pike 2021, the OSTI cold-climate report on
  the same site (1313 lines, searched), or ACEP test-site pages (searched).
  Photo estimate h = 0.70 m, range 0.40–1.00 m, from Pike Fig. 1.
- NASA POWER hourly weather 1 Jun 2019 – 31 Jul 2020 downloaded
  (10,248 rows, 0 missing); monthly GHI cross-checked against Pike Fig. 2
  (mean bias −4.6%, all validation months within ±6% except Mar-20 +11%).
- PVGIS-NSRDB does not cover 2019–2020 (range 2005–2015 only) — hence NASA
  POWER, not PVGIS, for the matched-period weather. PVGIS TMY is retained only
  for the Singapore forward application.
- pvfactors 1.5.1: install succeeds, import fails (`ImportError: cannot import
  name 'lgeos' from 'shapely.geos'`, shapely 2.x; pvfactors requires pvlib <0.9
  which requires numpy <2, conflicting with pandas 3). bifacialvf 0.2.0:
  installed and smoke-tested on the Fairbanks case (returns hourly
  `GTIfrontBroadBand` / `GTIbackBroadBand`).
- Token usage in Stage 3 so far: pre-registration GPT review 7,637 in / 4,374
  out. No drafting calls made yet.
