from PIL import Image,ImageDraw,ImageFont
from xml.sax.saxutils import escape
import math,os
from pathlib import Path
import numpy as np,pandas as pd
from functools import lru_cache
root=Path(__file__).resolve().parent;os.chdir(root)
if (root/'distribution').exists():root=root/'distribution'
out=root/'figures';ev=root/'evidence'
ink='#122f43';blue='#1d5279';teal='#026e68';rust='#a74618'
line='#4d6775';pale='#edf4fa';green='#e7f5f1';cream='#fff1df'
Q=2;W=1280
@lru_cache(None)
def font(size,bold):
 return ImageFont.truetype('msyhbd.ttc'if bold else'msyh.ttc',size*Q)
def init(H):
 global im,svg,dp
 im=Image.new('RGB',(W*Q,H*Q),'white');dp=ImageDraw.Draw(im)
 svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="white"/>']
def save(name):
 im.save(out/(name+'.png'))
 (out/(name+'.svg')).write_text('\n'.join(svg+['</svg>']),encoding='utf8')
 if (Path(__file__).parent/'distribution').exists() and (root.parent/'study/qa').exists():im.resize((848,round(im.height*848/im.width)),Image.Resampling.LANCZOS).save(root.parent/'study/qa'/(name+'.png'))
def box(x,y,w,h,fill,edge='white',sw=2):
 dp.rectangle([Q*x,Q*y,Q*(x+w),Q*(y+h)],fill,outline=edge,width=sw*Q)
 svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{edge}" stroke-width="{sw}"/>')
def label(x,y,s,size=26,col=ink,b=False,a='m',limit=1250):
 ff=font(size,b)
 assert ff.getlength(s)/Q < limit,(s,ff.getlength(s)/Q,limit)
 dp.text((x*Q,y*Q),s,font=ff,fill=col,anchor=a+'m')
 anch=dict(m='middle',l='start',r='end')[a]
 svg.append(f'<text x="{x}" y="{y+size*.34}" font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif" font-size="{size}" fill="{col}" font-weight="{700 if b else 400}" text-anchor="{anch}">{escape(s)}</text>')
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
 label(a,y+28,t,30,co,True,limit=w-12)
 for i,l in enumerate((s1,s2)):label(a,y+72+i*37,l,26,limit=w-10)
def down(x,y,e,c=line):path([(x,y),(x,e-3)],c,3,True)
def right(x,y,e,c=line):path([(x,y),(e-3,y)],c,3,True)
def bar(y,text,c=ink):
 box(6,y,1268,63,c,c);label(640,y+30,text,29,'white',True,limit=1250)
def teacher():
 init(823)
 X=[6,440,874];C=[206,640,1074]
 for x,t,l,r in zip(X,['外部双目','侧视相机','工装与空载模板'],['原生左右图与采集时钟','可见边缘、漆点与夹座','固定端、圆柱段与半球段'],['标定参数与极线对应','补充双目难见的下侧','同一拓扑与材料编号']):node(x,7,400,t,l,r)
 for x in C:down(x,142,186)
 bar(186,'按时间戳配对内镜与外部观测，核对动作事件，标记缺帧、遮挡与不可靠对应')
 for x in C:down(x,249,291)
 for x,t,l,r in zip(X,['双目材料点','单视角观测','夹座运动与参考帧'],['三角化可配对的同名点','漆点用投影位移','按批次校正夹座运动'],['空载时绑定三角面','轮廓逐帧更新可见边界','压前合格帧确定相对零位']):node(x,291,400,t,l,r,teal,green)
 for x in C:down(x,426,468)
 bar(468,'在统一材料坐标中保留各观测的维度、时间索引与有效掩码',teal)
 for x in C:down(x,531,574)
 node(X[0],574,400,'圆柱局部教师','几何、灰度与力学先验','仅监督可见区顶点位移',teal,green)
 node(X[1],574,400,'半球按压组监督','三维点、弦长与二维边缘','另拟合弯曲场作软约束',teal,green)
 node(X[2],574,400,'留出核验','留出待检点的三维位移','按同帧同点核对三方误差',rust,cream)
 down(206,709,751);down(640,709,751);down(1074,709,751,rust)
 box(6,751,834,63,ink,ink);label(423,781,'按可用项参与训练，缺失处不填零位移',28,'white',True)
 box(874,751,400,63,rust,rust);label(1074,782,'评价时单独计分',28,'white',True)
 save('teacher_flow')
