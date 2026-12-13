from chain import *
import time,concurrent.futures as cf
from connection import client
raw.mkdir(exist_ok=True,parents=True)
def fetch(job):
    t,start,end=job
    path=raw/(t+'.parquet')
    if path.exists():return
    rows=[]
    while True:
        for i in range(8):
            try:
                r=client.get(f'https://apim.moex.com/iss/datashop/algopack/fo/tradestats/{t}.json',
                    params={'from':start,'till':end,'start':len(rows),'iss.meta':'off',
                            'data.columns':'tradedate,tradetime,secid,pr_open,pr_high,pr_low,pr_close,vol'})
                r.raise_for_status()
                d=r.json()
                block=d['data']['data']
                off,total,size=d['data.cursor']['data'][0]
                assert off==len(rows)
                break
            except Exception:
                if i==7:raise
                time.sleep(min(60,2**i))
        if not block:break
        rows.extend(block)
        if len(rows)>=total:break
    assert len(rows)==total,(t,len(rows),total)
    df=pd.DataFrame(rows,columns=['date','time','secid','open','high','low','close','volume'])
    assert df.secid.eq(t).all()
    if not df.empty:
        df['begin']=pd.to_datetime(df.date+' '+df.time)-pd.Timedelta(minutes=5)
    df.to_parquet(path)
    print(t,len(rows),flush=True)

if __name__=='__main__':
    jobs=pd.read_csv('contracts.csv')
    with cf.ThreadPoolExecutor(8) as pool:
        results={pool.submit(fetch,(t,start,end)):t for t,start,end in jobs.itertuples(index=False,name=None)}
        for f in cf.as_completed(results):
            if f.exception():print('ERROR',results[f],type(f.exception()),flush=True)
