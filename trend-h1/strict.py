import test_h1 as t
from test_h1 import pd,np,it,cols,rank,prepare,run,Path,os
t.names,t.args=prepare(2024)
f=pd.read_csv('channel.csv')
best=rank(f[f.slope>0]).head(100);assert len(best)==100
Path('strict').mkdir(exist_ok=True)
os.chdir('strict')
best.to_csv('top100.csv',index=False)
rows=best[cols[:4]].values.tolist()
chosen=[rows[0]+[0,0,0]]
for mode in [1,2,3]:
 pairs=list(it.product(np.arange(1,31)/10,np.arange(1,91)/10)) if mode==1 else (list(it.product(np.arange(1,7)/2,np.arange(1,37)/4)) if mode==2 else [(0,0)])
 f=run([r+[mode,s,v] for r in rows for s,v in pairs],'mode'+str(mode))
 chosen.append(rank(f).iloc[0][cols].tolist())
pd.DataFrame(chosen,columns=cols).to_csv('frozen.csv',index=False)
run(chosen,'train',save=True)
del t.args
os.chdir('..')
t.names,t.args=prepare(2025)
os.chdir('strict')
run(chosen,'oos',save=True)
run(chosen,'stress',.001,True)
run([r+[0,0,0] for r in rows],'stability')
