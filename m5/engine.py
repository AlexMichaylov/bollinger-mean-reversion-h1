"""Event-driven M5 simulator. Prices are adjusted forward, not backfilled."""
import os,sys
from pathlib import Path
lib=Path(sys.prefix)/"Lib/site-packages/sklearn/.libs"
if os.name=='nt' and lib.exists(): dll=os.add_dll_directory(str(lib))
import pandas as pd
import numpy as np
import talib as ta
from numba import njit
from chain import roots

metrics='return_pct sharpe calmar sortino maxdd_pct pf win_pct trades expectancy_pct'.split()
settings='root ma period k slope'.split()
def load(root):
    b=pd.read_parquet('cache/'+root+'.parquet')
    assert b.index.max()<pd.Timestamp('2025-01-01') and b.index.is_unique
    return b
def indicators(b,ma,n):
    arr=[]
    for _,f in b.groupby('block'):
        o,h,l,c=[(f[x]*f.factor).values.astype(float) for x in ('open','high','low','close')]
        mid=(ta.SMA if ma=='SMA' else ta.EMA)(c,n)
        sd=ta.STDDEV(c,n)
        slope=np.abs(mid/np.roll(mid,24)-1)*100
        slope[:24]=np.nan
        atr=ta.ATR(h,l,c,14)
        arr.append(np.column_stack([o,h,l,c,mid,sd,slope,atr]))
    a=np.vstack(arr)
    return np.ascontiguousarray(np.column_stack([a,b['last'],b.index.normalize().factorize()[0],b.block]))
def segment(b,train):
    split=b.index.searchsorted('2024-01-01')
    return (0,split) if train else (split,len(b))

@njit(cache=True)
def events(a,lo,hi,k):
    idx=np.empty(hi-lo,np.int64)
    n=0
    for i in range(max(lo,2),hi-1):
        p=i-1
        if a[p,10]!=a[i,10] or not (a[p,6]<=3.): continue
        if abs(a[p,3]-a[p,4])>=k*a[p,5]: continue
        if a[p-1,3]<a[p-1,4]-k*a[p-1,5] and a[p,3]<a[p,4]:
            idx[n]=i
        elif a[p-1,3]>a[p-1,4]+k*a[p-1,5] and a[p,3]>a[p,4]:
            idx[n]=-i
        else:continue
        n+=1
    return idx[:n]

@njit(cache=True)
def sim(a,lo,hi,ev,slope,mode,sl,tp,log,record):
    # Constant notional of 1 per trade. Entries on next open. Fees both sides.
    start=int(a[lo,9])
    days=int(a[hi-1,9])-start+1
    daily=np.zeros(days)
    wins=0
    plus=minus=0.
    count=0
    busy=-1
    fee=.0001
    for v in ev:
        i=abs(v)
        if i<=busy or a[i-1,6]>slope: continue
        side=1 if v>0 else -1
        entry=a[i,0]
        if side*(a[i-1,4]-entry)<=0:continue
        unit=entry*.01 if mode==1 else a[i-1,7]
        stop=entry-side*sl*unit if sl>0 else np.nan
        fixed=entry+side*tp*unit
        prev=0.
        for j in range(i,hi):
            o,h,l=a[j,0],a[j,1],a[j,2]
            target=fixed if tp>0 else a[j-1,4]
            px=o
            reason=0
            if j>i and a[j-1,8]:
                reason=4
            elif j==hi-1 or (j+1<hi and a[j+1,10]!=a[j,10]):
                reason=5
            elif side*(o-stop)<=0:reason=1
            elif side*(o-target)>=0:reason=2
            elif a[j-1,6]>slope:reason=3
            elif (l<=stop if side>0 else h>=stop):
                reason=1
                px=stop
            elif (h>=target if side>0 else l<=target):
                reason=2
                px=target
            else:
                px=a[j,3]
            val=side*(px-entry)/entry-fee
            if reason: val-=fee*px/entry
            if reason or a[j,9]!=a[j+1,9]:
                daily[int(a[j,9])-start]+=val-prev
                prev=val
            if reason:
                if record:
                    log[count,0]=i
                    log[count,1]=j
                    log[count,2]=side
                    log[count,3]=entry
                    log[count,4]=px
                    log[count,5]=stop
                    log[count,6]=target
                    log[count,7]=val*100
                    log[count,8]=reason
                if val>0:
                    wins+=1
                    plus+=val
                else: minus-=val
                count+=1
                busy=j
                break
    eq=peak=dd=down=0.
    for d in daily:
        eq+=d
        peak=max(eq,peak)
        dd=max(dd,peak-eq)
        down+=min(0.,d)**2
    std=daily.std()*np.sqrt(days/(days-1))
    sh=daily.mean()*np.sqrt(252)/std if std else np.nan
    so=daily.mean()*np.sqrt(252*days/down) if down else np.nan
    return (eq*100,sh,eq*252/days/dd if dd else np.nan,so,dd*100,
            plus/minus if minus else np.nan,100*wins/count if count else np.nan,
            float(count),100*eq/count if count else np.nan),daily

@njit(cache=True,nogil=True)
def grid(a,lo,hi):
    out=np.empty((26*6,11))
    dummy=np.empty((0,9))
    j=0
    for m in range(20,46):
        ev=events(a,lo,hi,m/10)
        for t in range(1,7):
            res,_=sim(a,lo,hi,ev,t/2,0,0.,0.,dummy,False)
            out[j,0]=m/10
            out[j,1]=t/2
            for q in range(9):out[j,q+2]=res[q]
            j+=1
    return out

def run(root):
    b=load(root)
    lo,hi=segment(b,True)
    result=[]
    fit=b.iloc[:hi]
    assert fit.block.nunique()==1
    a=indicators(fit,'SMA',14)
    close=a[:,3].copy()
    for ma in ['SMA','EMA']:
        values=[]
        for n in range(14,301):
            mid=(ta.SMA if ma=='SMA' else ta.EMA)(close,n)
            a[:,4]=mid
            a[:,5]=ta.STDDEV(close,n)
            a[24:,6]=np.abs(mid[24:]/mid[:-24]-1)*100
            values.append(grid(a,lo,hi))
        x=np.vstack(values)
        df=pd.DataFrame(x,columns=['k','slope']+metrics)
        df['period']=np.repeat(np.arange(14,301),156)
        df['root'],df['ma']=root,ma
        result.append(df[settings+metrics])
    pd.concat(result,ignore_index=True).to_parquet('full/'+root+'.parquet')
    print(root,'done',flush=True)

if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    Path('full').mkdir(exist_ok=True)
    b=load('Si')
    grid(indicators(b,'EMA',20),*segment(b,True))
    with ThreadPoolExecutor(5) as pool:list(pool.map(run,roots))
