from pathlib import Path
import pandas as pd,numpy as np
p=Path(__file__).resolve().parent
d=pd.read_csv(p/'monthly.csv');assert len(d)==40 and not d.isna().any().any()
out=[]
for s,g in d.groupby('source'):
 a=g[g.mf==2].set_index('month');b=g[g.mf==1].set_index('month')
 for col,target in [('qrear','measured'),('srvf','measured'),('qrear','srvf')]:
  e=a[col]-a[target];out.append(dict(source=s,model=col,reference=target,rmse_pp=(e.pow(2).mean())**.5,bias_pp=e.mean(),max_abs_pp=e.abs().max()))
 print(s,'refinement max',abs(a.qrear-b.qrear).max(),'GHI check range',((a.horizontal_check/a.input_ghi-1)*100).agg(['min','max']).to_dict())
print(pd.DataFrame(out).round(3).to_string(index=False));pd.DataFrame(out).to_csv(p/'summary.csv',index=False)
