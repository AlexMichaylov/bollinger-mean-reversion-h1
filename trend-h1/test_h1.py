import os
from pathlib import Path
os.chdir(Path(__file__).parent)
if os.name=='nt' and Path('../work/lib/msvcp140.dll').exists(): dll=os.add_dll_directory(str(Path('../work/lib').resolve()))
import numpy as np,pandas as pd,itertools as it
from numba import njit,prange,set_num_threads
set_num_threads(min(6,os.cpu_count()))
cols='ema period k slope mode sl tp'.split()
metrics='ret sharpe calmar sortino dd pf win trades ev'.split()
@njit
def ratios(x,profit,loss,w,n,ev):
 r=x[1:]/x[:-1]-1
 peak=1.;dd=0.
 for v in x:
  peak=max(peak,v);dd=max(dd,1-v/peak)
 sd=r.std();dn=np.sqrt((np.minimum(0.,r)**2).mean())
 m=r.mean()*np.sqrt(len(r))
 return np.array([(x[-1]-1)*100,m/sd if sd else np.nan,(x[-1]-1)/dd if dd else np.nan,m/dn if dn else np.nan,dd*100,profit/loss if loss else np.nan,100*w/n if n else np.nan,n,100*ev/n if n else np.nan])
@njit(parallel=True,cache=True)
def batch(par,bars,ind,days,start,end,D,cost):
 N=len(par);A=len(bars)
 res=np.empty((N,9));detail=np.empty((N,A,9))
 for j in prange(N):
  e,p,k,t,mode,sl,tp=par[j]
  port=np.zeros(D+1);P=L=W=B=E=0.
  for a in range(A):
   x=np.ones(D+1);bal=1.;side=0;entry=stop=take=0.;g=l=w=n=ev=0.;last=0
   mid,z,slope=ind[a,int(e)*287+int(p)-14]
   o,h,lo,c,atr=bars[a]
   for i in range(start[a],end[a]):
    d=days[a,i]
    if d>last+1:x[last+1:d]=bal
    last=d
    b=i-1
    price=0.
    if side:
     if (mode!=3 and side*slope[b]<=t) or (mode==3 and side*(o[i]-mid[b])<=0):price=o[i]
    elif abs(z[b])>k and abs(z[b-1])<=k and (slope[b] if z[b]>0 else -slope[b])>t:
     side=1 if z[b]>0 else -1
     entry=o[i]
     unit=atr[b] if mode==2 else entry/100
     stop=entry-side*sl*unit;take=entry+side*tp*unit
    if side:
     if not price:
      bad=lo[i] if side==1 else h[i]
      good=h[i] if side==1 else lo[i]
      if mode==3:
       if side*(o[i]-mid[b])<=0:price=o[i]
       elif side*(bad-mid[b])<=0:price=mid[b]
      elif mode>0:
       if side*(o[i]-stop)<=0 or side*(o[i]-take)>=0:price=o[i]
       elif side*(bad-stop)<=0:price=stop
       elif side*(good-take)>=0:price=take
     if not price and i==end[a]-1:price=c[i]
     if price:
      r=side*(price/entry-1)-cost*(1+price/entry)
      pnl=bal*r;g+=max(pnl,0.);l+=max(-pnl,0.);w+=r>0;n+=1;ev+=r
      bal+=pnl;side=0
    x[d]=bal*(1+side*(c[i]/entry-1)-cost) if side else bal
   x[last+1:]=bal
   detail[j,a]=ratios(x,g,l,w,n,ev)
   port+=x;P+=g;L+=l;W+=w;B+=n;E+=ev
  res[j]=ratios(port/A,P,L,W,B,E)
 return res,detail
def prepare(year):
 files=sorted(Path('bars').glob('*.csv'));assert len(files)==18
 names=[f.stem for f in files]
 frames=[pd.read_csv(f) for f in files]
 dates=sorted(set(v[:10] for df in frames for v in df.begin if v.startswith(str(year))))
 lookup={v:i+1 for i,v in enumerate(dates)}
 M=max(map(len,frames));A=len(files)
 bars=np.zeros((A,5,M));days=np.zeros((A,M),int);start=np.zeros(A,int);end=start.copy()
 ind=np.empty((A,574,3,M),np.float32)
 for a,f in enumerate(frames):
  c=f.close;h=f.high;l=f.low
  tr=pd.concat([h-l,(h-c.shift()).abs(),(l-c.shift()).abs()],axis=1).max(axis=1)
  bars[a,:,:len(f)]=[f.open,h,l,c,tr.ewm(alpha=1/14,adjust=False).mean()]
  days[a,:len(f)]=[lookup.get(v[:10],0) for v in f.begin]
  ix=np.flatnonzero(days[a])
  if not len(ix):continue
  start[a]=ix[0];end[a]=ix[-1]+1
  assert start[a]>312
  for p in range(14,301):
   sd=c.rolling(p).std(ddof=0)
   for e,m in enumerate([c.rolling(p).mean(),c.ewm(span=p,adjust=False).mean()]):
    ind[a,e*287+p-14,:,:len(f)]=[m,((c-m)/sd).fillna(0),100*(m/m.shift(12)-1)]
 return names,(bars,ind,days,start,end,len(dates))
def run(par,name,cost=.0005,save=False):
 par=np.array(par,float)
 r,d=batch(par,*args,cost)
 f=pd.DataFrame(np.column_stack([par,r]),columns=cols+metrics)
 f['positive']=(d[:,:,0]>0).sum(axis=1)
 f['active']=(d[:,:,7]>0).sum(axis=1)
 f.to_csv(name+'.csv',index=False,float_format='%.8g')
 np.savez_compressed(name+'.npz',assets=names,metrics=metrics,values=d.astype('f4'))
 if save:
  u=pd.DataFrame(d.reshape(-1,9),columns=metrics)
  u.insert(0,'asset',np.tile(names,len(par)));u.insert(0,'id',np.repeat(np.arange(len(par)),len(names)))
  u.to_csv(name+'_assets.csv',index=False,float_format='%.8g')
 print(name,f.shape,flush=True)
 return f
def rank(f):
 return f[(f.trades>=100)&(f.active>=10)].sort_values(['sharpe','dd'],ascending=[False,True],kind='stable')
if __name__=='__main__':
 names,args=prepare(2024)
 grid=list(it.product(range(2),range(14,301),np.arange(20,46)/10,np.arange(5)/2,[0],[0],[0]))
 f=run(grid,'channel')
 best=rank(f).head(100);assert len(best)==100
 best.to_csv('top100.csv',index=False)
 rows=best[cols[:4]].values.tolist()
 chosen=[rows[0]+[0,0,0]]
 for mode in [1,2,3]:
  pairs=list(it.product(np.arange(1,31)/10,np.arange(1,91)/10)) if mode==1 else (list(it.product(np.arange(1,7)/2,np.arange(1,37)/4)) if mode==2 else [(0,0)])
  f=run([r+[mode,s,t] for r in rows for s,t in pairs],'mode'+str(mode))
  chosen.append(rank(f).iloc[0][cols].tolist())
 pd.DataFrame(chosen,columns=cols).to_csv('frozen.csv',index=False)
 run(chosen,'train',save=True)
 del args
 names,args=prepare(2025)
 run(chosen,'oos',save=True)
 run(chosen,'stress',.001,True)
 run([r+[0,0,0] for r in rows],'stability')
