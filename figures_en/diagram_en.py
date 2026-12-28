"""Rebuild the English VTouch diagrams and validation plot.

Run python diagram_en.py in a checkout containing evidence/strata/.
Requires Pillow, pandas, NumPy, and Arial or Liberation Sans.
Only the paired recording-level and frame-level CSV files feed the plot.
Using Arial on Windows matches the distributed PNGs.
"""
from PIL import Image, ImageDraw, ImageFont
from xml.sax.saxutils import escape
from pathlib import Path
from functools import lru_cache
import math
import numpy as np
import pandas as pd

root = Path(__file__).resolve().parent
out = root if root.name == 'figures_en' else root / 'figures_en'
out.mkdir(exist_ok=True)
ev = next((p / 'evidence' for p in [root, root.parent, root / 'distribution', root.parent / 'distribution']
           if (p / 'evidence/strata/peaks_by_frame.csv').is_file()), None)
if ev is None:
    raise FileNotFoundError('Place the script in the repository or figures_en/ next to evidence/strata/.')
ink='#122f43';blue='#1d5279';teal='#026e68';rust='#a74618'
line='#4d6775';pale='#edf4fa';green='#e7f5f1';cream='#fff1df'
Q=2;W=1280
@lru_cache(None)
def font(size,bold):
 for name in (('arialbd.ttf', 'LiberationSans-Bold.ttf') if bold else ('arial.ttf', 'LiberationSans-Regular.ttf')):
  try:
   return ImageFont.truetype(name,size*Q)
  except OSError:
   pass
 raise OSError('Arial or Liberation Sans font required')
def init(H):
 global im,svg,dp,occupied
 occupied=[]
 im=Image.new('RGB',(W*Q,H*Q),'white');dp=ImageDraw.Draw(im)
 svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="white"/>']
def save(name):
 im.save(out/(name+'.png'))
 (out/(name+'.svg')).write_text('\n'.join(svg+['</svg>']),encoding='utf8')
def box(x,y,w,h,fill,edge='white',sw=2):
 dp.rectangle([Q*x,Q*y,Q*(x+w),Q*(y+h)],fill,outline=edge,width=sw*Q)
 svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{edge}" stroke-width="{sw}"/>')
def label(x,y,s,size=26,col=ink,b=False,a='m',limit=1250):
 while font(size,b).getlength(s)/Q > limit and size>20:
  size-=1
 ff=font(size,b)
 width=ff.getlength(s)/Q
 assert width<=limit,(s,width,limit)
 left,top,right,bottom=dp.textbbox((x*Q,y*Q),s,font=ff,anchor=a+'m')
 assert left>=0 and top>=0 and right<=im.width and bottom<=im.height,(s,left,top,right,bottom)
 for old,l,t,r,d in occupied:
  assert max(left,l)>=min(right,r)+Q*2 or max(top,t)>=min(bottom,d)+Q*2,(old,s)
 occupied.append((s,left,top,right,bottom))
 dp.text((x*Q,y*Q),s,font=ff,fill=col,anchor=a+'m')
 anch=dict(m='middle',l='start',r='end')[a]
 svg.append(f'<text x="{x}" y="{y+size*.34}" font-family="Arial, Liberation Sans, sans-serif" font-size="{size}" textLength="{width:.3f}" lengthAdjust="spacingAndGlyphs" fill="{col}" font-weight="{700 if b else 400}" text-anchor="{anch}">{escape(s)}</text>')
def path(pts,c=line,w=3,arrow=False):
 dp.line([(int(x*Q),int(y*Q))for x,y in pts],c,Q*w,joint='curve')
 z=' '.join(f'{x},{y}'for x,y in pts)
 svg.append(f'<polyline points="{z}" fill="none" stroke="{c}" stroke-width="{w}"/>')
 if arrow:
  (x,y),(a,b)=pts[-1],pts[-2];t=math.atan2(y-b,x-a)
  vs=[(x,y)]+[(x-17*math.cos(t+i),y-17*math.sin(t+i))for i in (-.55,.55)]
  dp.polygon([(round(a*Q),round(b*Q))for a,b in vs],c)
  z=' '.join(f'{x},{y}' for x,y in vs)
  svg.append(f'<polygon fill="{c}" points="{z}"/>')
