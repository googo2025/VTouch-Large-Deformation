"""Frozen GS162. Local cylinder teacher vs out-of-fold predictions, CPU only.
Usage: python -B cylinder_strata.py [D:/VTouch/results]
Requires the archived GS source layout and trained weights. No network, training or video I/O.
"""
import os,sys,time,json,hashlib
from pathlib import Path
os.environ['CUDA_VISIBLE_DEVICES']='-1'
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ[k]='1'
sys.dont_write_bytecode=True
start=time.perf_counter();cpu=time.process_time()
import psutil
proc=psutil.Process();io0=proc.io_counters()
import numpy as np,pandas as pd,torch
assert __debug__, 'Do not use -O'
R=Path(sys.argv[1] if len(sys.argv)>1 else 'D:/VTouch/results').resolve()
out=Path(__file__).resolve().parent
def g(i):return R/f'gs{i}_{20261226 if i<=157 else 20261227}'
O=g(162)/'approach/outer'
sys.path[:0]=[str(p) for p in (O,g(160),g(158),g(147))]
import net,motion160
from net import load,sha,mesh
torch.set_num_threads(2)
def npz(p,keys):
 with np.load(p,allow_pickle=False)as f:return {k:f[k]for k in keys.split()}
def table(rows,name):pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False,encoding='utf-8-sig',float_format='%.12g')
def digest(p):
 h=hashlib.sha256()
 with open(p,'rb')as f:
  for x in iter(lambda:f.read(1<<20),b''):h.update(x)
 return h.hexdigest()
def source(p):
 key=Path(p).resolve().relative_to(R.parent).as_posix()
 if key not in hashes:hashes[key]=digest(p)
 return hashes[key]
hashes={}
plan=load(O/'folds.json');run=load(O/'run.json')
assert run['seed']==144003 and run['epochs']==16
for k,h in run['hashes'].items():assert source(O/k)==h
assert source(g(160)/'motion160.py')==run['motion']
source(g(158)/'motion158.py');source(O/'run.json')
parent=g(145)/'run'
assert source(parent/'folds.json')==source(O/'folds.json')
assert source(parent/'net.py')==run['parent_net']
assert source(net.T/'baseline/mesh.npz')==plan['sha_mesh']
source(net.T/'field83.py')
C=g(144)/'cyl'
st=npz(C/'strong.npz','j U mask frame dynamic oak_frame sn')
F=npz(C/'frames.npz','j sn x')
for k in ['strong.npz','frames.npz']:source(C/k)
assert np.array_equal(F['j'][st['frame']],st['j']) and np.array_equal(F['sn'][st['frame']],st['sn'])
active=np.isin(F['j'],np.unique(st['j']))
# Extract onset memory across each full recording before selecting evaluation frames.
feat=np.zeros((len(F['j']),900),'f')
feat[active]=motion160.apply(F['x'][active],F['j'][active])
p=net.tensor(mesh['P'],'cpu');fixed=net.tensor(mesh['F'],'cpu')
a,b,c=torch.tensor(mesh['T'].astype('int64')).T
r0,s0=p[b]-p[a],p[c]-p[a]
ref=torch.cross(r0,s0,dim=-1);ref/=ref.square().sum(1,keepdim=True)
N=net.field83.normals(mesh['P'],mesh['T'])
assert np.allclose(N,net.normals) and np.allclose(np.linalg.norm(N,axis=1),1)
assert not st['mask'][:,mesh['F']].any()
assert len(np.unique(st['j']))==11 and st['dynamic'].sum()==1625 and st['mask'][st['dynamic']].sum()==816083
@torch.inference_mode()
def infer(model,ids):
 # Same polynomial area-ratio guard as api147.batch and the original cylinder.py.
 u=model(net.canonical(net.tensor(feat[ids],'cpu')),p.expand(len(ids),-1,3))[0];u[:,fixed]=0
 assert u.isfinite().all()
 h=u[:,a];r=u[:,b]-h;s=u[:,c]-h
 linear=((torch.cross(r,s0[None],dim=-1)+torch.cross(r0[None],s,dim=-1))*ref).sum(2)
 quad=(torch.cross(r,s,dim=-1)*ref).sum(2)
 scale=linear.new_ones(len(u),1)
 for k in range(96):
  margin=(1.+scale*(linear+scale*quad)).amin(1)
  fail=margin<.07501
  if not fail.any():break
  scale[fail]*=.9
 assert margin.min()>=.075
 return (u*scale[:,:,None]).numpy(),int((scale<1.).sum().item())
radius=17.51
def dot(x,y):return (x*y).sum(-1)
def quant(a,q):return np.quantile(a,q)
def rows(sp,j,i,d,dhat,e):
 low=d<.2*radius;high=d>=.5*radius
 for k,t in [('all',np.ones(len(d),bool)),('lt_0.2',low),('0.2_to_lt_0.5',~(low|high)),('ge_0.5',high)]:
  diff=dhat[t]-d[t];err=e[t];n=t.sum()
  if not n:continue
  yield dict(split=sp,band=k,videos=len(np.unique(j[t])),frames=len(np.unique(i[t])),n=n,
    teacher_normal_mean=d[t].mean(),model_normal_mean=dhat[t].mean(),epe_mm=err.mean(),normal_mae_mm=np.abs(diff).mean(),
    normal_bias_mm=diff.mean(),epe_p90_mm=quant(err,.9),normal_abs_p90_mm=quant(np.abs(diff),.9),
    epe_sum=err.sum(),normal_abs_sum=np.abs(diff).sum(),normal_signed_sum=diff.sum())
