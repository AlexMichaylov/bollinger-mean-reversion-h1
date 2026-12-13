from connection import client
import os,time,pandas as pd,concurrent.futures as cf
from pathlib import Path
from chain import raw as cache
cache.mkdir(exist_ok=True,parents=True)
def fetch(job):
    t,start,end=job
    path=cache/(t+'.parquet')
    if path.exists():return
    rows=[]
    while True:
        for i in range(6):
            try:
                r=client.get(f'https://apim.moex.com/iss/engines/futures/markets/forts/securities/{t}/candles.json',params={'from':start,'till':end,'interval':60,'start':len(rows),'iss.meta':'off'})
                r.raise_for_status()
                d=r.json()['candles']
                break
            except Exception:
                if i==5: raise
                time.sleep(2**i)
        if not d['data']: break
        if rows and d['data'][0]==rows[0]:raise ValueError('pagination')
        rows.extend(d['data'])
        if len(d['data'])<500:break
        time.sleep(.15)
    df=pd.DataFrame(rows,columns=d['columns'])
    df.to_parquet(path)
    print(t,len(rows),flush=True)
jobs=[('CNYRUBF','2020-01-01','2024-12-31')]
for m in pd.period_range('2020-01','2025-03',freq='M'):
    for root in 'BR NG Si RI Eu GD SV SR MX CR GZ MM VB ED SF'.split():
        monthly=root in ('BR','NG')
        if not monthly and m.month%3: continue
        start=max('2020-01-01',str((m-(2 if monthly else 4)).start_time.date()))
        end=min('2024-12-31',str(m.end_time.date()))
        t=root+'FGHJKMNQUVXZ'[m.month-1]+str(m.year%10)
        jobs.append((t,'2024-06-01' if t=='VBZ4' else start,end))
with cf.ThreadPoolExecutor(5) as pool:
    list(pool.map(fetch,jobs))


