from pathlib import Path
import os,sys,subprocess as sp,io,csv,json,math
import numpy as np,pandas as pd
import pyradiance
base=Path(__file__).resolve().parent
pkg=Path(pyradiance.__file__).parent
os.environ.update(PATH=str(pkg/'bin')+':'+os.environ['PATH'],RAYPATH='.:'+str(pkg/'lib'),MPLBACKEND='Agg')
import bifacial_radiance as br
scene=base/'scene';scene.mkdir(exist_ok=True)
demo=br.RadianceObj('fairbanks',path=str(scene));demo.setGround(0.2)
mod=demo.makeModule(name='fb_four_opaque',x=.99,y=1.65,z=.002,xgap=.25,zgap=0)
sc=demo.makeScene(module=mod,sceneDict=dict(tilt=60,azimuth=180,nMods=4,nRows=1,pitch=10,clearance_height=.70))
an=br.AnalysisObj()
points=[]
for idx in [2,3]:
 scans=an.moduleAnalysis(sc,modWanted=idx,rowWanted=1,sensorsy=8)
 for scan in scans:
  # bifacial_radiance uses inward rtrace -i rays; irradiance probes (-I+) face outward
  normal=-np.fromstring(scan['orient'],sep=' ');normal/=np.linalg.norm(normal)
  for j in range(8):
   # replace the default j/9 spacing by SRVF's eight strip midpoints
   loc=np.array([float(scan[k+'start'])+(9*(j+.5)/8-1)*float(scan[k+'inc']) for k in 'xyz'])
   points.append([*loc,*normal])
points.append([0,0,12,0,0,1]);P=''.join(' '.join(map(str,x))+'\n' for x in points).encode()
Path('probes.txt').write_bytes(P)
def call(args,input=None):
 r=sp.run(args,input=input,capture_output=True); assert r.returncode==0,(args,r.stderr); return r.stdout
def weather():
 f=base/'nasa_power_fairbanks_hourly_2019-2020.csv'
 df=pd.read_csv(f,skiprows=next(i for i,s in enumerate(f.open()) if s.startswith('YEAR,')))
 idx=pd.to_datetime(dict(year=df.YEAR,month=df.MO,day=df.DY,hour=df.HR))+pd.Timedelta(minutes=30)
 n=pd.DataFrame(dict(dni=df.ALLSKY_SFC_SW_DNI.values,dhi=df.ALLSKY_SFC_SW_DIFF.values,ghi=df.ALLSKY_SFC_SW_DWN.values),index=pd.DatetimeIndex(idx))
 e=pd.read_csv(base/'era5-input.csv',index_col=0,parse_dates=True);e.index=e.index.tz_localize(None);assert e.index.equals(n.index)
 return {'NASA':n,'ERA5':e}
w=weather()
rows=list(csv.DictReader(l for l in (base/'pike2021_validation_data.csv').open() if not l.startswith('#')))
res=[]
for row in rows:
 lb=row['month'];alb=float(row['albedo_monthly']);start,end=row['days_included'].split(':')
 Path('sources.rad').write_text(f"""void plastic fbsoil
0
0
5 {alb} {alb} {alb} 0 0
fbsoil ring terrain
0
0
8 0 0 0 0 0 1 0 10000
void glow skymod
0
0
4 1 1 1 0
skymod source sky
0
0
4 0 0 1 180
""")
 octree=call(['oconv','materials/ground.rad',*sc.radfiles,'sources.rad']);Path('month.oct').write_bytes(octree)
 for mf,ad in [(1,4096),(2,32768)]:
  count=144*mf**2+1
  coeff=np.fromstring(call(['rcontrib','-h','-I+','-ab','3','-ad',str(ad),'-lw',str(.1/ad),'-f','reinhartb.cal','-e',f'MF={mf}','-b','rbin','-bn',str(count),'-m','skymod','month.oct'],P).decode(),sep=' ').reshape(len(points),count,3)
  for source,data in w.items():
   sub=data.loc[start:end];wea='place Fairbanks\nlatitude 64.8\nlongitude 147.7\ntime_zone 150\nsite_elevation 133\nweather_data_file_units 1\n'+''.join(f'{dt.month} {dt.day} {dt.hour+.5} {r.dni} {r.dhi}\n' for dt,r in sub.iterrows())
   sky=np.fromstring(call(['gendaymtx','-h','-A','-O1','-m',str(mf),'-c','1','1','1'],wea.encode()).decode(),sep=' ').reshape(count+1,3)[1:]
   irradiance=(coeff*sky).sum(axis=1).mean(axis=1)*len(sub)/1000
   front=np.mean(irradiance[:32].reshape(2,2,8)[:,0]);rear=np.mean(irradiance[:32].reshape(2,2,8)[:,1]);q=94*rear/(front+rear)
   sr=json.loads((base/('pike_validation.json' if source=='NASA' else 'era5-srvf.json')).read_text());j=sr['measured']['months'].index(lb)
   res.append(dict(month=lb,source=source,mf=mf,ad=ad,front_kWh_m2=front,rear_kWh_m2=rear,qrear=q,measured=float(row['qrear_meas_pct']),srvf=sr['per_h']['0.7']['qrear_pred'][j],horizontal_check=irradiance[-1],input_ghi=sub.ghi.sum()/1000))
 pd.DataFrame(res).to_csv(base/'monthly.csv',index=False);print(lb,'done',flush=True)
