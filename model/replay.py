"""Recompute GS162 example j=156 from archived internal features and numeric arrays only."""
from pathlib import Path
import os,sys,json,hashlib
os.environ['CUDA_VISIBLE_DEVICES']='-1'
sys.dont_write_bytecode=True
import torch
import numpy as np
from field import Net,field,sequence,canonical,normals

HERE=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('Run without -O.')
def digest(blob):return hashlib.sha256(blob).hexdigest()
def load_arrays(index,name):
 spec=index['files'][name]
 p=HERE/name
 assert p.is_file() and p.stat().st_size==spec['bytes'] and digest(p.read_bytes())==spec['sha256']
 with np.load(p,allow_pickle=False)as f:
  assert set(f.files)==set(spec['arrays'])
  data={k:f[k]for k in f.files}
 for key,a in data.items():
  v=spec['arrays'][key]
  assert list(a.shape)==v['shape'] and a.dtype.str==v['dtype']
  assert a.dtype.kind in 'biuf' and np.isfinite(a).all()
  assert digest(np.ascontiguousarray(a).tobytes())==v['sha256_c_order']
 return data

def load_model(weights):
 model=Net(240)
 model.load_state_dict({k[4:]:torch.from_numpy(x) for k,x in weights.items() if k.startswith('net.')},strict=True)
 return model.eval()

@torch.inference_mode()
def reconstruct(model,mesh,x):
 """x contains ordered 448-component endoscope descriptors for one segmented action."""
 assert x.ndim==2 and x.shape[1]==448 and np.isfinite(x).all()
 z=canonical(torch.from_numpy(sequence(x.astype('f',copy=False),'onset')))
 p=torch.as_tensor(mesh['P'],dtype=torch.float32)
 tri=torch.as_tensor(mesh['T'],dtype=torch.long);a,b,c=tri.T
 fixed=torch.as_tensor(mesh['F'],dtype=torch.bool)
 U=field(model(z),z,p.expand(len(z),-1,3))[0]
 U[:,fixed]=0
 assert U.isfinite().all()
 # Same signed area ratio as the original batch evaluator. All faces take part.
 r0,s0=p[b]-p[a],p[c]-p[a]
 ref=torch.cross(r0,s0,dim=-1);ref/=ref.square().sum(1,keepdim=True)
 h=U[:,a];r=U[:,b]-h;s=U[:,c]-h
 linear=((torch.cross(r,s0[None],dim=-1)+torch.cross(r0[None],s,dim=-1))*ref).sum(2)
 quad=(torch.cross(r,s,dim=-1)*ref).sum(2)
 scale=linear.new_ones(len(U),1)
 for _ in range(96):
  margin=(1.+scale*(linear+scale*quad)).amin(1)
  fail=margin<.07501
  if not fail.any():break
  scale[fail]*=.9
 assert margin.min()>=.075
 return (U*scale[:,:,None]).numpy()

def main():
 torch.set_num_threads(2)
 idx=json.loads((HERE/'index.json').read_text('utf8'))
 assert idx['seed']==144003 and idx['example']['j']==156 and idx['example']['fold']=='tilt2'
 assert 156 in idx['folds']['tilt2']['cap']['test']
 for fold in ('record0','record1','record2','tilt2'):
  par,end=sorted((q for q in idx['weights']if q['fold']==fold),key=lambda v:v['stage'])
  assert par['checkpoint_sha256']==end['parent_sha256']
  assert par['stage']==145 and end['stage']==162
  assert end['file']==f'gs162_{fold}.npz' and par['file']==f'gs145_{fold}.npz'
  for row in [par,end]:
   weights=load_arrays(idx,row['file'])
   assert sum(x.size for x in weights.values())==row['parameters']
   if row is end:load_model(weights)
 x=load_arrays(idx,'j156_input.npz')['x']
 mesh=load_arrays(idx,'mesh.npz')
 assert x.shape==(42,448) and mesh['P'].shape==(3649,3) and mesh['F'].sum()==768
 model=load_model(load_arrays(idx,'gs162_tilt2.npz'))
 U=reconstruct(model,mesh,x)
 assert U.shape==(42,3649,3) and not U[:,mesh['F']].any()
 # Only after prediction, compare it to the archived, rounded viewer output.
 ref=load_arrays(idx,'j156_reference.npz')
 original=ref['displacement_milli_mm'].astype('float64')*.001
 absdiff=np.abs(U-original)
 n=normals(mesh['P'],mesh['T']).astype('f')
 d=-(U*n[None]).sum(-1)
 depth=d.max(1)
 arg=np.where(depth>0,d.argmax(1),-1)
 peakerr=np.max(np.abs(depth-ref['peak_inward_mm']))
 print('GS162 tilt2 | j156 | 42 x 3649 x 3 | float, CPU')
 print('saved viewer step = 0.001 model mm')
 print('maximum component difference = %.9f' % absdiff.max())
 print('mean component difference = %.9f' % absdiff.mean())
 print('maximum inward peak difference = %.9f' % peakerr)
 print('same peak index = %d / %d' % ((arg==ref['peak_vertex']).sum(),len(arg)))
 print('slot 25 | vertex %d | inward %.6f model mm' % (arg[25],depth[25]))
 assert absdiff.max()<.0006 and peakerr<.0006
 assert arg[25]==3255
 print('PASS')
if __name__=='__main__':main()
