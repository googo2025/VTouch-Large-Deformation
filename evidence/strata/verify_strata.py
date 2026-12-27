"""Validate and summarize existing per-recording tables. No weights or external observations required."""
from pathlib import Path
import numpy as np
import pandas as pd
if not __debug__:raise RuntimeError('Use Python without -O')
P=Path(__file__).resolve().parent
def read(k):return pd.read_csv(P/(k+'.csv'))
d=read('strata_by_video');s=read('strata_summary')
p=read('peaks_by_video');audit=read('alignment')
assert len(s)==12 and len(d)==132 and len(audit)==len(p)==33
assert not d.duplicated(['j','split','band']).any()
assert audit.mean_diff.abs().max()<.00005
assert (audit.guarded==0).all()
assert d.groupby(['band','j']).n.nunique().eq(1).all()
assert d.groupby(['band','j']).frames.nunique().eq(1).all()
assert d.groupby('split').j.nunique().eq(11).all()
assert set(p.j)==set(audit.j)==set(d.j)
assert d.query("band=='all'").groupby('split').n.sum().eq(816083).all()
assert p.groupby('j').teacher_peak.nunique().eq(1).all()
for k in ['n','epe_sum','normal_abs_sum','normal_signed_sum']:
 total=d.query("band=='all'").set_index(['split','j'])[k].sort_index()
 partial=d.query("band!='all'").groupby(['split','j'])[k].sum().sort_index()
 np.testing.assert_allclose(total,partial,atol=1e-6)
records=sorted(d.j.unique())
rng=np.random.default_rng(20261228)
ix=rng.integers(0,11,size=(15000,11))
def metric(k,method,x,n,paired=False):
 a=np.asarray(x);b=np.asarray(n)
 mean=a.sum()/b.sum();samples=a[ix].sum(1)/b[ix].sum(1)
 lo,hi=np.quantile(samples,[.025,.975])
 out.append(dict(metric=k,comparison=method,n_recordings=len(records),n=int(b.sum()),estimate=mean,
   equal_recording=np.mean(a/b),lo=lo,hi=hi,n_positive=(a>0).sum()if paired else None))
out=[]
for band in s.band.unique():
 for name,key in [('epe_mm','epe_sum'),('normal_mae_mm','normal_abs_sum'),('normal_bias_mm','normal_signed_sum')]:
  vals={}
  for sp in ['record','station','angle']:
   r=d[(d.band==band)&(d.split==sp)].set_index('j').loc[records]
   val=r[key].values
   den=r['n'].values
   vals[sp]=val
   metric(band+'_'+name,sp,val,den)
   exp=s[(s.band==band)&(s.split==sp)].iloc[0]
   np.testing.assert_allclose(out[-1]['estimate'],exp[name],atol=1e-9)
  for sp in ['station','angle']:
   metric(band+'_'+name,sp+'_minus_record',vals[sp]-vals['record'],den,True)
for key in ['abs_peak','abs_at_teacher_peak','epe_at_teacher_peak']:
 for sp in ['record','station','angle']:
  r=p[p.split==sp].set_index('j').loc[records]
  metric(key,sp,r[key].values,np.ones(len(records)))
df=pd.DataFrame(out)
df.to_csv(P/'recording_intervals.csv',index=False,float_format='%.12g',encoding='utf-8-sig')
print(df.query("metric in ['ge_0.5_epe_mm','abs_peak','ge_0.5_normal_mae_mm','ge_0.5_normal_bias_mm']").round(5).to_string(index=False))
