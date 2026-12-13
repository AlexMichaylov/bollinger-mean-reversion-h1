from engine import *
import vectorbt as vbt
from functools import lru_cache
from shutil import copyfile
load=lru_cache(None)(load)

def assess(r,train):
    b=load(r.root)
    lo,hi=segment(b,train)
    a=indicators(b.iloc[:hi],r.ma,int(r.period))
    ev=events(a,lo,hi,r.k)
    log=np.empty((len(ev),9))
    res,d=sim(a,lo,hi,ev,r.slope,r.mode,r.sl,r.tp,log,True)
    rec=log[:int(res[7])]
    days=b.index[lo:hi].normalize().unique()
    eq=np.cumsum(d)*100
    curve=pd.DataFrame(dict(day=days,equity=100+eq,dd_pp=eq-np.maximum.accumulate(np.maximum(eq,0))))
    i,j=rec[:,0].astype(int),rec[:,1].astype(int)
    factors=b.factor.values[i]
    if len(rec):
        # Paired order events allow same-bar exits. Equal notional, explicit prices.
        px=rec[:,3:5].reshape(-1)
        size=(rec[:,2]/rec[:,3])[:,None]*np.array([1.,-1.])
        pf=vbt.Portfolio.from_orders(px,size=size.flatten(),fees=.0001,init_cash=100.)
        np.testing.assert_allclose(pf.trades.closed.pnl.values*100,rec[:,7],atol=1e-8)
        np.testing.assert_allclose(pf.total_profit()*100,res[0],atol=1e-8)
    journal=pd.DataFrame(dict(sample='train' if train else 'validation',contract=b.contract.values[i],
             entry=b.index[i],exit=b.index[j],side=np.where(rec[:,2]>0,'LONG','SHORT'),
             entry_px=rec[:,3]/factors,exit_px=rec[:,4]/factors,stop=rec[:,5]/factors,
             target_at_exit=rec[:,6]/factors,net_pct=rec[:,7],
             reason=np.array(['','stop','target','trend','roll','end'])[rec[:,8].astype(int)]))
    return res,journal,curve

def run():
    locked=pd.read_csv('locked.csv')
    rows=[]
    pairs={}
    for x in locked.itertuples():
        res,t,e=assess(x,False)
        fit,u,f=assess(x,True)
        np.testing.assert_allclose(fit,[getattr(x,k) for k in metrics],atol=1e-7,equal_nan=True)
        pairs[x.id]=(pd.concat([u,t]),pd.concat([f.assign(sample='train'),e.assign(sample='validation')]))
        rows.append((x.id,*res))
    v=locked.rename(columns={k:'train_'+k for k in metrics}).merge(pd.DataFrame(rows,columns=['id']+metrics))
    v['eligible']=(v.trades>=10)&(v.return_pct>0)
    v=v.sort_values(['eligible','sharpe','return_pct','id'],ascending=[False,False,False,True]).reset_index(drop=True)
    v.insert(0,'rank',np.arange(1,101))
    v['path']=[f'results/top_{r.rank:03}_{r.root}' for r in v.itertuples()]
    for r in v.itertuples():
        folder=Path(r.path)
        folder.mkdir(exist_ok=True,parents=True)
        for df,file in zip(pairs[r.id],['trades','equity']):
            df.to_csv(folder/(file+'.csv'),index=False,float_format='%.10g')
    v.to_csv('top100.csv',index=False,float_format='%.10g')
    print(v[['root','ma','period','k','slope','mode','sl','tp','return_pct','sharpe','trades']].head())
    print(v.eligible.sum(),(v.return_pct>0).sum(),v[['train_sharpe','sharpe','return_pct','trades']].median())
    print(v.groupby('root').return_pct.agg(['count','median']))
if __name__=='__main__':run()
