"""Direct transfer of the frozen H1 shortlist, preserving bar counts."""
from engine import *
def direct():
    source=pd.read_csv('h1_reference.csv')
    trials=[]
    for root,rows in source.groupby('root'):
        b=load(root)
        lo,hi=segment(b,False)
        for r in rows.itertuples():
            a=indicators(b,r.ma,int(r.period))
            ev=events(a,lo,hi,r.k)
            stats,_=sim(a,lo,hi,ev,r.slope,r.mode,r.sl,r.tp,np.empty((0,9)),False)
            trials.append((r.id,*stats))
    df=source[['id','rank']+settings+['mode','sl','tp','return_pct','sharpe','trades']].merge(pd.DataFrame(trials,columns=['id']+metrics),on='id',suffixes=('_h1','_m5'))
    df.to_csv('h1_on_m5.csv',index=False,float_format='%.9g')
    print((df.return_pct_m5>0).sum(),df[['return_pct_h1','return_pct_m5','sharpe_m5','trades_m5']].median(),df.trades_m5.sum())
    print(df.head(3).to_string(index=False))
if __name__=='__main__':direct()