def network():
 init(850)
 X=[6,454,902];w=372
 node(6,7,w,'内镜图像','压前参考和当前帧','裁剪、灰度化与缩放')
 node(454,7,w,'纹理运动','双向光流与亮度变化','14 个同心环 × 24 方位')
 node(902,7,w,'448 维特征','环均值、光流与灰差','提取主方向与运动幅度')
 right(378,74,454);right(826,74,902)
 down(1088,142,193)
 node(902,193,w,'当前与初压特征','首次过阈值时保存','低于下阈值清除记忆',teal,green)
 node(454,193,w,'共享编码器','方向对齐后共享权重','两层各 240 单元，SiLU',teal,green)
 node(6,193,w,'中心位置融合','仅更新轴向及周向中心','其余取当前支路输出',teal,green)
 for x in [902,454]:path([(x,260),(x-72,260)],teal,3,True)
 down(192,328,372)
 bar(372,'同一组 32 个参数驱动全表面，压痕中心可连续经过圆柱与半球交界')
 for x in [192,640,1088]:down(x,435,480)
 node(6,480,w,'整体形变  18','4 组空间基向量共 12 维','截面弯扭与椭圆化 6 维')
 node(454,480,w,'局部压痕  8','中心 2 维，宽度 2 维','幅度 1 维，方向修正 3 维')
 node(902,480,w,'邻域与端部  6','宽核位移 3 维','半球端部残差 3 维')
 for x in [192,640,1088]:down(x,615,657)
 bar(657,'位移场叠加并旋回材料系，固定端归零，检查三角面方向，得到 3,649 × 3 位移',teal)
 down(332,720,766,rust);down(965,720,766,teal)
 for x,c,bg,t in [(6,rust,cream,'训练时与有效局部标签、工装先验计算损失'),(658,teal,green,'推理时加到空载顶点得到当前三维曲面')]:
  box(x,766,616,74,bg,c);label(x+308,801,t,26,c,True,limit=608)
 save('model_flow')
def graph():
 init(458)
 a=pd.read_csv(ev/'strata/peaks_by_frame.csv');b=pd.read_csv(ev/'strata/peaks_by_video.csv')
 v=b[b.split=='record'].sort_values('abs_peak').iloc[5]
 assert int(v.j)==1272
 d=a[(a.split=='record')&(a.j==int(v.j))].sort_values('oak_frame')
 label(3,23,'A   连续三次按压的局部内移峰值',30,ink,True,'l')
 label(845,23,'B   11 条录像的峰值绝对差',30,ink,True,'l')
 for x,c,t in [(75,blue,'局部教师'),(300,rust,'内镜预测')]:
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
 label(420,435,'双目配对帧号',26,line)
 label(560,79,'单位为模型毫米',23,line,False,'l')
 v=b[b.split=='record'].sort_values('abs_peak').abs_peak.values
 for k in [0,1,2]:
  path([(891,362-k*114),(1268,362-k*114)],'#c4d6db',2);label(872,362-k*114,str(k),24,line,False,'r')
 for i,q in enumerate(v):
  box(899+33*i,362-q*114,21,q*114,teal,teal)
 path([(890,362-v.mean()*114),(1268,362-v.mean()*114)],rust,3)
 label(895,80,f'平均值  {v.mean():.3f}',26,rust,True,'l')
 label(1080,423,'按绝对差从小到大排列',25,line)
 save('peak_trace')
def audit():
 init(360)
 # Split by protocol before any training, and keep test inputs separate from the scoring branch.
 for x,co,bg,t1,t2,t3 in [
 (6,blue,pale,'训练折','内镜特征及模板','可用标签与工装先验'),
 (448,blue,pale,'联合训练','初训 32 轮，续训 16 轮','预测网格与有效观测比较'),
 (890,blue,pale,'冻结本折模型','固定编码器与解码参数','测试时仅前向计算')]:
  node(x,6,384,t1,t2,t3,co,bg)
 right(390,74,448);right(832,74,890)
 for x,co,bg,t1,t2,t3 in [
 (6,teal,green,'留出动作','压前参考与内镜序列','不输入角度或行程'),
 (448,teal,green,'折外预测','由本折冻结模型推理','逐帧输出全部顶点'),
 (890,rust,cream,'评分','按时间与材料编号配对','核对留出教师与实拍')]:
  node(x,213,384,t1,t2,t3,co,bg)
 right(390,281,448,teal);right(832,281,890,rust)
 path([(1082,141),(1082,176),(640,176),(640,209)],blue,3,True)
 save('fold_flow')
teacher();network();graph();audit()
