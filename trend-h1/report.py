import pandas as pd,numpy as np,os
from pathlib import Path
os.chdir(Path(__file__).parent)
def table(f):
 return '<div class="scroll">'+f.to_html(index=False,float_format=lambda x:f'{x:.3f}',na_rep='—')+'</div>'
def plot(s,title,desc):
 a=s.dropna();lo=a.min();hi=a.max()
 X=lambda i:60+800*i/max(1,len(s)-1)
 Y=lambda v:170-145*(v-lo)/max(1e-10,hi-lo)
 pts=' '.join(f'{X(i)},{Y(v)}' for i,v in enumerate(s) if pd.notna(v))
 h=f'<article><b>{title}</b><svg viewBox="0 0 910 210">'
 for v in np.linspace(lo,hi,4):
  h+=f'<path d="M60 {Y(v)}h800" stroke="#d7e3ed"/><text x="1" y="{Y(v)+4}">{v:.2f}</text>'
 for i in np.unique(np.linspace(0,len(s)-1,6).astype(int)):
  h+=f'<text x="{X(i)}" y="195" text-anchor="middle">{s.index[i]}</text>'
 h+=f'<polyline points="{pts}" stroke="#007974" stroke-width="2.5" fill="none"/>'
 for i,v in enumerate(s):
  if pd.notna(v):h+=f'<circle cx="{X(i)}" cy="{Y(v)}" r="{3 if len(s)<50 else 1.5}" fill="#007974"><title>{s.index[i]} · {v:.4f}</title></circle>'
 return h+'</svg>'+desc+'</article>'
def heat(a,label,reverse=False,compact=False):
 low,high=np.nanpercentile(a,[5,95])
 out=f'<h3>{label}</h3><div class="scroll"><table><tr><th>↓ / →</th>'+''.join(f'<th>{v}</th>' for v in a.columns)+'</tr>'
 for i,row in a.iterrows():
  out+=f'<tr><th>{i}</th>'
  for j,v in row.items():
   if pd.isna(v):out+='<td>—</td>';continue
   q=np.clip((v-low)/(high-low+1e-10),0,1)
   if reverse:q=1-q
   color=f'hsl({12+158*q:.0f},55%,{88-19*abs(2*q-1):.0f}%)'
   out+=f'<td style="background:{color}" title="{i} / {j} · {v:.4f}">'+('' if compact else f'{v:.3f}')+'</td>'
  out+='</tr>'
 return out+'</table></div>'
h="""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>MOEX • Пробой Боллинджера</title><style>
body{background:#f1f5f8;color:#142e40;font:16px/1.5 Segoe UI,Arial;margin:auto;padding:3%;max-width:1180px}h1{font-size:clamp(28px,4vw,48px);line-height:1.1}h2{margin-top:42px}article,details,.scroll{background:white;border-radius:10px;padding:14px;margin:12px 0}article{break-inside:avoid}svg{display:block;width:100%;font-size:13px;fill:#365164}summary{cursor:pointer;color:#006661;font-weight:bold}.scroll{overflow:auto;max-height:620px}table{border-collapse:collapse;white-space:nowrap;font:13px monospace}td,th{padding:6px;text-align:right;border:1px solid #eef2f6}th{position:sticky;top:0;background:#16384a;color:white}th:first-child{left:0;z-index:1}tr:nth-child(even){background:#f3f7fa}small{color:#05746c;font-weight:bold}a{color:#02615f}</style>
<small>МОСКОВСКАЯ БИРЖА　 /　 TQBR　 /　 H1　 /　 2024–2025</small>
<h1>Пробой полос Боллинджера</h1>
<article><b>Проверка на 2025 год не подтвердила преимущество.</b> Все четыре варианта с фильтром флэта потеряли деньги. Лидер по Шарпу в 2024 году (2 и 4 ATR) перешёл с +15,86% на −9,57%. Из ста каналов без стопов с положительным порогом прибыль сохранили 10. Медиана составила −2,62%.</article>
<a href="#rules">Методика</a>　 <a href="#sens">Чувствительность</a>　 <a href="#risk">Стопы и цели</a>
<p>Строки 0–3 означают выход при потере тренда, фиксированные проценты, ATR и касание средней. EMA = 0 обозначает SMA, EMA = 1 обозначает экспоненциальную среднюю. Проценты указаны для ret (доходность), dd (просадка), win (доля побед), ev (средний результат сделки) и slope (порог). Positive и active показывают число прибыльных и торговавшихся бумаг.</p>"""
for path,title in [(Path('strict'),'Фильтр от 0,5%'),(Path('.'),'Контрольная группа с нулевым порогом')]:
 h+='<h2>'+title+'</h2>'
 for file,label in [('oos','Проверка • 2025'),('train','Обучение • 2024'),('stress','Проверка • двойные расходы')]:
  f=pd.read_csv(path/(file+('_marked' if file!='stress' else '')+'.csv'))
  h+='<b>'+label+'</b>'+table(f)
 h+='<details><summary>Результаты по бумагам за 2025 год</summary>'+table(pd.read_csv(path/'oos_assets.csv'))+'</details>'
 for j in range(4):
  s=pd.read_csv(path/f'2025_{j}.csv',index_col=0).nav
  h+=plot((s-1)*100,['Потеря тренда','Фиксированные уровни','ATR','Средняя линия'][j]+' • 2025, %','Линия показывает, как менялись исходные 100 рублей. Значение −5 означает, что осталось 95 рублей.')
