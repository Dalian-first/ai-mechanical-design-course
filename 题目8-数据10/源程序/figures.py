"""机械设计课程设计计算说明书插图。依赖 Pillow 和 Windows 黑体。"""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from math import *
from calc import mid,power
src=Path(__file__).resolve().parent
def new(w,h):
 global im,d
 im=Image.new('L',(w,h),255);d=ImageDraw.Draw(im)
def t(x,y,s,h=44):d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/simhei.ttf',h),fill=0,anchor='mm')
def line(x,y,u,v,w=5,g=0):d.line((x,y,u,v),width=w,fill=g)
def arrow(x,y,u,v):
 line(x,y,u,v)
 a=atan2(v-y,u-x)
 for k in (-.4,.4):line(u,v,u-25*cos(a+k),v-25*sin(a+k))
def box(x,y,u,v,w=5):d.rectangle((x,y,u,v),outline=0,width=w)
def scheme():
 new(1530,1110)
 # 依任务图的传动关系绘制。减速器轴伸在上方，图形只说明运动关系。
 for x,y,y2 in [(202,259,1020),(553,620,1020),(962,66,1020),(1230,66,460)]:line(x,y,x,y2)
 box(102,81,302,283);t(202,179,'电动机',46)
 d.rounded_rectangle((32,626,1283,1020),radius=45,outline=0,width=5)
 for x,y in [(202,626),(202,1020),(553,626),(553,1020),(962,626),(962,1020),(962,87),(962,448),(1230,87),(1230,448)]:
  for q in [-12,12]:line(x-42,y+q,x+42,y+q,4)
 for x in (202,962):
  for y in [495,548]:box(x-65,y,x+65,y+34)
 for x,x1,y,x2,q in [(132,272,716,202,'1'),(272,834,716,553,'2'),(453,653,881,553,'3'),(653,1271,881,962,'4'),(902,1022,147,962,'5'),(1022,1438,147,1230,'6')]:
  box(x,y,x1,y+82);t(x2,y+41,'×',48);t(x2+45 if q!='5' else x2-42,y+42,q,38)
 box(1120,266,1340,402);line(1120,402,1340,266,4)
 arrow(1120,388,1491,388);t(1445,345,'F',50)
 arrow(1505,438,1358,438);t(1450,486,'v',46)
 t(705,184,'开式齿轮',46);arrow(813,184,889,184)
 t(805,341,'卷筒',46);arrow(870,341,1108,341)
 arrow(495,517,277,517);t(596,517,'制动轮',43)
 t(246,678,'Ⅰ',38);t(607,678,'Ⅱ',38);t(1022,678,'Ⅲ',38)
 t(1012,315,'Ⅳ',39);t(1298,59,'Ⅴ',39)
 t(645,1070,'展开式二级斜齿圆柱齿轮减速器',39)
 im.save(src/'传动简图.png')
def diagram():
 new(1700,1750)
 pos=[0,62,140,214]; X=lambda q:264+6.1*q
 for j,q in enumerate(pos):
  x=X(q);t(x,34,['A','C','D','B'][j],42)
  for y in range(66,1698,24):line(x,y,x,y+14,2,115)
 for j,(a,b) in enumerate(zip(pos,pos[1:])):
  x=X(a);z=X(b);arrow((x+z)/2,104,x,104);arrow((x+z)/2,104,z,104)
  t((x+z)/2,72,str(b-a),32)
 t(125,75,'y / mm',36)
 r=mid['R'];fx,fy,fz=mid['forces']
 for y,q,values in [(267,'Fx / N',[r[0],*fx,r[1]]),(506,'Fz / N',[r[2],*fz,r[3]])]:
  t(113,y,q,37);line(X(0),y,X(214),y,6)
  for v,p in zip(values,pos):
   x=X(p);sg=1 if v>0 else -1
   arrow(x,y+sg*70,x,y);t(x,y+sg*96,f'{v:+.0f}',34)
 for y,k,label,mul in [(890,1,'水平弯矩',2.45),(1166,2,'竖直弯矩',.74),(1440,3,'合成弯矩',.76),(1660,4,'转矩',1.00)]:
  t(113,y-21,label,37);t(113,y+23,'N·m',32);line(X(0),y,X(214),y,3)
  data=mid['vals']
  pts=[]
  if k<3:pts=[(a[0],a[k]) for a in data]
  if k==3:
   for a,b in zip(data,data[1:]):
    for j in range(16):
     h=j/16;pts.append((a[0]*(1-h)+b[0]*h,hypot(a[1]*(1-h)+b[1]*h,a[2]*(1-h)+b[2]*h)))
   pts.append((214,0))
  if k==4:pts=[(0,0),(62,0),(62,power[2][3]),(140,power[2][3]),(140,0),(214,0)]
  d.line([(X(a),y-v*mul) for a,v in pts],width=6,fill=0)
  if k==1:
   for j,dx in [(3,-91),(4,87),(9,-84),(10,87)]:
    a=data[j];v=a[1];t(X(a[0])+dx,y-v*mul+(-46 if v>0 else 31),f'{v:.2f}',32)
  if k==2:
   for j in (3,9):
    a=data[j];t(X(a[0])-53,y-a[k]*mul-29,f'{a[k]:.2f}',34)
  if k==3:
   for j in (4,10):
    a=data[j];t(X(a[0])+(-72 if j==4 else 78),y-a[k]*mul-30,f'{a[k]:.2f}',34)
  if k==4:t(X(101),y-power[2][3]*mul-32,f'{power[2][3]:.2f}',35)
 t(851,1719,'A、B 为两轴承支点，C、D 分别为齿轮 2、3 的齿宽中面',34)
 im.save(src/'中间轴弯扭图.png')
if __name__=='__main__':scheme();diagram()

