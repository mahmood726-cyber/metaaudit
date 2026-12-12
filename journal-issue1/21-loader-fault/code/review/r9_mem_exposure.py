import pandas as pd, numpy as np, glob, pyreadr, os
A=pd.read_pickle("A.pkl")
pdc=pd.read_csv("C:/Projects/mem-ecosystem-model/data/mem_decay_full.csv")
print(pdc.analysis.str.split('::').str[1].value_counts().head(5).to_dict())
has={}
for f in glob.glob("C:/Projects/Pairwise70/data/*.rda"):
    d=list(pyreadr.read_r(f).values())[0]; has[os.path.basename(f)]=('Subgroup.number' in d.columns)
print(sum(has.values()),len(has))
df=pd.read_pickle("all.pkl")
df['Analysis.number']=pd.to_numeric(df['Analysis.number']); df['Analysis.group']=pd.to_numeric(df['Analysis.group'])
hs=df.rev.map(has)
sg=pd.to_numeric(df['Subgroup.number'],errors='coerce')
df['sg']=np.where(~hs,'overall',sg.map(lambda v:'nan' if pd.isna(v) else str(float(v))))
df['gid']=df['Analysis.number'].astype(int).astype(str)+'::'+df['sg']
df['review']=df.rev.str.replace('.rda','.rds')
ty=A.assign(review=A.rev.str.replace('.rda','.rds'),Analysis_group=A.grp,Analysis_number=A.num)
df=df.merge(ty[['review','Analysis_group','Analysis_number','t']],left_on=['review','Analysis.group','Analysis.number'],right_on=['review','Analysis_group','Analysis_number'])
df['nb']=(df.t!='bin')
g=df.groupby(['review','gid']).agg(ng=('Analysis.group','nunique'),nonbin=('nb','max'))
x=pdc.merge(g,left_on=['review','analysis'],right_index=True,how='left')
nb=x.nonbin.fillna(False).astype(bool)
print(len(x),x.ng.isna().sum(),(x.ng>1).sum(),nb.sum(),((x.ng==1)&~nb).sum())
