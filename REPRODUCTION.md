# Reproducibility package — SRVF bifacial rear-irradiance paper (v6, 2026-12-14)

Paper: "Overestimation of mean monthly bifacial photovoltaic gain at 64.8°N by a
spatial view-factor model under two weather inputs" (manuscript supplied separately).

Environment: Python 3.12.3, pvlib 0.16.1, bifacialvf 0.2.0. All scripts
resolve paths from their own location; run from any working directory.

## Run order (each script rewrites its JSON)

1. `test_srvf.py` — unit tests for the SRVF model (7 tests, must all pass).
2. `ghi_check.py` — NASA POWER vs measured GHI cross-check (§2.4);
   writes `ghi_check.json` (mean −1.68%, range excl. Mar −6.0% to +3.2%,
   Mar 2020 +11.1%).
3. `pike_validation.py` — H1/H2 validation against Pike 2021 digitised
   data; writes `pike_validation.json` (verdict FAIL: H1 fails, H2 passes).
4. `split_comparison.py` — bifacial/monofacial split (§3.5, Table 6).
5. `gain_gap_diagnostic.py` — temperature/clipping diagnostic (§3.4, §4.4).
6. `component_tests.py` — component checks (F4); writes
   `component_tests.json` (PASS).
7. `d0_rerun.py` — D0b control (18 cells); writes `d0_rerun.json` (PASS).
8. `benchmark_new.py` — harmonised SRVF vs bifacialvf benchmark, Parts A/B
   (54 cases each); writes `benchmark_new.json` (PASS).
9. `era5_crosscheck.py` — post-hoc PVGIS-ERA5 weather cross-check (§3.6);
   writes `era5_crosscheck.json`.
10. `conversion_gap_diagnostic.py` — post-hoc decomposition of the gain
    error, rear-side loss sizing and weather-swap test (§3.8, Table 7,
    Supplementary S3.8); writes `conversion_gap_diagnostic.json`.
11. `mechanism_tests.py` — post-hoc tests of the candidate causes of the
    conversion term (§3.9, Table 8, Supplementary S3.9): Pike Fig. 9
    clipping-onset line against the model chain, clipping statistics against
    Pike Table 3, mismatch from the cell-level irradiance field (Deline et
    al. 2020 via `pvlib.bifacial.power_mismatch_deline`), spread of rear
    irradiance over possible sensor positions, the size each one-parameter
    cause would need, and the loss f fitted on one set of months and
    evaluated on another; writes `mechanism_tests.json` (about 2.5 minutes).
12. `h1_coverage_check.py` — post-hoc sensitivity of the H1 verdict to a 1–3%
    reduction of bifacial DC power, with the parameter envelope recomputed
    (§3.9, Supplementary S3.9); needs bifacialvf; writes `h1_coverage_check.csv`.
13. `make_figs.py`, `make_fig5.py`, `make_fig6_conversion.py` — regenerate
    Figs. 1–6 from the JSONs (Fig. 6 is `figs/fig6_conversion_gap.png`).

Not part of the paper from v5 on: `singapore_qrear.py`, `tmy_singapore.json`
and `figs/fig6_singapore_qrear.png` (an exploratory low-latitude run, kept
unchanged; `make_figs.py` still draws that figure).

## Inputs

- `pike2021_validation_data.csv` — Pike 2021 Figs. 2/3/5 digitised
  (gain, Qrear, albedo, GHI; header documents the withdrawn −4.6% figure).
- `nasa_power_fairbanks_hourly_2019-2020.csv` — NASA POWER weather.

## Notes

- `e5_check.py`, `d0_isolation.py`, `mirror_diagnostic.py`,
  `shadow_reconcile.py`, `horizon_check.py` and the old `benchmark.py`
  were not re-run in the clean-copy verification of 2026-12-10; their
  recorded outputs are included as-is.
- The paper's measured quantities are readings from published figures;
  hourly Pike data were requested from the authors on 2026-12-10.
