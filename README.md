# SRVF bifacial rear-irradiance model

A spatial view-factor model of rear-side irradiance on bifacial PV modules, tested against published monthly data from Fairbanks, Alaska (64.8°N), with two weather inputs.

双面光伏组件背面辐照的空间视角系数模型，用阿拉斯加费尔班克斯（64.8°N）已发表的月度数据检验，并用两套气象输入对照。

## Run

```sh
pip install -r requirements.txt
cd repro
python3 test_srvf.py          # unit tests
python3 pike_validation.py     # main validation
```

## Check

The ten scripts that write JSON results were re-run on 17 December 2026 (Python 3.13). All values matched the archived files; the only difference is which of two tied surface pairs is named as the worst case in `component_tests.json`. The main validation ends with "VERDICT: FAIL": this is the result reported in the paper (the gain criterion H1 is not met), not a program error.

## Contents

- `repro/` model, inputs, scripts and result files
- `figs/` figures
- `preregistration/` dated internal analysis plan, amendments and AI review notes (not registered on a public platform); internal working notes from `repro/` are left out

## Data

`pike2021_validation_data.csv` holds values read from published figures (Pike et al. 2021). Weather: NASA POWER and PVGIS-ERA5. These keep their source terms.

Archive of the paper: https://doi.org/10.5281/zenodo.25109896

## Licence and AI use

Code: MIT (`LICENSE`). Third-party data keep their source terms. AI tools helped write this code; see `AI_ASSISTANCE.md`.

Author: Gang Wang (WG Solar Pte Ltd, Singapore), ORCID [0009-0005-6614-9558](https://orcid.org/0009-0005-6614-9558)
