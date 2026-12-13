from engine import *
from functools import lru_cache
load=lru_cache(None)(load)
ink='#142f4b'
green='#007965'
red='#bc4434'
blue='#2975b0'
gold='#b16b00'

def draw(r):
    path=Path(r.path)
    b=load(r.root)
    a=indicators(b,r.ma,r.period)
    t=pd.read_csv(path/'trades.csv',parse_dates=['entry','exit'])
    v=t[t['sample']=='validation']
    q=pd.read_csv(path/'equity.csv').query("sample=='validation'")
    s=['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="864" viewBox="0 0 1040 864"><rect width="100%" height="100%" fill="white"/><g font-family="Arial, sans-serif">']
    def label(x,y,z,c=ink,size=14):
        s.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}">{z}</text>')
    def line(x,y,c,w=1.6,dash=''):
        points=' '.join(f'{round(xx)},{round(yy)}' for xx,yy in zip(x,y))
        s.append(f'<polyline points="{points}" stroke="{c}" stroke-width="{w}" fill="none" stroke-dasharray="{dash or "none"}"/>')
    label(26,35,f'№ {r.rank}    /    {r.root}    ·    {r.ma} {r.period}    ·    ±{r.k:g}σ    ·    наклон ≤ {r.slope:g}%    /    2024',ink,22)
    label(26,62,f'Итог {r.return_pct:+.2f}%     •     Шарп {r.sharpe:.2f}     •     Просадка {r.maxdd_pct:.2f} п.п.     •     {r.trades} сделок')
    for y,vals,title,color in [(106,q.equity,'Капитал от 100',green),(268,q.dd_pp,'Просадка, п.п.',red)]:
        label(27,y-11,title)
        hi,lo=vals.max(),vals.min()
        for value in (hi,(hi+lo)/2,lo):
            py=y+105*(hi-value)/max(1e-8,hi-lo)
            label(23,py+5,f'{value:.2f}',ink,12)
            line([80,630],[py]*2,'#d7e0e9',1)
        line(np.linspace(80,630,len(vals)),y+105*(hi-vals)/max(1e-8,hi-lo),color)
        label(80,y+124,q.day.iloc[0],ink,12)
        label(554,y+124,q.day.iloc[-1],ink,12)
    label(685,95,'Сделки по результату, %')
    count,edges=np.histogram(v.net_pct,bins=12)
    for i,n in enumerate(count):
        h=210*n/max(1,count.max())
        x=685+i*26
        color=red if edges[i+1]<=0 else green if edges[i]>=0 else gold
        s.append(f'<rect x="{x}" y="{344-h}" width="23" height="{h}" fill="{color}"/>')
        if n:label(x,338-h,n,ink,12)
    label(685,366,f'{edges[0]:.2f}%')
    label(940,366,f'{edges[-1]:.2f}%')
    label(685,392,'Охра — интервал, включающий ноль',gold,12)
    for k in range(2):
        x0=65+514*k
        good=(t.net_pct>0 if k==0 else t.net_pct<0)
        sel=t[good & (t['sample']=='validation')]
        if sel.empty:sel=t[good]
        if sel.empty:
            label(x0,500,'Нет сделок такого знака')
            continue
        row=sel.iloc[0]
        i,j=b.index.get_loc(row.entry),b.index.get_loc(row.exit)
        left,right=max(0,i-12),min(len(a)-1,j+6)
        factor=b.factor.iloc[i]
        data=a[left:right+1]/factor
        mid=data[:,4]
        lines=[mid-r.k*data[:,5],mid+r.k*data[:,5],mid,data[:,3]]
        if r.tp==0:
            goal=a[i-1:j,4]/factor
        else:goal=np.full(j-i+1,row.target_at_exit)
        pool=np.r_[*lines,row.stop,goal,row.entry_px,row.exit_px]
        low,high=np.nanmin(pool),np.nanmax(pool)
        def Y(x):return 720-205*(x-low)/max(1e-10,high-low)
        X=np.linspace(x0,x0+422,len(mid))
        label(x0,446,f'{row.contract}   {row.side}    {row.net_pct:+.3f}%    ·    {row.reason}',green if k==0 else red,17)
        label(x0,473,f'{row.entry:%d.%m.%Y %H:%M} → {row.exit:%d.%m.%Y %H:%M} МСК',ink,13)
        for val in (low,high):
            label(x0,Y(val)-6,f'{val:.6g}',ink,12)
            line([x0,x0+422],[Y(val)]*2,'#d7e0e9',1)
        for vals,col in zip(lines,[blue,blue,gold,ink]):
            ok=np.isfinite(vals)
            line(X[ok],Y(vals[ok]),col,1.8 if col==ink else 1.2)
        ix=X[i-left:j-left+1]
        span=[ix[0]-5,ix[-1]+5]
        if np.isfinite(row.stop):line(span,[Y(row.stop)]*2,red,2,'5 3')
        line([span[0],*ix,span[1]],Y(np.r_[goal[0],goal,goal[-1]]),green,2,'4 2')
        for xx,yy,c,rad in [(ix[0],Y(row.entry_px),blue,6),(ix[-1],Y(row.exit_px),red,4)]:
            s.append(f'<circle cx="{xx}" cy="{yy}" r="{rad}" fill="white" stroke="{c}" stroke-width="3"/>')
        label(x0,750,f'Вход {row.entry_px:.6g}   Выход {row.exit_px:.6g}   '+('IS' if row['sample']=='train' else 'Проверка 2024'))
    label(25,794,'Цена закрытия — тёмная линия. Границы — голубые, средняя — охра. Кольца показывают вход (синий) и выход (красный).')
    label(25,822,'Пунктир — цель (зелёная) и стоп (красный, если задан). Каждый шаг по горизонтали — один пятиминутный бар.')
    label(25,847,'Примеры — первые прибыльная и убыточная сделки 2024 года. Если нужного знака нет, показан пример из IS.',ink,13)
    (path/'chart.svg').write_text(''.join(s)+'</g></svg>',encoding='utf-8')
if __name__=='__main__':
    for r in pd.read_csv('top100.csv').itertuples():draw(r)


