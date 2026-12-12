import pandas as pd, numpy as np, sys, math
r=pd.read_csv("sample_r.csv"); print(len(r), r.ok.sum())
mr=pd.read_parquet('C:/Projects/journal-issue1/recompute/cochrane-modern-re/outputs/new/method_results.parquet')
fl=pd.read_parquet('C:/Projects/journal-issue1/recompute/cochrane-modern-re/outputs/new/flips.parquet')
dl=mr[mr.method=='DL'].set_index('ma_id'); rh=mr[mr.method=='REML_HKSJ_PI'].set_index('ma_id'); fl=fl.set_index('ma_id')
r=r[r.ok].copy()
r['t1']=((r.dl_lo>0)|(r.dl_hi<0))!=((r.re_lo>0)|(r.re_hi<0))
r['t2']=(r.dl_est>0)!=(r.re_est>0)
r['p_t1']=r.ma_id.map(fl.tier1_sig_flip); r['p_t2']=r.ma_id.map(fl.tier2_direction_flip); r['p_t3']=r.ma_id.map(fl.tier3_mid_flip)
for c,p in (('dl_est',dl.estimate),('re_est',rh.estimate),('re_lo',rh.ci_lo),('re_hi',rh.ci_hi),('dl_lo',dl.ci_lo)):
    r['d_'+c]=(r[c]-r.ma_id.map(p)).abs()
print(r[[c for c in r if c.startswith('d_')]].max())
print("t1 agree",(r.t1==r.p_t1).sum(),len(r),"t2 agree",(r.t2==r.p_t2).sum())
print(r[(r.t1!=r.p_t1)|(r.t2!=r.p_t2)][['ma_id','k','dl_lo','dl_hi','re_lo','re_hi','t1','p_t1','d_re_lo']])
# tier3
sys.path.insert(0,'C:/Projects/journal-issue1/recompute/cochrane-modern-re')
import yaml
mid=yaml.safe_load(open('C:/Projects/journal-issue1/recompute/cochrane-modern-re/data/mid_lookup.yaml'))
print(type(mid), list(mid)[:3] if isinstance(mid,dict) else '')
r.to_pickle("r.pkl")
print("sample size",len(r), "t1 flips mine",r.t1.sum(),"pipe",r.p_t1.sum(),"t2 mine",r.t2.sum(),"pipe",r.p_t2.sum())
print("tier3 pipeline values in sample",r.p_t3.value_counts(dropna=False).to_dict())
