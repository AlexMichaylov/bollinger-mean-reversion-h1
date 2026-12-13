from engine import *
import json
out=Path('tables')
out.mkdir(exist_ok=True)
def exits():
    yield (0,0.,0.)
    for m in (1,2):
        for i in range(1,21 if m==1 else 9):
            sl=i/10 if m==1 else i/2
            for j in range(61 if m==1 else 25):
                yield (m,sl,j/10 if m==1 else j/2)
def saving(df,name):
    df.to_csv(out/(name+'.csv'),index=False,float_format='%.7g')

def optimize():
    f=pd.read_parquet('full')
    assert len(f)==1432704
    elig=f[f.trades>=50].sort_values(['sharpe','return_pct']+settings,ascending=[False,False]+[True]*5)
    leaders=elig.iloc[:100].copy()
    leaders.insert(0,'id',range(1,101))
    saving(leaders,'stage1_top100')
    saving(elig.drop_duplicates('root'),'best_per_root')
    for key in [['period'],['ma'],['k'],['slope'],['root'],['period','k'],['k','slope'],['period','slope']]:
        f2=f.groupby(key,observed=True)
        s=f2[metrics].median().assign(runs=f2.size(),positive_pct=f2.return_pct.agg(lambda x:100*(x>0).mean()),pf_defined=f2.pf.count())
        saving(s.reset_index(),'by_'+'_'.join(key))
    trials=[]
    for r in leaders.itertuples():
        b=load(r.root)
        lo,hi=segment(b,True)
        a=indicators(b.iloc[:hi],r.ma,r.period)
        ev=events(a,lo,hi,r.k)
        for mode,sl,tp in exits():
            res,_=sim(a,lo,hi,ev,r.slope,mode,sl,tp,np.empty((0,9)),False)
            if mode==0:np.testing.assert_allclose(res[0],r.return_pct,atol=1e-8)
            trials.append((r.id,mode,sl,tp,*res))
    g=pd.DataFrame(trials,columns=['id','mode','sl','tp']+metrics)
    g.to_parquet('full_stage2.parquet')
    best=g[g.trades>=50].sort_values(['sharpe','return_pct','mode','sl','tp'],ascending=[False,False,True,True,True]).drop_duplicates('id')
    lock=leaders[['id']+settings].merge(best,on='id')
    assert len(lock)==100
    lock.to_csv('locked.csv',index=False)
    for m,name in [(1,'fixed'),(2,'atr')]:
        u=g[g['mode']==m].copy()
        med=u.groupby(['sl','tp'])[metrics].median()
        saving(med.reset_index(),name)
        for k in ('return_pct','sharpe','expectancy_pct'):
            med[k].unstack().to_csv(out/f'{name}_{k}.csv',float_format='%.6g')
        u['rr']=(u.tp/u.sl).round(7)
        saving(u[u.rr.isin([0,1,1.5,2,3])].groupby('rr')[metrics].median().reset_index(),'rr_'+name)
    print(len(g),lock.groupby('mode').size(),flush=True)
if __name__=='__main__':optimize()
