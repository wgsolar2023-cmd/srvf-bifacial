"""Post-hoc weather-source cross-check (not preregistered): re-run the
Fairbanks validation (H1/H2, seven clearances) and the split comparison with
PVGIS-ERA5 hourly weather in place of NASA POWER. No model parameter,
measured target, albedo or criterion is changed.

Input: pvgis_era5_fairbanks_2019-2020.json (PVGIS 5.3 seriescalc,
raddatabase=PVGIS-ERA5, components=1, angle=0, usehorizon=0, lat 64.8378,
lon -147.7164; the request URL is stored in the JSON's "request_url").
Conversion: GHI = Gb + Gd (horizontal), DHI = Gd, DNI = Gb / cos(zenith)
(0 when the sun is below 1 deg); PVGIS hourly values carry HH:30 UTC stamps
and are written in the NASA POWER column layout with UTC-10 hour-start
labels, so the unchanged loader `prepare_weather_nasa_power` places them at
the same instants.
Method: the validation and split scripts are run unchanged in a scratch
copy of repro/ in which only the weather file name is replaced.
Output: era5_crosscheck.json (per-h H1/H2 statistics for both weather
sources, split-comparison summary, monthly GHI against Pike Fig. 2 and
monthly diffuse fraction).

Run: python era5_crosscheck.py   (from this directory)
"""
import json, os, shutil, subprocess, sys, tempfile
import numpy as np, pandas as pd, pvlib

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "pvgis_era5_fairbanks_2019-2020.json")
CSV = "era5_fairbanks_hourly_2019-2020.csv"
MONTHS = ["2019-06", "2019-07", "2019-08", "2019-09", "2019-10",
          "2020-03", "2020-04", "2020-05", "2020-06", "2020-07"]


def build_csv(path):
    d = json.load(open(SRC))
    h = pd.DataFrame(d["outputs"]["hourly"])
    t = pd.to_datetime(h["time"], format="%Y%m%d:%H%M", utc=True)
    loc = d["inputs"]["location"]
    sp = pvlib.solarposition.get_solarposition(t, loc["latitude"], loc["longitude"])
    cz = np.cos(np.radians(sp["zenith"].values))
    gb, gd = h["Gb(i)"].values, h["Gd(i)"].values
    dni = np.where(cz > 0.0175, gb / np.maximum(cz, 1e-6), 0.0)
    start = (t - pd.Timedelta(minutes=30) - pd.Timedelta(hours=10)).dt.tz_localize(None)
    df = pd.DataFrame({"YEAR": start.dt.year, "MO": start.dt.month, "DY": start.dt.day,
                       "HR": start.dt.hour, "ALLSKY_SFC_SW_DWN": (gb + gd).round(2),
                       "ALLSKY_SFC_SW_DIFF": gd.round(2), "ALLSKY_SFC_SW_DNI": dni.round(2),
                       "T2M": h["T2m"].values, "WS10M": h["WS10m"].values})
    ym = df.YEAR * 100 + df.MO
    df = df[(ym >= 201906) & (ym <= 202007)]
    hdr = ["-BEGIN HEADER-", "PVGIS-ERA5 hourly, Fairbanks, NASA POWER column layout",
           "times: UTC-10 hour start; values are PVGIS hourly at HH:30 UTC",
           "GHI = Gb + Gd; DHI = Gd; DNI = Gb / cos(zenith), 0 below 1 deg elevation"] + ["#"] * 8 + ["-END HEADER-"]
    with open(path, "w") as f:
        f.write("\n".join(hdr) + "\n")
        df.to_csv(f, index=False)
    return df


def diffuse_and_ghi(df):
    out = {}
    for m in MONTHS:
        y, mo = int(m[:4]), int(m[5:])
        s = df[(df.YEAR == y) & (df.MO == mo)]
        out[m] = {"ghi_kwh_m2": round(s.ALLSKY_SFC_SW_DWN.sum() / 1000, 1),
                  "diffuse_fraction": round(s.ALLSKY_SFC_SW_DIFF.sum() / s.ALLSKY_SFC_SW_DWN.sum(), 3)}
    return out


