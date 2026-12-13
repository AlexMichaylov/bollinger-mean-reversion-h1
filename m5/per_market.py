"""Best first-stage channel of each market. Same training rule as optimize.py."""
from engine import *
def market():
    rows=[]
    for root in roots:
        f=pd.read_parquet('full/'+root+'.parquet')
        g=f[f.trades>=50].sort_values(['sharpe','return_pct']+settings,ascending=[False,False]+[True]*5)
        r=next(g.itertuples())
        b=load(root)
        a=indicators(b,r.ma,r.period)
        lo,hi=segment(b,False)
        ev=events(a,lo,hi,r.k)
        res,_=sim(a,lo,hi,ev,r.slope,0,0.,0.,np.empty((0,9)),False)
        rows.append((root,r.ma,r.period,r.k,r.slope,r.return_pct,r.sharpe,r.trades,*res))
    table=pd.DataFrame(rows,columns=settings+['train_net','train_sharpe','train_trades']+metrics)
    table.to_csv('per_market.csv',index=False,float_format='%.8g')
    print(table[['root','ma','period','k','slope','train_sharpe','return_pct','sharpe','trades']].round(2).to_string(index=False))
if __name__=='__main__':market()
