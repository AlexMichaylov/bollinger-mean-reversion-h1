import pandas as pd
from concurrent.futures import ThreadPoolExecutor
from connection import client
def day(d):
    rows=[]
    for i in range(0,2000,100):
        r=client.get('https://apim.moex.com/iss/history/engines/futures/markets/forts/securities.json',params={'date':d,'start':i,'iss.meta':'off','iss.only':'history','history.columns':'SECID,SHORTNAME,ASSETCODE,VOLUME,NUMTRADES,BOARDID'})
        r.raise_for_status()
        block=r.json()['history']
        rows.extend(block['data'])
        if len(block['data'])<100:break
    return pd.DataFrame(rows,columns=block['columns']).assign(day=d)
if __name__=='__main__':
    dates=[f'2023-{i:02}-{d:02}' for i,d in enumerate([17,14,14,11,16,13,11,15,12,10,14,12],1)]
    with ThreadPoolExecutor(4) as pool:
        x=pd.concat(pool.map(day,dates))
    x=x[x.BOARDID=='RFUD'].copy()
    x['root']=x.SECID.str.replace('[FGHJKMNQUVXZ][0-9]$','',regex=True)
    stats=x.groupby(['root','day']).NUMTRADES.max().unstack().fillna(0).median(axis=1).sort_values(ascending=False)
    print(stats.head(30))
    stats.rename('median_trades').to_csv('liquidity.csv')

