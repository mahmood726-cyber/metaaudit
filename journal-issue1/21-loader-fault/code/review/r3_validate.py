import pandas as pd, numpy as np
df=pd.read_pickle("all.pkl")
num=['Analysis.group','Analysis.number','GIV.Mean','GIV.SE','Experimental.mean','Experimental.SD','Experimental.cases','Experimental.N','Control.mean','Control.SD','Control.cases','Control.N','O.E','Variance','Mean']
for c in num: df[c]=pd.to_numeric(df[c],errors='coerce')
A=pd.read_pickle("A.pkl"); m=pd.read_pickle("m.pkl")
df=df.merge(A[['rev','grp','num','t']].rename(columns={'grp':'Analysis.group','num':'Analysis.number'}),on=['rev','Analysis.group','Analysis.number'])
df=df.merge(m[['rev','num','ot']].drop_duplicates().rename(columns={'num':'Analysis.number'}),on=['rev','Analysis.number'])
d=df[df.Mean.notna()].copy()
print(len(d), d.groupby(['rev','Analysis.group','Analysis.number']).ngroups)
def close(x,y): return np.isclose(x,y,rtol=1e-4,atol=1e-6)
a=d['Experimental.cases'];n1=d['Experimental.N'];c=d['Control.cases'];n2=d['Control.N']
zero=(a==0)|(c==0)|(a==n1)|(c==n2)
cc=np.where(zero,0.5,0.0)
A_=a+cc;B_=n1-a+cc;C_=c+cc;D_=n2-c+cc
OR=(A_*D_)/(B_*C_); RR=(A_/(n1+2*cc))/(C_/(n2+2*cc)); RD=a/n1-c/n2
peto=np.exp(d['O.E']/d['Variance'])
bm=close(d.Mean,OR)|close(d.Mean,RR)|close(d.Mean,RD)|close(d.Mean,peto)
# per-analysis best measure: single measure
d['k']=d.groupby(['rev','Analysis.group','Analysis.number']).ngroup()
def best(cols):
    M=pd.DataFrame(cols); M['k']=d.k.values
    return M.groupby('k').sum().max(axis=1)  # rows matched per analysis under best measure
bin_meas={'OR':close(d.Mean,OR),'RR':close(d.Mean,RR),'RD':close(d.Mean,RD),'Peto':close(d.Mean,peto)}
m1,s1,m2,s2=d['Experimental.mean'],d['Experimental.SD'],d['Control.mean'],d['Control.SD']
MD=m1-m2
sp=np.sqrt(((n1-1)*s1**2+(n2-1)*s2**2)/(n1+n2-2)); J=1-3/(4*(n1+n2-2)-1)
SMD=MD/sp*J
cont_meas={'MD':close(d.Mean,MD),'SMD':close(d.Mean,SMD)}
g=d['GIV.Mean']
giv_meas={'raw':close(d.Mean,g),'exp':close(d.Mean,np.exp(g))}
def rule_rate(typecol):
    res={}
    tot={};mt={}
    for t,meas in (('bin',bin_meas),('cont',cont_meas),('giv',giv_meas)):
        mask=(d[typecol]==t).values
        M=pd.DataFrame({k:v&mask for k,v in meas.items()}); M['k']=d.k.values
        per=M.groupby('k').sum().max(axis=1)
        nrows=pd.Series(mask,index=d.index).groupby(d.k).sum()
        res[t]=(per.sum(),nrows.sum())
    return res
d['t2']=d.t.replace({'other':'giv'}); d['ot2']=d.ot
r=rule_rate('t2'); print("new",r, sum(v[0] for v in r.values())/sum(v[1] for v in r.values()))
r2=rule_rate('ot2'); print("old",r2, sum(v[0] for v in r2.values())/sum(v[1] for v in r2.values()))
# old rule by true type
for t in ['bin','cont','giv']:
    sub=d[d.t2==t]
    print(t,len(sub))
d.to_pickle("d.pkl")
