from pathlib import Path
import pandas as pd
import numpy as np
import os
base=Path(__file__).resolve().parent
raw=Path(os.environ.get('BB_RAW', base/'raw'))
roots='BR NG Si RI Eu GD SV SR MX CR CNYRUBF GZ MM VB ED SF'.split()
price=['open','high','low','close']
def chain(root,offset=0):
    frames=[]
    for f in raw.glob(root+'*.parquet'):
        b=pd.read_parquet(f)
        if b.empty: continue
        b.index=pd.to_datetime(b.begin)
        assert b.index.is_unique and b.index.is_monotonic_increasing
        assert b.index.min()>=pd.Timestamp('2020-01-01') and b.index.max()<pd.Timestamp('2025-01-01')
        assert (b[price]>0).all().all() and (b.high>=b[price].max(axis=1)).all() and (b.low<=b[price].min(axis=1)).all(),f
        t=f.stem
        if root=='CNYRUBF': roll=pd.Timestamp('2100-01-01')
        else:
            month=pd.Timestamp(2020+int(t[-1]),'FGHJKMNQUVXZ'.index(t[-2])+1,1)
            if root=='BR': month-=pd.DateOffset(months=1)
            roll=month+pd.Timedelta(days={'BR':23,'NG':19}.get(root,9)+offset,hours=12)
        if roll.year<2020:continue
        frames.append((roll,b[price+['volume']].assign(contract=t)))
    frames.sort(key=lambda x:x[0])
    parts=[]
    first=frames[0][1].index[0]
    for i,(roll,b) in enumerate(frames):
        part=b.loc[first:].copy()
        if roll.year>=2025:
            parts.append(part)
            break
        nxt=frames[i+1][1]
        both=b.index.intersection(nxt.index)
        eligible=both[both>=roll]
        if root=='VB' and b.contract.iloc[0]=='VBU4':
            parts.append(part)
            first=nxt.index[0]
            continue
        if not len(eligible):
            raise ValueError((root,roll,b.index[-1],nxt.index[0],both[-1:] ))
        first=eligible[0]
        part=part.loc[:first].copy()
        part.loc[first,price]=part.loc[first,'open']
        part.loc[first,'volume']=0
        parts.append(part)
    z=pd.concat(parts)
    assert z.index.is_monotonic_increasing and z.index[-1].year==2024
    z['exit']=z.index.duplicated(keep='last')
    z['entry']=z.index.duplicated(keep='first')
    z['factor']=(z.open.shift()/z.open).where(z.entry,1.).cumprod()
    return z
if __name__=='__main__':
    for root in roots:
        try:
            z=chain(root)
            print(root,len(z),z.index[0],z.index[-1],z.exit.sum(),z.index.to_series().diff().max(),(z.volume[~z.exit]==0).sum())
        except Exception as e: print(repr(e))



