import pandas as pd,numpy as np,os
from pathlib import Path
os.chdir(Path(__file__).parent)
for folder in [Path('strict'),Path('.')]:
 logs=[]
 for year,file in [(2024,'train'),(2025,'oos')]:
  data=pd.read_csv(folder/(file+'.csv'))
  for j,r in data.iterrows():
   nav=[]
   for path in sorted(Path('bars').glob('*.csv')):
    d=pd.read_csv(path); c=d.close
    m=c.ewm(span=int(r.period),adjust=False).mean() if r.ema else c.rolling(int(r.period)).mean()
    z=((c-m)/c.rolling(int(r.period)).std(ddof=0)).fillna(0).astype('f')
    tr=pd.concat([d.high-d.low,(d.high-c.shift()).abs(),(d.low-c.shift()).abs()],axis=1).max(axis=1)
    d['atr']=tr.ewm(alpha=1/14,adjust=False).mean().shift()
    d['mid']=m.astype('f').shift()
    d['slope']=((m/m.shift(12)-1)*100).astype('f').shift()
    d['z']=z.shift();d['old']=z.shift(2)
    d=d[d.begin.str.startswith(str(year))]
    side=0;eq=1.;curve={}
    for b in d.itertuples():
     o=b.open;reason='';price=o
     if side:
      if j!=3 and side*b.slope<=r.slope:reason='trend'
     elif abs(b.old)<=r.k<abs(b.z) and np.sign(b.z)*b.slope>r.slope:
      side=int(np.sign(b.z));entry=o;date=b.begin
      unit=b.atr if j==2 else entry/100
      stop=entry-side*r.sl*unit;target=entry+side*r.tp*unit
     if side and not reason:
      if j==3:
       if (b.low<=b.mid if side>0 else b.high>=b.mid):
        reason='mid';price=min(o,b.mid) if side>0 else max(o,b.mid)
      elif j:
       if side*(o-stop)<=0 or side*(o-target)>=0:reason='gap'
       elif (b.low<=stop if side>0 else b.high>=stop):reason='SL';price=stop
       elif (b.high>=target if side>0 else b.low<=target):reason='TP';price=target
      if not reason and b.Index==d.index[-1]:reason='end';price=b.close
     if reason:
      ret=(side*(price-entry)-.0005*(entry+price))/entry
      logs.append([year,j,path.stem,date,b.begin,side,entry,price,reason,ret*100])
      eq*=1+ret;side=0
     curve[b.begin[:10]]=eq*(1+side*(b.close-entry)/entry-.0005) if side else eq
    nav.append(pd.Series(curve,name=path.stem,dtype=float))
   x=pd.concat(nav,axis=1).sort_index().ffill().fillna(1).mean(axis=1)
   assert abs(100*(x.iloc[-1]-1)-r.ret)<.00001,(j,x.iloc[-1],r.ret)
   assert sum(a[0]==year and a[1]==j for a in logs)==r.trades
   x.to_csv(folder/f'{year}_{j}.csv',header=['nav'])
 pd.DataFrame(logs,columns='year id asset entry_time exit_bar side entry exit reason net_pct'.split()).to_csv(folder/'trades.csv',index=False)
 print(folder,len(logs),pd.read_csv(folder/'stability.csv').ret.describe())
