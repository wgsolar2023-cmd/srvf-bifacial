"""Post-hoc sensitivity of the H1 verdict (2026-12-14; NOT preregistered; verdicts unchanged).

Bifacial DC power before inverter clipping is multiplied by (1 - d), d = 0, 1, 2, 3 %, with the
flash-power normalisation, the measured targets and the bifaciality unchanged. The same reduction is
applied to the 16 corner runs and the central run, so the monthly parameter envelope is recomputed
and all three H1 criteria (bias, RMSE, coverage) can be evaluated at the seven clearances, for
NASA POWER and for PVGIS-ERA5. The script runs pike_validation.main() in a temporary copy of this
folder (nothing here is overwritten except h1_coverage_check.csv) and stops unless the bias and RMSE
agree with mechanism_tests.json. The scenario shows sensitivity; it does not establish a flash-test
error.

Run: python h1_coverage_check.py     Output: h1_coverage_check.csv
"""
import sys,tempfile,shutil,json,csv
from pathlib import Path
import numpy as np
root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as t,open(Path(__file__).with_name('h1_coverage_check.csv'),'w',encoding='utf-8',newline='') as output:
 p=Path(t)/'repro';shutil.copytree(root,p)
 sys.path.insert(0,str(p))
 import pike_validation as pv,era5_crosscheck as era
 from srvf import faiman_cell_temp,dc_power,ac_power
 ref=json.loads((p/'mechanism_tests.json').read_text())['D_single_causes']
 orig=pv.monthly_power
 def capture(pre,parts,months,bf):
  F=parts['front_e5'];E=F+bf*parts['rear']
  B=dc_power(288.,E,faiman_cell_temp(pre.t2m,E,pre.ws),-.28)
  M=ac_power(dc_power(251.,F,faiman_cell_temp(pre.t2m,F,pre.ws),-.42))
  A=ac_power(B[None,:]*(1-np.arange(4)[:,None]/100))
  d=pre.weather.index.date
  idx=[(d>=a)&(d<=b) for _,a,b in months]
  runs.append(np.stack([100*(A[:,k].sum(1)/288/(M[k].sum()/251)-1) for k in idx],1))
  return orig(pre,parts,months,bf=bf)
 pv.monthly_power=capture
 wr=csv.writer(output);wr.writerow(['weather','bifacial_dc_power_reduction_pct','h_m','gain_bias_pp','gain_rmse_pp','months_inside_envelope','meets_all_three_h1_criteria','months_outside'])
 for src in ('nasa_power','pvgis_era5'):
  if src.startswith('pvgis'):era.build_csv(str(p/'nasa_power_fairbanks_hourly_2019-2020.csv'))
  runs=[];pv.main();assert len(runs)==23
  g=np.array(runs);env=np.round(g[[3]+list(range(7,23))],3)
  obs=np.array([m['gain_meas_pct'] for m in pv.load_pike_months()])
  cov=(np.round(env.min(0),2)<=obs)&(np.round(env.max(0),2)>=obs)
  for j in range(4):
   count=0
   for i,h in enumerate(pv.H_GRID):
    e=g[i,j]-obs;b=e.mean();r=np.sqrt((e**2).mean());n=cov[j].sum()
    if j:
     v=ref[f'{src}_h{h:.2f}']['h1_under_flash_ratio_error'][f'{j/100:.2f}']
     assert abs(b-v['gain_bias_pp'])<.0051 and abs(r-v['gain_rmse_pp'])<.0051
    ok=n>=8 and abs(b)<=2 and r<=3;count+=int(ok)
    wr.writerow([src,j,h,round(b,4),round(r,4),n,'yes' if ok else 'no',','.join(m['label'] for m,k in zip(pv.load_pike_months(),cov[j]) if not k)])
   print('CHECK',src,j,cov[j].sum(),count,flush=True)
