import pyreadr, glob, numpy as np, pandas as pd, pickle
fs=sorted(glob.glob("C:/Projects/Pairwise70/data/*.rda"))
print(len(fs))
D=[]
for f in fs:
    d=list(pyreadr.read_r(f).values())[0].copy(); d["rev"]=f.split("\\")[-1].split("/")[-1]; D.append(d)
print(D[0].columns.tolist())
df=pd.concat(D,ignore_index=True); print(len(df))
df.to_pickle("all.pkl")
