from pathlib import Path
import pandas as pd,numpy as np,os
os.chdir(Path(__file__).parent)
for p in [Path('.'),Path('strict')]:
 for y,file in [(2024,'train'),(2025,'oos')]:
  f=pd.read_csv(p/(file+'.csv'))
  for j,row in f.iterrows():
   nav=np.r_[1,pd.read_csv(p/f'{y}_{j}.csv').nav]
   r=np.diff(nav)/nav[:-1]
   dd=max(1-nav/np.maximum.accumulate(nav))*100
   assert abs(dd-row.dd)<1e-5
   f.loc[j,'sharpe']=r.mean()/r.std()*np.sqrt(len(r))
   f.loc[j,'sortino']=r.mean()/np.sqrt(np.mean(np.minimum(r,0)**2))*np.sqrt(len(r))
  f.to_csv(p/(file+'_marked.csv'),index=False,float_format='%.8g')
