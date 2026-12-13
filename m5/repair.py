from chain import *
import time,concurrent.futures as cf
from connection import client
tmp=Path('minute')
tmp.mkdir(exist_ok=True)
def patch(job):
    t,start,end=job
    path=tmp/(t+'_'+start.replace(':','-')+'.csv')
    if path.exists():return
    rows=[]
    while True:
        for i in range(8):
            try:
                r=client.get(f'https://apim.moex.com/iss/engines/futures/markets/forts/securities/{t}/candles.json',
                  params={'from':start,'till':end,'interval':1,'iss.meta':'off','start':len(rows),'candles.columns':'begin,open,high,low,close,volume'})
                r.raise_for_status()
                block=r.json()['candles']['data']
                break
            except Exception:
                if i==7:raise
                time.sleep(min(60,2**i))
        rows.extend(block)
        if len(block)<500:break
    path.write_text(''.join(','.join(map(str,x))+'\n' for x in rows))
if __name__=='__main__':
    jobs=pd.concat([pd.read_csv('patches.csv'),pd.read_csv('roll_minutes.csv')]).drop_duplicates()
    with cf.ThreadPoolExecutor(10) as pool:
        results={pool.submit(patch,job):job for job in jobs.itertuples(index=False,name=None)}
        for i,f in enumerate(cf.as_completed(results)):
            if f.exception():print('ERROR',results[f],type(f.exception()),flush=True)
            if i%500==0:print(i,flush=True)

