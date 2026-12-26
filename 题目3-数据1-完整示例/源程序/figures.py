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
 new(1530,1275)
 # 卷筒、运输带与驱动轴
 line(790,23,790,942,4);box(715,81,865,255)
 line(730,111,1340,111);line(730,226,1340,226);line(730,111,730,226)
 d.line([(1340,111),(1315,145),(1360,190),(1340,226)],fill=0,width=5)
 arrow(950,170,1150,170);arrow(1190,270,980,270);t(1240,270,'F',42);t(1055,140,'v',47);t(1193,58,'运输带',46)
 t(430,143,'卷筒');arrow(504,143,710,160)
 for y in [54,278,465,889]:
  for x in ([790] if y<300 else [215,478,790]):
   for a in (-13,13):line(x-43,y+a,x+43,y+a,4)
 for y in [330,380]:box(728,y,852,y+38)
 t(1110,371,'联轴器');arrow(1015,371,855,382)
 d.rounded_rectangle((67,465,1052,889),radius=47,outline=0,width=5)
 for x,v in [(215,1270),(478,942)]:line(x,426,x,v,4)
 for x,x1,y in [(135,295,733),(295,661,733),(383,573,550),(573,1007,550)]:
  box(x,y,x1,y+101)
 for x,y in [(215,783),(478,600),(478,783),(790,600)]:
  line(x-14,y-14,x+14,y+14,4);line(x-14,y+14,x+14,y-14,4)
 t(154,628,'1轴');t(402,689,'2轴');t(867,765,'3轴')
 t(1293,550,'减速器');arrow(1204,550,1054,624)
 for y in [960,1009]:box(155,y,275,y+37)
 t(497,997,'联轴器');arrow(404,997,283,1003)
 d.rounded_rectangle((111,1094,319,1256),20,fill=255,outline=0,width=5)
 t(215,1175,'电动机',41)
 t(979,1087,'展开式二级斜齿圆柱齿轮减速器',37)
 im.save(src/'传动简图.png')
def diagram():
 new(1700,1750)
 pos=[0,62,140,214]; X=lambda q:264+6*q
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
   arrow(x,y+sg*78,x,y);t(x,y+sg*94,f'{v:+.0f}',34)
 for y,k,label,mul in [(815,1,'水平弯矩',1.75),(927,2,'竖直弯矩', .76),(1410,3,'合成弯矩',.78),(1660,4,'转矩',1.05)]:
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
   for j,dx in [(2,-66),(3,70),(7,-72),(8,81)]:
    a=data[j];v=a[1];t(X(a[0])+dx,y-v*mul+(-23 if v>0 else 32),f'{v:.2f}',32)
  if k==2:
   for j in (2,7):
    a=data[j];t(X(a[0])-53,y-a[k]*mul+32,f'{a[k]:.2f}',34)
  if k==3:
   for j in (2,7):
    a=data[j];t(X(a[0])+(-62 if j==2 else 78),y-a[k]*mul-25,f'{a[k]:.2f}',34)
  if k==4:t(X(101),y-power[2][3]*mul-32,f'{power[2][3]:.2f}',35)
 t(851,1719,'A、B 为两轴承支点，C、D 分别为齿轮 2、3 的齿宽中面',34)
 im.save(src/'中间轴弯扭图.png')
if __name__=='__main__':scheme();diagram()
