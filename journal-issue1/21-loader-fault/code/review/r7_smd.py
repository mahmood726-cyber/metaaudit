import pandas as pd, numpy as np
d=pd.read_pickle("d.pkl")
def close(x,y): return np.isclose(x,y,rtol=1e-4,atol=1e-6)
n1=d['Experimental.N'];n2=d['Control.N'];m1,s1,m2,s2=d['Experimental.mean'],d['Experimental.SD'],d['Control.mean'],d['Control.SD']
MD=m1-m2; sp=np.sqrt(((n1-1)*s1**2+(n2-1)*s2**2)/(n1+n2-2)); J=1-3/(4*(n1+n2-2)-1)
d['isMD']=close(d.Mean,MD); d['isSMD']=close(d.Mean,MD/sp*J)
c=d[d.t=='cont']
g=c.groupby(['rev','Analysis.group','Analysis.number']).agg(md=('isMD','sum'),smd=('isSMD','sum'),n=('isMD','size')).reset_index()
g['meas']=np.where(g.smd>g.md,'SMD','MD'); 
g['ma_id']=g.rev.str.replace('.rda','',regex=False)+'__G'+g['Analysis.group'].astype(int).astype(str)+'A'+g['Analysis.number'].astype(int).astype(str)
print(g.meas.value_counts().to_dict(), ((g.md==g.n)&(g.smd==g.n)).sum())
fl=pd.read_parquet('C:/Projects/journal-issue1/recompute/cochrane-modern-re/outputs/new/flips.parquet'); fl=fl[fl.reason_code=='']
x=fl.merge(g[['ma_id','meas']],on='ma_id')
for m,s in x.groupby('meas'): print(m,len(s),s.tier1_sig_flip.sum(),round(100*s.tier1_sig_flip.mean(),1))
tot=len(fl);smd=(x.meas=='SMD').sum(); sf=x[x.meas=='SMD'].tier1_sig_flip.sum()
print("excluding SMD:",(fl.tier1_sig_flip.sum()-sf),tot-smd,round(100*(fl.tier1_sig_flip.sum()-sf)/(tot-smd),1))