h+='<h2 id="rules">Как устроена проверка</h2>'+Path('method.txt').read_text(encoding='utf8').replace(chr(10),'<br>')
h+='<h2 id="sens">Что меняется при настройке канала</h2>Медианы за 2024 год по вариантам со 100 сделками и 10 активными бумагами или больше. Состав групп различается. На графиках редкие точки соединены. На картах бирюзовый цвет лучше, оранжевый хуже, прочерк означает отсутствие оценки. Шкала своя у каждой карты, насыщение на 5-м и 95-м процентилях.'
f=pd.read_csv('channel.csv')
f=f[(f.trades>=100)&(f.active>=10)]
labels={'period':'Период, свечей','k':'Множитель σ','slope':'Порог наклона, %','ema':'Тип средней'}
desc={'period':'Чем правее, тем больше свечей помнит средняя.','k':'Чем правее, тем дальше границы от средней.','slope':'Чем правее, тем круче должна идти средняя.','ema':'Слева SMA, справа EMA, которая сильнее учитывает свежие цены.'}
ms={'pf':('Profit Factor','Если число равно 1,5, на рубль потерь приходится полтора рубля выигрышей. Больше лучше.'),'dd':('Max Drawdown, %','Падение с вершины до следующего дна. Чем ниже, тем меньше пришлось потерять по пути.'),'sharpe':('Шарп','Показывает, сколько заработали с учётом колебаний. Чем выше, тем лучше. Минус означает отрицательный средний день.')}
for col in labels:
 g=f.groupby(col)[list(ms)].median()
 g.to_csv('by_'+col+'.csv')
 for key,(title,ex) in ms.items():
  h+=plot(g[key],labels[col]+' × '+title,desc[col]+' '+ex)
for x,y in [('period','k'),('period','slope'),('k','slope')]:
 h+=f'<details><summary>{labels[x]} ↓ × {labels[y]} →</summary>'
 for key,(title,ex) in ms.items():
  a=f.pivot_table(index=x,columns=y,values=key,aggfunc='median')
  h+=heat(a,title,key=='dd')+ex
 h+='</details>'
h+='<h2 id="risk">Стопы и цели • 2024</h2>Строки показывают стоп, столбцы — цель. В ячейках медиана по 100 каналам. RR показывает отношение цели к риску на старте. Досрочный выход и гэпы меняют фактическое соотношение.'
rr=[]
for path,label in [(Path('strict'),'С фильтром'),(Path('.'),'Контроль')]:
 for mode,unit in [(1,'%'),(2,'ATR')]:
  a=pd.read_csv(path/f'mode{mode}.csv')
  h+=f'<details><summary>{label} • {unit}</summary>'
  for key,title in [('ret','Доходность, %'),('sharpe','Шарп'),('ev','Среднее на сделку, %')]:
   u=a.pivot_table(index='sl',columns='tp',values=key,aggfunc='median')
   u.to_csv(path/f'm{mode}_{key}.csv')
   h+=heat(u,title)
  for v in [1,1.5,2,3]:
   b=a[np.isclose(a.tp,v*a.sl)]
   rr.append([label,unit,v,len(b),*b[['ret','sharpe','ev']].median()])
  h+='</details>'
r=pd.DataFrame(rr,columns=['Группа','Шаг в','RR','Вариантов','Доход, %','Шарп','Сделка, %'])
r.to_csv('rr.csv',index=False)
h+=table(r)
Path('report.html').write_text(h,encoding='utf8')
