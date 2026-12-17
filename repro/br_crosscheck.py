"""Post-hoc ray-tracing cross-check of SRVF monthly Qrear with bifacial_radiance
(cumulative sky, gencumulativesky). Not part of the preregistered analysis.
Geometry as SRVF validation: one row of 4 portrait modules 0.99 x 1.65 m, 0.25 m gaps,
60 deg tilt, south, clearance h (lower edge); sensors: 9 along slope on the two middle
modules. Monthly albedo from Pike Fig. 5; included-day windows as in pike_validation.py.
gencumulativesky is called with Radiance's west-positive longitude (-o 147.7 -m 150);
bifacial_radiance 0.5.4's genCumSky passes east-positive values (-147.7, -150), which
shifts solar time by ~18 min at this site.
Usage: python br_crosscheck.py REPRO_DIR OUT_JSON WORK_DIR
"""
import os, sys, io, json, time, types, subprocess, contextlib, importlib.abc, importlib.machinery
import numpy as np, pandas as pd
class _Stub(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    names={'tkinter','Tkinter','ttk','tkFileDialog','tkMessageBox','tkinter.ttk','tkinter.filedialog','tkinter.messagebox','_tkinter'}
    def find_spec(self, name, path, target=None):
        if name in self.names: return importlib.machinery.ModuleSpec(name, self, is_package=True)
    def create_module(self, spec):
        m=types.ModuleType(spec.name); m.__path__=[]
        m.__getattr__=lambda a: type(a,(object,),{'__init__':lambda s,*x,**k:None}); return m
    def exec_module(self, m): pass
sys.meta_path.insert(0,_Stub())
import pyradiance, bifacial_radiance as br
pr=os.path.dirname(pyradiance.__file__); gdir=os.path.dirname(br.__file__)+'/data'
os.chmod(gdir+'/gencumulativesky',0o755)
os.environ['PATH']=pr+'/bin:'+gdir+':'+os.environ['PATH']; os.environ['RAYPATH']='.:'+pr+'/lib'
REPRO,OUT,WORK=sys.argv[1:4]; os.makedirs(WORK,exist_ok=True)
META={'TZ':-10,'latitude':64.8,'longitude':-147.7,'altitude':137.0,'city':'Fairbanks'}
WINDOWS=[('2019-06','2019-06-01','2019-06-30'),('2019-07','2019-07-01','2019-07-31'),('2019-08','2019-08-01','2019-08-31'),
 ('2019-09','2019-09-01','2019-09-30'),('2019-10','2019-10-01','2019-10-31'),('2020-03','2020-03-15','2020-03-31'),
 ('2020-04','2020-04-01','2020-04-30'),('2020-05','2020-05-01','2020-05-31'),('2020-06','2020-06-01','2020-06-12'),
 ('2020-07','2020-07-02','2020-07-31')]
H=[0.4,0.5,0.6,0.7,0.8,0.9,1.0]; BF=0.94
def load(path):
    df=pd.read_csv(path,skiprows=13)
    t=pd.to_datetime(df[['YEAR','MO','DY','HR']].rename(columns={'YEAR':'year','MO':'month','DY':'day','HR':'hour'}))
    return pd.DataFrame({'GHI':df.ALLSKY_SFC_SW_DWN.values,'DHI':df.ALLSKY_SFC_SW_DIFF.values,'DNI':df.ALLSKY_SFC_SW_DNI.values,
        'temp_air':df.T2M.values,'wind_speed':df.WS10M.values},index=pd.DatetimeIndex(t).tz_localize('Etc/GMT+10'))
sys.path.insert(0,REPRO); import era5_crosscheck as E
era5_csv=os.path.join(WORK,E.CSV); E.build_csv(era5_csv)
WEATHER={'nasa_power':load(os.path.join(REPRO,'nasa_power_fairbanks_hourly_2019-2020.csv')),'pvgis_era5':load(era5_csv)}
val=pd.read_csv(os.path.join(REPRO,'pike2021_validation_data.csv'),comment='#',usecols=range(11))
alb=dict(zip(val.month,val.albedo_monthly)); meas=dict(zip(val.month,val.qrear_meas_pct.astype(float)))
def gen_sky(rad):
    with open('cumulative.cal','w') as f:
        p=subprocess.run(['gencumulativesky','+s1','-h','0','-a','64.8','-o','147.7','-m','150','-G',rad.gencumsky_metfile],stdout=f,stderr=subprocess.PIPE,text=True)
    if p.returncode: raise RuntimeError(p.stderr[-400:])
    s=("#Cumulative Sky Definition\nvoid brightfunc skyfunc\n2 skybright cumulative.cal\n0\n0\n\nskyfunc glow sky_glow\n0\n0\n4 1 1 1 0\n\n"
       "sky_glow source sky\n0\n0\n4 0 0 1 180\n")+rad.ground._makeGroundString(cumulativesky=True)
    fn=os.path.join('skies','cumulative.rad'); open(fn,'w').write(s); rad.skyfiles=[fn]
def run(wname,mon,s,e,h):
    tag=f'{wname}_{mon}_h{int(round(h*100)):03d}'; dd=os.path.join(WORK,tag); os.makedirs(dd,exist_ok=True); cwd=os.getcwd()
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            rad=br.RadianceObj(tag,path=dd); rad.setGround(alb[mon])
            w=WEATHER[wname].copy(); w['Alb']=alb[mon]
            rad.readWeatherData(dict(META),w,starttime=s+'_0000',endtime=e+'_2300',label='left')
            gen_sky(rad)
            mod=rad.makeModule(name='pike_mod',x=0.99,y=1.65,xgap=0.25)
            sc=rad.makeScene(mod,sceneDict={'tilt':60,'pitch':10.0,'clearance_height':h,'azimuth':180,'nMods':4,'nRows':1})
            octf=rad.makeOct(rad.getfilelist()); an=br.AnalysisObj(octf,rad.basename); F=[];R=[]
            for mw in (2,3):
                fs,bs=an.moduleAnalysis(sc,modWanted=mw,rowWanted=1,sensorsy=9)
                f_,b_=an.analysis(octf,f'{tag}_m{mw}',fs,bs,accuracy='high')
                F.append(np.mean(f_['Wm2'])); R.append(np.mean(b_['Wm2']))
        F=float(np.mean(F))/1000; R=float(np.mean(R))/1000
        return {'front_kwh_m2':round(F,2),'rear_kwh_m2':round(R,2),'qrear_pct':round(BF*R/(F+R)*100,2)}
    finally: os.chdir(cwd)
res={'note':__doc__.strip(),'bifacial_radiance':br.__version__,'months':[m for m,_,_ in WINDOWS],
     'measured_qrear_pct':[meas[m] for m,_,_ in WINDOWS],'runs':{}}
t0=time.time()
for wname in WEATHER:
    res['runs'][wname]={}
    for h in H:
        rows=[run(wname,m,s,e,h) for m,s,e in WINDOWS]
        q=np.array([r['qrear_pct'] for r in rows]); d=q-np.array(res['measured_qrear_pct'])
        res['runs'][wname][f'{h:.1f}']={'monthly':rows,'qrear_rmse_pp':round(float(np.sqrt(np.mean(d**2))),2),'qrear_bias_pp':round(float(d.mean()),2)}
        print(wname,h,res['runs'][wname][f'{h:.1f}']['qrear_rmse_pp'],res['runs'][wname][f'{h:.1f}']['qrear_bias_pp'],round(time.time()-t0),'s',flush=True)
        json.dump(res,open(OUT,'w'),indent=1)
print('done',round(time.time()-t0),'s')
