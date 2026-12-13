"""Separate diagnostic after the main ranking. Exit selection uses training only."""
from optimize import exits
from validate import assess
from engine import *
def run():
    selected=[]
    trials=[]
    for r in pd.read_csv("per_market.csv").itertuples():
        b=load(r.root)
        lo,hi=segment(b,True)
        a=indicators(b.iloc[:hi],r.ma,int(r.period))
        ev=events(a,lo,hi,r.k)
        for mode,sl,tp in exits():
            res,_=sim(a,lo,hi,ev,r.slope,mode,sl,tp,np.empty((0,9)),False)
            trials.append((r.root,r.ma,r.period,r.k,r.slope,mode,sl,tp,*res))
    g=pd.DataFrame(trials,columns=settings+['mode','sl','tp']+metrics)
    g.to_parquet("balanced_grid.parquet")
    locked=g[g.trades>=50].sort_values(['sharpe','return_pct','mode','sl','tp'],ascending=[False,False,True,True,True]).drop_duplicates('root')
    locked.to_csv('market_locked.csv',index=False)
    for r in locked.itertuples():
        res,t,e=assess(r,False)
        folder=Path("markets")/r.root
        folder.mkdir(exist_ok=True,parents=True)
        t.to_csv(folder/"trades.csv",index=False,float_format='%.10g')
        e.to_csv(folder/"equity.csv",index=False,float_format='%.10g')
        selected.append((r.root,*res))
    z=locked.rename(columns={k:'train_'+k for k in metrics}).merge(pd.DataFrame(selected,columns=['root']+metrics))
    z.sort_values('sharpe',ascending=False).to_csv('market_optimized.csv',index=False,float_format='%.8g')
    print(z[['root','mode','sl','tp','train_sharpe','return_pct','sharpe','trades','pf']].round(2).to_string(index=False))
if __name__=='__main__':run()