def node(x,y,w,t,s1,s2,co=blue,bg=pale):
 box(x,y,w,135,bg,co,2);a=x+w/2
 label(a,y+28,t,28,co,True,limit=w-20)
 for i,l in enumerate((s1,s2)):label(a,y+72+i*37,l,24,limit=w-18)
def down(x,y,e,c=line):path([(x,y),(x,e-3)],c,3,True)
def right(x,y,e,c=line):path([(x,y),(e-3,y)],c,3,True)
def bar(y,text,c=ink):
 box(6,y,1268,63,c,c);label(640,y+30,text,26,'white',True,limit=1230)
def teacher():
 init(823)
 X=[6,440,874];C=[206,640,1074]
 for x,t,l,r in zip(X,['Stereo cameras','Side camera','Fixture and unloaded mesh'],['Raw stereo pairs and timestamps','Edges, markers, and mount','Fixed base, cylinder, hemisphere'],['Calibration and epipolar matches','Adds underside coverage','Fixed topology and material IDs']):node(x,7,400,t,l,r)
 for x in C:down(x,142,186)
 bar(186,'Align internal and external timestamps. Check events. Flag gaps, occlusions, and poor matches.')
 for x in C:down(x,249,291)
 for x,t,l,r in zip(X,['Stereo material points','Single-view observations','Mount motion and reference'],['Triangulate matched markers','Project marker displacements','Correct mount motion by batch'],['Bind to faces at zero load','Update visible edges per frame','Set zero before loading']):node(x,291,400,t,l,r,teal,green)
 for x in C:down(x,426,468)
 bar(468,'Keep dimensionality, time indices, and validity masks in a shared material frame.',teal)
 for x in C:down(x,531,574)
 node(X[0],574,400,'Local cylinder teacher','Geometry, intensity, mechanics','Supervise visible vertices only',teal,green)
 node(X[1],574,400,'Hemisphere supervision','3D points, chords, and 2D edges','Fit a field for soft bending priors',teal,green)
 node(X[2],574,400,'Held-out checks','Withhold 3D marker motion','Three errors per point and frame',rust,cream)
 down(206,709,751);down(640,709,751);down(1074,709,751,rust)
 box(6,751,834,63,ink,ink);label(423,781,'Train on valid labels. Leave missing values unset.',28,'white',True,limit=808)
 box(874,751,400,63,rust,rust);label(1074,782,'Score separately',28,'white',True)
 save('teacher_flow')
def network():
 init(850)
 X=[6,454,902];w=372
 node(6,7,w,'Endoscopic images','Unloaded and current frames','Crop, convert to gray, resize')
 node(454,7,w,'Texture motion','Two-way flow and intensity shifts','14 rings × 24 directions')
 node(902,7,w,'448 features','Ring means, flow, intensity shifts','Dominant angle and magnitude')
 right(378,74,454);right(826,74,902)
 down(1088,142,193)
 node(902,193,w,'Current and onset features','Store at first threshold crossing','Clear below the lower threshold',teal,green)
 node(454,193,w,'Shared encoder','Align angles, share weights','2 layers × 240 SiLU units',teal,green)
 node(6,193,w,'Center position fusion','Fuse axial position and azimuth','Keep other current outputs',teal,green)
 for x in [902,454]:path([(x,260),(x-72,260)],teal,3,True)
 down(192,328,372)
 bar(372,'32 parameters drive the surface. The indentation center moves smoothly across the junction.')
 for x in [192,640,1088]:down(x,435,480)
 node(6,480,w,'Global deformation · 18','4 spatial basis vectors · 12','Bending, twist, ovalization · 6')
 node(454,480,w,'Local indentation · 8','Center (2) and widths (2)','Depth (1) and direction offset (3)')
 node(902,480,w,'Surroundings and tip · 6','Broad kernel displacement · 3','Tip residual · 3')
 for x in [192,640,1088]:down(x,615,657)
 bar(657,'Sum fields, rotate back, zero the base, check face orientation → 3,649 × 3 displacements.',teal)
 down(332,720,766,rust);down(965,720,766,teal)
 for x,c,bg,t in [(6,rust,cream,'Training loss from local labels and fixture priors'),(658,teal,green,'Inference adds displacements to unloaded vertices')]:
  box(x,766,616,74,bg,c);label(x+308,801,t,24,c,True,limit=592)
 save('model_flow')
