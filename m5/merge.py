from chain import *
import io
def merge(root,plan="patches.csv"):
    jobs=pd.read_csv(plan)
    jobs=jobs[jobs.contract.str.startswith(root)]
    for t,group in jobs.groupby('contract'):
        chunks=[]
        for start in group.start:
            fn=Path('minute')/(t+'_'+start.replace(':','-')+'.csv')
            chunks.append(fn.read_text())
        if not any(chunks): continue
        minute=pd.read_csv(io.StringIO(''.join(chunks)),names=['begin','open','high','low','close','volume'],parse_dates=['begin']).drop_duplicates('begin').sort_values('begin')
        fixed=minute.groupby(minute.begin.dt.floor('5min')).agg(open=('open','first'),high=('high','max'),low=('low','min'),close=('close','last'),volume=('volume','sum')).reset_index()
        p=raw/(t+'.parquet')
        bars=pd.read_parquet(p)
        mask=bars.begin.dt.floor('h').isin(fixed.begin.dt.floor('h'))
        b=pd.concat([bars.loc[~mask,fixed.columns],fixed],ignore_index=True).sort_values('begin')
        assert b.begin.is_unique and b.begin.max()<pd.Timestamp('2025-01-01')
        b.to_parquet(p,index=False)

if __name__=='__main__':
    for root in roots:
        merge(root)
        merge(root,'roll_minutes.csv')

