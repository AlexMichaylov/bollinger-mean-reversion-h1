"""Descriptive block bootstrap for the 100 frozen models. No parameter tuning."""
import pandas as pd
import numpy as np
from pathlib import Path
def run():
    ranking=pd.read_csv("top100.csv").sort_values("id")
    pnl={}
    for x in ranking.itertuples():
        t=pd.read_csv(Path(x.path)/"equity.csv",index_col="day").query("sample=='validation'")
        assert t.index.str.startswith('2024-').all()
        pnl[x.id]=t.equity.diff().fillna(t.equity.iloc[0]-100)
    daily=pd.DataFrame(pnl).sort_index().fillna(0.)
    a=daily.values
    n,m=a.shape
    obs=a.sum(axis=0)
    np.testing.assert_allclose(obs,ranking.return_pct,atol=2e-6)
    out=pd.DataFrame({'id':ranking.id,'rank':ranking['rank'],'net_pct':obs})
    rng=np.random.default_rng(42)
    for length in (10,20,40):
        # Same randomly selected days for all models to retain correlations.
        anchor=np.arange(n)
        runs=[]
        for offset in range(0,n,length):
            width=min(length,n-offset)
            block=sum(a[(anchor+i)%n] for i in range(width))
            drawn=block[rng.integers(n,size=10000)]
            if offset==0:totals=drawn.copy()
            else:totals+=drawn
        err=totals-obs
        se=err.std(axis=0,ddof=1)
        good=se>1.e-9
        high=(err[:,good]/se[good]).max(axis=1)
        p=np.ones(m)
        p[good]=(1+(high[:,None]>=obs[good]/se[good]).sum(axis=0))/10001
        out['lower_'+str(length)],out['upper_'+str(length)]=np.quantile(totals,[.025,.975],axis=0)
        out['p_max_'+str(length)]=p
    out.sort_values('rank').to_csv('tables/uncertainty.csv',index=False,float_format='%.7g')
    print(out.sort_values('rank').head(3).to_string(index=False))
    print('p<0.05', (out.p_max_20<.05).sum(),'distinct daily paths',len(np.unique(a.T,axis=0)))
if __name__=='__main__':run()
