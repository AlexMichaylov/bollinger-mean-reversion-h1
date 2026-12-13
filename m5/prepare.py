from chain import *
Path('cache').mkdir(exist_ok=True)
for root in roots:
 z=chain(root)
 z=z[~z.exit].copy()
 z['block']=((z.contract=='VBZ4') & (z.contract.shift()=='VBU4')).cumsum()
 z['last']=z.contract!=z.contract.shift(-1)
 z.to_parquet('cache/'+root+'.parquet')
 print(root,len(z),z.groupby('contract').close.pct_change().abs().max(),flush=True)