def graph():
 init(458)
 a=pd.read_csv(ev/'strata/peaks_by_frame.csv');b=pd.read_csv(ev/'strata/peaks_by_video.csv')
 v=b[b.split=='record'].sort_values('abs_peak').iloc[5]
 assert int(v.j)==1272 and len(b[b.split=='record'])==11
 d=a[(a.split=='record')&(a.j==int(v.j))].sort_values('oak_frame')
 label(6,23,'A   Peak inward displacement during three presses',30,ink,True,'l',791)
 label(845,23,'B   Absolute peak differences',30,ink,True,'l',428)
 for x,c,t in [(75,blue,'Teacher'),(300,rust,'Endoscopic model')]:
  path([(x,80),(x+50,80)],c,6);label(x+63,80,t,25,c,True,'l')
 y=lambda a:362-a*19
 for v in [0,3,6,9,12]:
  path([(65,y(v)),(770,y(v))],'#c4d6db',2);label(50,y(v),str(v),24,line,False,'r')
 x=lambda a:65+a/310*705
 for i in range(0,301,60):label(x(i),390,str(i),23,line)
 for col,c in [('teacher_peak',blue),('model_peak',rust)]:
  for k in np.split(np.arange(len(d)), np.flatnonzero(np.diff(d.oak_frame)>1)+1):
   coords=[(x(v),y(w))for v,w in zip(d.oak_frame.iloc[k],d[col].iloc[k])]
   if len(coords)>1:path(coords,c,5)
   else:box(coords[0][0]-2,coords[0][1]-2,4,4,c,c)
 label(420,435,'Paired stereo frame index',26,line)
 label(645,79,'Model mm',23,line,False,'l')
 v=b[b.split=='record'].sort_values('abs_peak').abs_peak.values
 assert round(float(v.mean()),3)==0.466
 for k in [0,1,2]:
  path([(891,362-k*114),(1268,362-k*114)],'#c4d6db',2);label(872,362-k*114,str(k),24,line,False,'r')
 for i,q in enumerate(v):
  box(899+33*i,362-q*114,21,q*114,teal,teal)
 path([(890,362-v.mean()*114),(1268,362-v.mean()*114)],rust,3)
 label(895,80,f'Mean  {v.mean():.3f} model mm',26,rust,True,'l')
 label(1080,423,'11 recordings in ascending order',25,line)
 save('peak_trace')
def audit():
 init(360)
 # Split by protocol before any training, and keep test inputs separate from the scoring branch.
 for x,co,bg,t1,t2,t3 in [
 (6,blue,pale,'Training subset','Endoscopic features and mesh','Available labels and fixture priors'),
 (448,blue,pale,'Joint training','32 initial + 16 fine-tuning epochs','Fit mesh to valid observations'),
 (890,blue,pale,'Freeze the fold model','Fix encoder and decoder weights','Forward pass only at test time')]:
  node(x,6,384,t1,t2,t3,co,bg)
 right(390,74,448);right(832,74,890)
 for x,co,bg,t1,t2,t3 in [
 (6,teal,green,'Held-out actions','Reference and endoscopic video','No angle or travel inputs'),
 (448,teal,green,'Out-of-fold prediction','Use the frozen model for this fold','Predict all vertices per frame'),
 (890,rust,cream,'Scoring','Match by time and material ID','Compare to teacher and images')]:
  node(x,213,384,t1,t2,t3,co,bg)
 right(390,281,448,teal);right(832,281,890,rust)
 path([(1082,141),(1082,176),(640,176),(640,209)],blue,3,True)
 save('fold_flow')
if __name__ == '__main__':
 teacher();network();graph();audit()