allrows=[];bytrial=[];peaks=[];audit=[];perframe=[];peakavg=[]
for sp in ['record','station','angle']:
 parts=[]
 for fold,spl in plan['folds'].items():
  if not fold.startswith(sp):continue
  js=sorted(set(spl['body']['test'])&set(st['j']))
  if not js:continue
  assert not set(spl['body']['train'])&set(spl['body']['test'])
  assert not set(spl['cap']['train'])&set(spl['cap']['test'])
  w=O/'fit'/fold/'whole';prior=parent/'fit'/fold/'whole'
  done=load(w/'done.json');results=load(O/'scores'/fold/'whole.json')
  assert source(w/'final.pt')==results['sha']['whole']==done['sha']
  assert source(prior/'final.pt')==done['parent']==load(prior/'done.json')['sha']
  assert done['epochs']==16 and load(prior/'done.json')['epochs']==32 and done['params']==179532
  for k in [prior/'done.json',w/'done.json',O/'scores'/fold/'whole.json']:source(k)
  model=net.loadnet(fold,'whole','cpu')
  for j in js:
   old=next(q for q in results['body']if q['j']==j)
   ids=np.flatnonzero((st['j']==j)&st['dynamic']);frames=st['frame'][ids]
   blocks=[infer(model,frames[t:t+60])for t in range(0,len(ids),60)]
   U=np.concatenate([z[0]for z in blocks])
   l,v=np.where(st['mask'][ids]);i=ids[l]
   target=st['U'][i,v].astype(float);pred=U[l,v].astype(float)
   d=-dot(target,N[v]);dhat=-dot(pred,N[v])
   e=np.linalg.norm(pred-target,axis=1)
   assert np.all(e+1.e-8>=np.abs(dhat-d))
   delta=e.mean()-old['dense_sum']/old['dense_n']
   assert len(e)==old['dense_n'] and abs(delta)<.00005
   audit.append(dict(split=sp,fold=fold,j=j,n=len(e),saved_sum=old['dense_sum'],epe_sum=e.sum(),mean_diff=delta,
     guarded=sum(q[1]for q in blocks),teacher_frames=len(ids),model_sha256=done['sha'],parent_sha256=done['parent']))
   arr=(st['j'][i],i,d,dhat,e)
   parts.append(arr)
   bytrial.extend(dict(j=j,fold=fold,**q)for q in rows(sp,*arr))
   def peak(ix):
    t=ix[d[ix].argmax()];h=ix[dhat[ix].argmax()]
    return dict(split=sp,fold=fold,j=j,teacher_frame=st['sn'][i[t]],student_frame=st['sn'][i[h]],teacher_v=v[t],student_v=v[h],
        teacher_peak=d[t],model_peak=dhat[h],delta_peak=dhat[h]-d[t],abs_peak=abs(dhat[h]-d[t]),model_at_teacher_peak=dhat[t],
        abs_at_teacher_peak=abs(dhat[t]-d[t]),epe_at_teacher_peak=e[t],n=len(ix))
   peaks.append(peak(np.arange(len(e))))
   for ix in np.split(np.arange(len(e)),1+np.flatnonzero(np.diff(i))):
    assert i[ix[0]]==i[ix[-1]]
    perframe.append(dict(oak_frame=st['oak_frame'][i[ix[0]]],**peak(ix)))
  print(fold,len(js),'records ok',flush=True)
 key,idx,d,h,e=map(np.concatenate,zip(*parts))
 assert np.unique(key).size==11 and len(e)==816083 and np.unique(idx).size==1625
 assert (d>=.5*radius).sum()==2438
 k=pd.DataFrame(audit).query('split==@sp')
 assert abs((k.epe_sum.sum()-k.saved_sum.sum())/len(e))<5e-6
 for q in rows(sp,key,idx,d,h,e):
  allrows.append(q)
  print(sp,q['band'],q['n'],*[round(q[k],6)for k in ['epe_mm','normal_mae_mm','normal_bias_mm']],flush=True)
 for typ,A in [('video',peaks),('frame',perframe)]:
  r=pd.DataFrame(A).query('split==@sp')
  assert len(r)==(11 if typ=='video' else 1625)
  peakavg.append(dict(split=sp,unit=typ,count=len(r),teacher_median=r.teacher_peak.median(),model_median=r.model_peak.median(),
   peak_mae=r.abs_peak.mean(),peak_bias=r.delta_peak.mean(),at_teach_peak_mae=r.abs_at_teacher_peak.mean(),
   at_teach_peak_epe=r.epe_at_teacher_peak.mean(),teacher_min=r.teacher_peak.min(),teacher_max=r.teacher_peak.max()))
 for z,name in [(allrows,'strata_summary'),(bytrial,'strata_by_video'),(peaks,'peaks_by_video'),(perframe,'peaks_by_frame'),(audit,'alignment'),(peakavg,'peak_summary')]:table(z,name)
 print(peakavg[-2],flush=True)
io=proc.io_counters();wall=time.perf_counter()-start
info=dict(verified=True,template_radius=radius,splits=['record','station','angle'],sha256=hashes,
            wall_sec=wall,cpu_sec=time.process_time()-cpu,read=io.read_bytes-io0.read_bytes,write=io.write_bytes-io0.write_bytes,
            peak_working_set=proc.memory_info().peak_wset,audited_frames_per_second=1625*3/wall,
            torch=torch.__version__,np=np.__version__,pandas=pd.__version__)
(out/'verification.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),'utf8')
print({k:v for k,v in info.items()if k!='sha256'})
