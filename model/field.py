"""GS162 frozen inference definitions. Local imports and file access removed."""
import math
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

def onset_features(x,kind='onset'):
 if kind not in ('onset','radial','now'):raise ValueError(kind)
 # Vectorized version of Stream for all frames in order.
 v=x[:,:28].astype(float);am=np.linalg.norm(x[:,:322].astype(float),axis=1)
 src=v.copy()
 if kind!='now':
  prev=None
  for k,a in enumerate(am):
   if a<.45:prev=None
   if prev is None and k>0 and am[k-1]<3<=a:
    prev=v[k-1]+(v[k]-v[k-1])*((3-am[k-1])/(a-am[k-1]))
   if prev is not None:src[k]=prev
 i=src[:,:8].reshape(-1,4,2).mean(1);o=src[:,16:26].reshape(-1,5,2).mean(1)
 r=np.linalg.norm(src[:,:8],axis=1)/np.linalg.norm(src[:,16:26],axis=1).clip(1e-5)
 p=np.arctan2(i[:,1]*o[:,0]-i[:,0]*o[:,1],(i*o).sum(1))
 gain=np.clip((am-.45)/2.55,0,1)
 return np.column_stack([x,gain*np.clip((r-1.3)*9,-2,2),gain*np.clip(12*p,-2,2)*(kind!='radial')]).astype('f')

def sequence(x,kind='onset'):
 u=onset_features(x,kind)
 a=np.linalg.norm(x[:,:322].astype(float),axis=1)
 idx=np.arange(len(x))
 mem=None
 for k,r in enumerate(a):
  if r<.45:mem=None
  if mem is None and r>=3:mem=k
  if mem is not None:idx[k]=mem
 return np.concatenate([u,u[idx]],1)

def normals(xyz,faces):
    p=np.asarray(xyz,dtype=np.float64)
    f=np.asarray(faces)
    if p.shape!=(3649,3) or f.shape!=(7232,3) or not np.isfinite(p).all():raise ValueError('GS15 reference geometry required')
    a,b,c=p[f].transpose(1,0,2)
    area=np.cross(b-a,c-a)
    n=np.zeros_like(p)
    for i in f.T:np.add.at(n,i,area)
    size=np.linalg.norm(n,axis=1)
    if (size<1e-12).any():raise ValueError('invalid incident normals')
    n/=size[:,None]
    if np.median((p[:2048,:2]*n[:2048,:2]).sum(1))<0:n=-n
    if n[-1,2]<.99:raise ValueError('expected GS15 +Z pole')
    return n

def gate(x):
    v=((x-.2)/.35).clamp(0.,1.)
    return v.square()*(3.-2.*v)

def profile(p):
    # z <= 17 is clamped. Taper to a smooth cantilever with two residual modes.
    s=((p[...,2:3]-17.)/(64.443-17.)).clamp(0,1.39)
    f=1.5*s**2-.5*s**3
    u=s.clamp(0,1)
    return torch.cat([f,4*u**2*(1-u)**2,((s-0.73).relu()/0.64)**2,s**2/(s**2+.12)],dim=-1)

def canonical(x):
 assert x.shape[1]==900
 cur,old=base_features(torch.cat([x[:,:450],x[:,450:]])).chunk(2)
 return torch.cat([cur[:,:470],old,cur[:,-3:]],1)

def base_features(x):
 assert x.shape[1]==450
 h158=x[:,448:];x=x[:,:448]
 # Use polar first moment as a moving frame. All Fourier coefficients are rotated consistently.
 a=x[:,:28].reshape(-1,14,2)
 # Under severe flattening the inner optical flow can reverse.
 mu=a.mean(1);outer=a[:,8:].mean(1)
 conflict=(1.-F.cosine_similarity(mu,outer,dim=1)).clamp(0,1)[:,None]
 trust=conflict*(outer.norm(dim=1,keepdim=True)/.29).clamp(0,1)
 mu=torch.lerp(mu,outer,trust)
 ang=torch.atan2(mu[:,1],mu[:,0])-math.pi/2
 co,si=ang.cos(),ang.sin()
 rot=torch.stack([co,-si,si,co],1).view(-1,2,2)
 re=x[:,28:196].reshape(-1,14,4,3)
 im=F.pad(x[:,196:322].reshape(-1,14,3,3),(0,0,1,0))
 def spin(v):return torch.cat([torch.bmm(v[...,:2].reshape(-1,56,2),rot).reshape(-1,14,4,2),v[...,2:]],3)
 h=torch.arange(5,device=x.device)*ang[:,None]
 C,S=h.cos()[:,None],h.sin()[:,None]
 r,i=spin(re),spin(im)
 u,v=C[:,:,:4,None],S[:,:,:4,None]
 l=x[:,322:392].reshape(-1,14,5);k=F.pad(x[:,392:].reshape(-1,14,4),(1,0))
 flow=torch.cat([torch.bmm(a,rot).flatten(1),(u*r-v*i).flatten(1),(v*r+u*i)[:,:,1:].flatten(1)],1)
 rgb=torch.cat([(C*l-S*k).flatten(1),(S*l+C*k)[:,:,1:].flatten(1)],1)
 amp=x[:,:322].norm(dim=1,keepdim=True);s=amp.clamp_min(.65)
 profile=a.norm(dim=2)/s
 z=torch.cat([flow*9/s,rgb*1.5/s,profile*4,amp/9,co[:,None]*.35,si[:,None]*.35],1).clamp(-4,4)
 # Two norms are complementary under optical collapse. Preserve flow-only rest gate.
 phot=x[:,322:].norm(dim=1,keepdim=True)
 motion=x[:,:28].norm(dim=1,keepdim=True)
 g=(motion+phot).clamp(max=26.)
 # Append unnormalised optical amplitudes. Reduce dependence on absolute orientation.
 z=torch.cat([z[:,:463],z[:,463:]*.4,phot/8,motion/6,g/10],1)
 return torch.cat([z,h158,amp,co[:,None],si[:,None]],1)

