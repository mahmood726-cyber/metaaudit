import sys,types,pandas as pd,numpy as np
from pathlib import Path
sys.modules.setdefault("pytest", types.ModuleType("pytest"))
src=open("run_mem_orig.py",encoding="utf-8").read()
m=types.ModuleType("m"); m.__file__=str(Path("run_mem_orig.py").resolve()); exec(compile(src,m.__file__,"exec"),m.__dict__)
R=Path("C:/Projects/mem-ecosystem-model/data")
pv=pd.read_csv(R/"mem_velocity_full.csv"); pdc=pd.read_csv(R/"mem_decay_full.csv")
subset=set(pv.review.str.replace(".rds",".rda",regex=False))
V=[];D=[]
for f in sorted(Path("C:/Projects/Pairwise70/data").glob("*.rda")):
    if f.name in subset:
        v,d=m.process_review(f); V+=v; D+=d
V=pd.DataFrame(V);D=pd.DataFrame(D); print(len(V),len(pv),len(D),len(pdc))
k=lambda d:set(zip(d.review.str.replace(r"\.rd[sa]$","",regex=True),d.analysis.astype(str)))
print(k(V)==k(pv),k(D)==k(pdc))
a=D.assign(review=D.review.str.replace(r"\.rd[sa]$","",regex=True),analysis=D.analysis.astype(str))
b=pdc.assign(review=pdc.review.str.replace(r"\.rd[sa]$","",regex=True),analysis=pdc.analysis.astype(str))
x=a.merge(b,on=["review","analysis"],suffixes=("_n","_p")); print(len(x), (pd.to_numeric(x.final_effect_n)-pd.to_numeric(x.final_effect_p)).abs().max())
dr=pd.to_numeric(D.decay_ratio,errors='coerce'); ne=dr[dr.notna()&(dr<=10)]
print(ne.median(),(ne<1).mean())
