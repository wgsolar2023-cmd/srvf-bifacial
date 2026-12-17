"""Check of the cumulative-sky approximation: June 2019, every third day (1,4,...,28),
h = 0.70 m, NASA POWER weather; hourly gendaylit vs gencumulativesky over the same days.
Usage: python br_hourly_check.py REPRO_DIR OUT_JSON WORK_DIR"""
import os, sys, io, json, contextlib, time
DOC=__doc__
import numpy as np, pandas as pd
sys.argv_saved=list(sys.argv); REPRO,OUT,WORK=sys.argv[1:4]
sys.path.insert(0,REPRO)
sys.argv=[sys.argv[0],REPRO,os.path.join(WORK,'_unused.json'),WORK]
src=open(os.path.join(REPRO,'br_crosscheck.py')).read().split("res={'note'")[0]   # reuse setup + run helpers
exec(compile(src,'br_crosscheck_setup','exec'))
OUT=sys.argv_saved[2]
days=[f'2019-06-{d:02d}' for d in range(1,31,3)]; h=0.70; a=alb['2019-06']
w=WEATHER['nasa_power'].copy(); keep=np.isin(w.index.strftime('%Y-%m-%d'),days)
w.loc[~keep,['GHI','DHI','DNI']]=0.0
WEATHER['sub']=w
cum=run('sub','2019-06','2019-06-01','2019-06-30',h)
tag='hourly_jun_h070'; dd=os.path.join(WORK,tag); os.makedirs(dd,exist_ok=True); t0=time.time()
with contextlib.redirect_stdout(io.StringIO()):
    rad=br.RadianceObj(tag,path=dd); rad.setGround(a)
    ww=w.copy(); ww['Alb']=a
    md=rad.readWeatherData(dict(META),ww,starttime='2019-06-01_0000',endtime='2019-06-30_2300',label='left')
    mod=rad.makeModule(name='pike_mod',x=0.99,y=1.65,xgap=0.25)
    F=R=0.0; n=0
    for i in range(len(md.datetime)):
        if md.ghi[i]<=0: continue
        if rad.gendaylit(i) is None: continue
        sc=rad.makeScene(mod,sceneDict={'tilt':60,'pitch':10.0,'clearance_height':h,'azimuth':180,'nMods':4,'nRows':1})
        octf=rad.makeOct(rad.getfilelist(),octname=f'{tag}_{i}'); an=br.AnalysisObj(octf,rad.basename)
        f=[];b=[]
        for mw in (2,3):
            fs,bs=an.moduleAnalysis(sc,modWanted=mw,rowWanted=1,sensorsy=9)
            x,y=an.analysis(octf,f'{tag}_{i}_m{mw}',fs,bs,accuracy='high'); f.append(np.mean(x['Wm2'])); b.append(np.mean(y['Wm2']))
        F+=np.mean(f); R+=np.mean(b); n+=1
        try: os.remove(octf)
        except OSError: pass
F/=1000; R/=1000
res={'note':DOC.strip(),'cumulative_sky':cum,'hourly_gendaylit':{'front_kwh_m2':round(F,2),'rear_kwh_m2':round(R,2),'qrear_pct':round(0.94*R/(F+R)*100,2),'hours':n},
     'seconds':round(time.time()-t0)}
json.dump(res,open(OUT,'w'),indent=1); print(json.dumps(res,indent=1))
