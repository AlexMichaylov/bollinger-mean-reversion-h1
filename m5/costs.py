"""Reprice the same executions. Fee measured in basis points per side."""
from engine import *
def summary(trades,net):
    turnover=(1+trades.exit_px/trades.entry_px).sum()
    one=turnover*.01
    gross=net+one
    return [gross,gross-.5*one,net,net-one,net-4*one,gross/one if one else np.nan]

columns=['gross','half_bp','one_bp','two_bp','five_bp','break_even_bps']
def previous():
    trials=[]
    for root,x in pd.read_csv('h1_on_m5.csv').groupby('root'):
        b=load(root)
        lo,hi=segment(b,False)
        for r in x.itertuples():
            a=indicators(b,r.ma,r.period)
            ev=events(a,lo,hi,r.k)
            buf=np.empty((len(ev),9))
            stats,_=sim(a,lo,hi,ev,r.slope,r.mode,r.sl,r.tp,buf,True)
            np.testing.assert_allclose(stats[0],r.return_pct_m5,atol=1e-6)
            orders=pd.DataFrame(buf[:int(stats[7]),3:5],columns=['entry_px','exit_px'])
            trials.append((r.id,r.root,*summary(orders,stats[0])))
    df=pd.DataFrame(trials,columns=['id','root']+columns)
    df.to_csv('costs_original.csv',index=False,float_format='%.8g')
    print(df.query('id==37').to_string(index=False),df[columns].median(),(df.gross>0).sum())
def optimized():
    trials=[]
    for r in pd.read_csv('top100.csv').itertuples():
        t=pd.read_csv(Path(r.path)/'trades.csv').query("sample=='validation'")
        trials.append((r.id,r.root,*summary(t,r.return_pct)))
    df=pd.DataFrame(trials,columns=['id','root']+columns)
    df.to_csv('costs_m5.csv',index=False,float_format='%.8g')
    print(df.head(2),df[columns].median(),(df[columns]>0).sum())
if __name__=='__main__':
    previous()
    optimized()
