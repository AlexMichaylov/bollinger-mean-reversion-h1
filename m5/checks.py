from engine import *
import xml.etree.ElementTree as ET

def check():
    for root in roots:
        b=load(root)
        for ma in ['SMA','EMA']:
            a=indicators(b,ma,63)
            lo,hi=segment(b,True)
            np.testing.assert_allclose(a[:hi],indicators(b.iloc[:hi],ma,63),equal_nan=True)
            small=events(a[:hi],lo,hi,2.1)
            np.testing.assert_array_equal(small,events(a,lo,hi,2.1))
    # Synthetic re-entry. Both barriers touched on entry, stop takes priority.
    x=np.zeros((8,11))
    x[:,9]=np.arange(8)
    x[:,:4]=100.
    x[:,4]=101.
    x[:,5]=1.
    x[1,3]=98.
    ev=events(x,0,8,2.)
    assert ev.tolist()==[3]
    x[3,1:3]=[102.,98.]
    buf=np.zeros((1,9))
    res,d=sim(x,0,8,ev,.5,1,1.,1.,buf,True)
    assert buf[0,8]==1 and buf[0,4]==99
    np.testing.assert_allclose(res[0],-1.0199)
    x[3,1:3]=[100.,100.]
    x[4,0]=96.
    sim(x,0,8,ev,.5,1,1.,1.,buf,True)
    assert buf[0,4]==96.
    x[2,6]=1.
    assert sim(x,0,8,ev,.5,1,1.,1.,buf,True)[0][7]==0
    print('Проверены 16 рынков, 2 типа средней, приоритет стопа, гэп и запрет входа в тренде.')

def verify():
    ranking=pd.read_csv('top100.csv')
    assert len(ranking)==ranking.id.nunique()==100
    for r in ranking.itertuples():
        p=Path(r.path)
        ET.parse(p/'chart.svg')
        t=pd.read_csv(p/'trades.csv')
        q=pd.read_csv(p/'equity.csv')
        assert t.exit.max()<'2025' and t.entry.min()>='2020'
        for part,prefix in [('train','train_'),('validation','')]:
            s=t[t['sample']==part]
            d=q[q['sample']==part]
            ret=getattr(r,prefix+'return_pct')
            assert len(s)==getattr(r,prefix+'trades')
            v=(s.exit_px/s.entry_px-1)*np.where(s.side=='LONG',1,-1)-.0001*(1+s.exit_px/s.entry_px)
            np.testing.assert_allclose(v*100,s.net_pct,atol=2e-6)
            np.testing.assert_allclose([s.net_pct.sum(),d.equity.iloc[-1]-100],[ret,ret],atol=2e-6)
    print('100 папок проверено. Цены, журнал, капитал и итоговые таблицы согласованы.')

if __name__=='__main__':
    check()
    verify()