def matrix(z):
 c,s=z[:,-2],z[:,-1];o=c*0
 return torch.stack([c,-s,o,s,c,o,o,o,o+1],1).reshape(-1,3,3)

class Net(nn.Module):
 def __init__(self,width):
  super().__init__()
  self.m=nn.Sequential(nn.Linear(468,width),nn.SiLU(),nn.Linear(width,width),nn.SiLU(),nn.Linear(width,32))
  self.signal=nn.Parameter(torch.zeros(width,2))
  self.fuse=nn.Parameter(torch.zeros(2,470))
 def forward(self,z):
  prev=z[:,470:943]
  a,b=self.encode(torch.cat([z[:,:470],prev[:,:470]])).chunk(2)
  # Rotate the old angular coordinate into the current material frame.
  c,s=z[:,-2:-1],z[:,-1:]
  x,y=prev[:,-2:-1],prev[:,-1:]
  cos=x*c+y*s
  dq=b[:,19:20]-a[:,19:20]+torch.atan2(y*c-x*s,cos)
  da=torch.atan2(dq.sin(),dq.cos())
  # Large direction changes and release suppress stale anchors.
  conf=((cos-.72)/.23).clamp(0,1)*((z[:,-3:-2]-2.)/3.).clamp(0,1)
  prior=5.*(z[:,468:469]-.40)
  w=.80*conf*torch.sigmoid(.55*prior+F.linear(prev[:,:470]-z[:,:470],self.fuse))
  loc=a[:,18:20]+w*torch.cat([b[:,18:19]-a[:,18:19],da],1)
  return torch.cat([a[:,:18],loc,a[:,20:]],1)
 def encode(self,z):
  t=self.m[0](z[:,:468])+F.linear(z[:,468:470],self.signal)
  for i in range(1,5):t=self.m[i](t)
  return t

def center(h):
 # Geodesic coordinate across the cylinder-cap junction, with a shared learnable indentation direction.
 t=24+68*torch.sigmoid(h[:,18:19]*.82+.43)
 alpha=F.relu((t-64.443)/17.51).clamp(max=1.568)
 q=h[:,19:20]+.176
 x,y,z=q.sin(),-q.cos(),alpha.sin()
 n=torch.cat([x*alpha.cos(),y*alpha.cos(),z],1)
 c=torch.cat([17.51*n[:,:2],t.clamp_max(64.443)+17.51*z],1)
 return n,c,t

def field(h,z,p):
 # C1 taper at the rigid cuff. Global cantilever, rotation, ovalisation and local normal/shear depression.
 R=matrix(z);p=torch.bmm(p,R)
 amp=z[:,-3:-2];gain=gate(amp)*(.20*amp.clamp_max(26.)/10+.80*z[:,467:468])
 n,c,t=center(h)
 x,y,a=p.unbind(2);x=x/17.51;y=y/17.51
 taper=((a-17.)/11.).clamp(0,1);taper=taper.square()*(3-2*taper)
 f=profile(p);s=f[...,0]
 shift=torch.bmm(f,h[:,:12].reshape(-1,4,3))
 b=h[:,12:18];u,v,w,r,l,d=b.split(1,1)
 bend=torch.stack([w*x+(r-l)*y,(r+l)*x-w*y,u*x+v*y+d*(x*x-y*y)],2)
 shift=shift+s[...,None]*bend
 delta=p-c[:,None]
 width=5.8+6.4*torch.sigmoid(h[:,20:21])
 widthZ=width*(.7+.65*torch.sigmoid(h[:,21:22]))
 d2=delta[:,:,:2].square().sum(2)/width.square()+delta[:,:,2].square()/widthZ.square()
 loc=(-.5*d2).exp()*taper
 far=(-.17*d2).exp()*taper
 direction=F.normalize(n+.22*torch.tanh(h[:,23:26]),dim=1)
 depth=F.softplus(h[:,22:23]+3.9)
 shape=shift-loc[...,None]*(depth*direction)[:,None]+far[...,None]*h[:,None,26:29]
 shape=shape+((a-64.443)/17.51).clamp(0,1).square()[...,None]*h[:,None,29:32]
 U=torch.bmm(shape*gain[:,None],R.transpose(1,2))
 return U,torch.bmm(torch.stack([n,c],1),R.transpose(1,2)),depth*gain