def main():
    with tempfile.TemporaryDirectory() as tmp:
        work = os.path.join(tmp, "repro")
        shutil.copytree(HERE, work, ignore=shutil.ignore_patterns("*.v4old", "__pycache__"))
        era = build_csv(os.path.join(work, CSV))
        for name in ("pike_validation.py", "split_comparison.py", "pike_model.py"):
            p = os.path.join(work, name)
            s = open(p).read().replace("nasa_power_fairbanks_hourly_2019-2020.csv", CSV)
            open(p, "w").write(s)
        for name in ("pike_validation.py", "split_comparison.py"):
            subprocess.run([sys.executable, "-I", name], cwd=work, check=True,
                           stdout=subprocess.DEVNULL)
        pv_e = json.load(open(os.path.join(work, "pike_validation.json")))
        sc_e = json.load(open(os.path.join(work, "split_comparison.json")))
    pv_n = json.load(open(os.path.join(HERE, "pike_validation.json")))
    sc_n = json.load(open(os.path.join(HERE, "split_comparison.json")))
    nasa = pd.read_csv(os.path.join(HERE, "nasa_power_fairbanks_hourly_2019-2020.csv"), skiprows=13)
    ghi = json.load(open(os.path.join(HERE, "ghi_check.json")))
    meas = {m["month"]: m["ghi_meas_kwh_m2"] for m in ghi["months"]}
    keys = ["gain_rmse_pp", "gain_bias_pp", "gain_coverage", "H1_pass",
            "qrear_rmse_pp", "qrear_bias_pp", "qrear_coverage", "H2_pass", "joint_pass"]
    per_h = {}
    for h in sorted(pv_n["per_h"], key=float):
        n, e = pv_n["per_h"][h], pv_e["per_h"][h]
        per_h[h] = {"nasa_power": {k: n[k] for k in keys}, "pvgis_era5": {k: e[k] for k in keys}}
        for src, r in per_h[h].items():
            r["gain_minus_qrear_bias_pp"] = round(r["gain_bias_pp"] - r["qrear_bias_pp"], 2)
    dn, de = diffuse_and_ghi(nasa), diffuse_and_ghi(era)
    monthly = {m: {"ghi_pike_kwh_m2": meas[m], "nasa_power": dn[m], "pvgis_era5": de[m]} for m in MONTHS}
    for m in MONTHS:
        for src in ("nasa_power", "pvgis_era5"):
            monthly[m][src]["ghi_rel_diff_pct"] = round((monthly[m][src]["ghi_kwh_m2"] / meas[m] - 1) * 100, 2)
    def tot(df):
        s = df[[(y * 100 + mo) in [int(m.replace('-', '')) for m in MONTHS] for y, mo in zip(df.YEAR, df.MO)]]
        return round(s.ALLSKY_SFC_SW_DIFF.sum() / s.ALLSKY_SFC_SW_DWN.sum(), 3)
    out = {"note": "post-hoc weather-source sensitivity; not preregistered; no parameter changed",
           "per_h": per_h,
           "split_h070": {"nasa_power": sc_n["summary"], "pvgis_era5": sc_e["summary"]},
           "monthly_ghi_and_diffuse": monthly,
           "diffuse_fraction_10_months": {"nasa_power": tot(nasa), "pvgis_era5": tot(era)},
           "ghi_mean_rel_diff_vs_pike_pct": {
               src: round(float(np.mean([monthly[m][src]["ghi_rel_diff_pct"] for m in MONTHS])), 2)
               for src in ("nasa_power", "pvgis_era5")}}
    json.dump(out, open(os.path.join(HERE, "era5_crosscheck.json"), "w"), indent=2)
    print("Wrote era5_crosscheck.json")


if __name__ == "__main__":
    main()
