import pandas as pd, numpy as np
df=pd.read_pickle("all.pkl")
for c in ['Analysis.group','Analysis.number','GIV.Mean','GIV.SE','Experimental.mean','Experimental.SD','Experimental.cases','Experimental.N','Control.mean','Control.SD','Control.cases','Control.N','O.E','Variance','Mean']:
    df[c]=pd.to_numeric(df[c],errors='coerce')
print(df[['Analysis.group','Analysis.number']].isna().sum().tolist())
print("cols all-NaN counts by col:", df.isna().mean().round(3).to_dict())
key=['rev','Analysis.group','Analysis.number']
g=df.groupby(key,sort=False)
print("true analyses",g.ngroups)
okey=['rev','Analysis.number']
print("old groups",df.groupby(okey).ngroups)
# my type rule (own formulation)
def typ(s):
    gm=s['GIV.Mean'].fillna(0); se=s['GIV.SE']
    if ((gm!=0)&(se>0)).any(): return 'giv'
    if (s['Experimental.cases']>0).any() or (s['Control.cases']>0).any(): return 'bin'
    if (s['Experimental.SD']>0).any() or (s['Control.SD']>0).any(): return 'cont'
    if (se>0).any(): return 'giv'
    if (s['Experimental.N']>0).any(): return 'bin'
    return 'other'
# old rule: notna on cases col (columns exist for all files)
def oldtyp(s):
    if s['Experimental.cases'].notna().any(): return 'bin'
    if s['Experimental.mean'].notna().any(): return 'cont'
    if s['GIV.Mean'].notna().any(): return 'giv'
    return 'bin'
A=[]
for k,s in g: A.append((k,len(s),typ(s)))
A=pd.DataFrame([dict(rev=k[0],grp=k[1],num=k[2],n=n,t=t) for k,n,t in A])
O=[]
for k,s in df.groupby(okey,sort=False):
    O.append(dict(rev=k[0],num=k[1],ot=oldtyp(s),ncomp=s['Analysis.group'].nunique(),nrows=len(s)))
O=pd.DataFrame(O)
print(A.t.value_counts().to_dict(), O.ot.value_counts().to_dict())
m=A.merge(O,on=['rev','num'])
m['merged']=m.ncomp>1
m['mis']=m.t!=m.ot
print("misread",m.mis.sum(),"merged",m.merged.sum(),"both",(m.mis&m.merged).sum(),"neither",(~m.mis&~m.merged).sum())
print(pd.crosstab(m.t,m.ot))
print("old groups merging",(O.ncomp>1).sum())
# old rule applied per analysis alone (not merged)
A['ot_alone']=[oldtyp(s) for k,s in g]
print("old rule alone wrong:",(A.t!=A.ot_alone).sum(), pd.crosstab(A.t,A.ot_alone).to_dict())
A.to_pickle("A.pkl"); m.to_pickle("m.pkl")
