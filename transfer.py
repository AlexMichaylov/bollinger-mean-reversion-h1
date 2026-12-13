"""Cross-market check of locked configurations. No reselection."""
from engine import *
def transfer():
    locked=pd.read_csv('locked.csv')
    rows=[]
    for root in roots:
        b=load(root)
        lo,hi=segment(b,False)
        for r in locked.itertuples():
            a=indicators(b,r.ma,r.period)
            ev=events(a,lo,hi,r.k)
            res,_=sim(a,lo,hi,ev,r.slope,r.mode,r.sl,r.tp,np.empty((0,9)),False)
            rows.append((r.id,r.root,root,*res))
    f=pd.DataFrame(rows,columns=['id','selected','tested']+metrics)
    v=pd.read_csv('top100.csv').set_index('id')
    own=f[f.selected==f.tested].set_index('id')
    np.testing.assert_allclose(own.loc[v.index,metrics],v[metrics],atol=1e-7,equal_nan=True)
    f.to_csv('tables/transfer.csv',index=False,float_format='%.7g')
    cross=f[f.selected!=f.tested]
    summary=cross.groupby('id').agg(median_return=('return_pct','median'),profitable=('return_pct',lambda x:(x>0).sum()),median_sharpe=('sharpe','median'))
    summary.to_csv('tables/transfer_summary.csv')
    print(summary.loc[v.index].head(),(summary.profitable>=8).sum(),cross.return_pct.median())
if __name__=='__main__':transfer()
