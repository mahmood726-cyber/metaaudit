import pandas as pd, numpy as np, sys
df=pd.read_pickle("all.pkl"); A=pd.read_pickle("A.pkl")
num=['Analysis.group','Analysis.number','GIV.Mean','GIV.SE','Experimental.mean','Experimental.SD','Experimental.cases','Experimental.N','Control.mean','Control.SD','Control.cases','Control.N']
for c in num: df[c]=pd.to_numeric(df[c],errors='coerce')
df['stem']=df.rev.str.replace('.rda','',regex=False)
df['ma_id']=df.stem+'__G'+df['Analysis.group'].astype(int).astype(str)+'A'+df['Analysis.number'].astype(int).astype(str)
fl=pd.read_parquet('C:/Projects/journal-issue1/recompute/cochrane-modern-re/outputs/new/flips.parquet')
fl=fl[fl.reason_code==''].copy()
rng=np.random.default_rng(7)
ty=A.assign(ma_id=A.rev.str.replace('.rda','',regex=False)+'__G'+A.grp.astype(int).astype(str)+'A'+A.num.astype(int).astype(str))[['ma_id','t']]
fl=fl.merge(ty,on='ma_id')
sel=[]
f1=fl[fl.tier1_sig_flip==True]; f0=fl[fl.tier1_sig_flip==False]
sel+=list(rng.choice(f1.ma_id,25,replace=False))
sel+=list(rng.choice(f0.ma_id,30,replace=False))
sel+=list(fl[fl.tier2_direction_flip==True].ma_id.sample(8,random_state=1))
sel+=list(fl[fl.tier3_mid_flip==True].ma_id.sample(8,random_state=1))
sel+=list(fl[fl.tier3_mid_flip==False].ma_id.sample(8,random_state=1))
sel=list(dict.fromkeys(sel)); print(len(sel), fl[fl.ma_id.isin(sel)].t.value_counts().to_dict())
d=df[df.ma_id.isin(sel)].copy()
t=d.ma_id.map(ty.set_index('ma_id').t).replace({'other':'giv'})
out=[]
for ma,s in d.groupby('ma_id'):
    tt=t[s.index[0]]
    if tt=='bin':
        a=s['Experimental.cases'].values;n1=s['Experimental.N'].values;c=s['Control.cases'].values;n2=s['Control.N'].values
        A_,B_,C_,D_=a,n1-a,c,n2-c
        z=(A_==0)|(B_==0)|(C_==0)|(D_==0); cc=np.where(z,.5,0)
        A_,B_,C_,D_=A_+cc,B_+cc,C_+cc,D_+cc
        yi=np.log(A_*D_/(B_*C_)); vi=1/A_+1/B_+1/C_+1/D_
    elif tt=='cont':
        yi=(s['Experimental.mean']-s['Control.mean']).values
        vi=(s['Experimental.SD']**2/s['Experimental.N']+s['Control.SD']**2/s['Control.N']).values
    else:
        yi=s['GIV.Mean'].values; vi=(s['GIV.SE']**2).values
    ok=np.isfinite(yi)&np.isfinite(vi)&(vi>0)
    for y,v in zip(yi[ok],vi[ok]): out.append((ma,tt,y,v))
o=pd.DataFrame(out,columns=['ma_id','t','yi','vi']); o.to_csv("sample.csv",index=False)
print(o.ma_id.nunique())
