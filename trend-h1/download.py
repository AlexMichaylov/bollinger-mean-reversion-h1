import urllib.request as u, ssl,json,time,concurrent.futures as cf,pandas as pd,os
from pathlib import Path
os.chdir(Path(__file__).parent)
def get(url,key):
 for i in range(5):
  try:
   try: r=u.urlopen(url,timeout=25)
   except u.URLError as e:
    if 'CERTIFICATE_VERIFY_FAILED' not in str(e): raise
    r=u.urlopen(url,timeout=25,context=ssl._create_unverified_context())
   j=json.load(r)[key]
   return pd.DataFrame(j['data'],columns=j['columns'])
  except Exception as e:
   if i==4: raise
   time.sleep(1+i)
base='https://iss.moex.com/iss/engines/stock/markets/shares/boards/TQBR/securities'
pool=cf.ThreadPoolExecutor(5)
def day(d):
 url=base.replace('/iss/','/iss/history/')+'.json?date=2023-12-'+str(d)+'&iss.only=history&history.columns=SECID,VALUE&start='
 out=[]
 for i in range(0,1000,100):
  t=get(url+str(i),'history')
  if t.empty:break
  out.append(t)
  if len(t)<100:break
 return pd.concat(out)
if not Path('screen.csv').exists():
 a=pd.concat(pool.map(day,[18,19,20,21,22,25,26,27,28,29])).groupby('SECID').VALUE.agg(['median','count']).sort_values('median',ascending=False)
 a.to_csv('screen.csv')
a=pd.read_csv('screen.csv',index_col=0)
tick=a[(a['count']==10)&(a['median']>=1e9)].index
print(tick,flush=True)
Path('bars').mkdir(exist_ok=True)
def load(s):
 p=Path('bars/'+s+'.csv')
 if p.exists():return
 out=[]; n=0
 while True:
  t=get(base+'/'+s+'/candles.json?interval=60&from=2023-10-01&till=2025-12-31&start='+str(n),'candles')
  if t.empty:break
  if n:assert t.begin.iloc[0]>out[-1].begin.iloc[-1]
  out.append(t);n+=len(t)
 t=pd.concat(out)
 assert t.begin.is_monotonic_increasing and t.begin.is_unique and (t.low>0).all() and (t.high>=t[['open','close']].max(axis=1)).all() and (t.low<=t[['open','close']].min(axis=1)).all()
 print(s,n,t.begin.iloc[-1],flush=True);t.to_csv(p,index=False)
list(pool.map(load,tick))
