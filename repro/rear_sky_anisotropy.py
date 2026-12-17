"""Unobstructed rear-plane (tilt 120 deg, azimuth 0) sky diffuse over the ten included
periods: isotropic (DHI * (1+cos120)/2) vs pvlib Perez, for NASA POWER and PVGIS-ERA5.
Usage (from this directory): python rear_sky_anisotropy.py   -> rear_sky_anisotropy.json"""
import os, json, numpy as np, pandas as pd, pvlib
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import era5_crosscheck as E
HERE=os.path.dirname(os.path.abspath(__file__))
W=[('2019-06-01','2019-06-30'),('2019-07-01','2019-07-31'),('2019-08-01','2019-08-31'),('2019-09-01','2019-09-30'),
   ('2019-10-01','2019-10-31'),('2020-03-15','2020-03-31'),('2020-04-01','2020-04-30'),('2020-05-01','2020-05-31'),
   ('2020-06-01','2020-06-12'),('2020-07-02','2020-07-31')]
def frame(df):
    t=pd.to_datetime(df[['YEAR','MO','DY','HR']].rename(columns={'YEAR':'year','MO':'month','DY':'day','HR':'hour'}))
    return pd.DataFrame({'DHI':df.ALLSKY_SFC_SW_DIFF.values,'DNI':df.ALLSKY_SFC_SW_DNI.values},index=pd.DatetimeIndex(t).tz_localize('Etc/GMT+10'))
nasa=frame(pd.read_csv(os.path.join(HERE,'nasa_power_fairbanks_hourly_2019-2020.csv'),skiprows=13))
era5=frame(E.build_csv(os.path.join(HERE,'_era5_tmp.csv'))); os.remove(os.path.join(HERE,'_era5_tmp.csv'))
out={}
for k,wx in {'nasa_power':nasa,'pvgis_era5':era5}.items():
    iso=per=0.0
    for s,e in W:
        sub=wx.loc[s:e]; t=sub.index+pd.Timedelta(minutes=30); sp=pvlib.solarposition.get_solarposition(t,64.8,-147.7)
        dne=pvlib.irradiance.get_extra_radiation(t).values; am=pvlib.atmosphere.get_relative_airmass(sp.apparent_zenith.values)
        p=np.nan_to_num(np.asarray(pvlib.irradiance.perez(120,0,sub.DHI.values,sub.DNI.values,dne,sp.apparent_zenith.values,sp.azimuth.values,am)))
        iso+=(sub.DHI.values*0.25).sum(); per+=p.sum()
    out[k]={'isotropic_kwh_m2':round(iso/1000,1),'perez_kwh_m2':round(per/1000,1),'isotropic_excess_pct':round((iso-per)/per*100,1)}
json.dump({'note':__doc__.strip(),**out},open(os.path.join(HERE,'rear_sky_anisotropy.json'),'w'),indent=1); print(out)
