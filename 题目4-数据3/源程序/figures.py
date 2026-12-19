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
 new(1530,1130)
 # 题目4。两根同轴轴线间留空，右侧中间轴贯通。
 box(292,78,444,253);line(368,25,368,638);line(368,721,368,1076)
 line(309,108,1140,108);line(309,225,1140,225);line(309,108,309,225)
 d.line([(1140,108),(1108,140),(1160,190),(1140,225)],fill=0,width=5)
 arrow(945,170,683,170);t(818,136,'v',45);arrow(1140,168,1380,168);t(1280,123,'F',46)
 t(190,170,'卷筒',43);arrow(239,170,285,170);t(902,59,'运输带',44)
 for x,y in [(368,52),(368,274),(368,442),(368,627),(368,733),(368,915),(747,442),(747,915)]:
  for a in (-11,11):line(x-38,y+a,x+38,y+a,4)
 for y in (310,362):box(301,y,435,y+36)
 t(648,351,'联轴器');arrow(565,352,444,362)
 d.rounded_rectangle((38,442,1090,915),radius=40,outline=0,width=5)
 line(747,397,747,955)
 for x,x1,y in [(80,656,502),(656,838,502),(277,459,768),(459,1035,768)]:box(x,y,x1,y+91)
 for x,y in [(368,548),(747,548),(368,813),(747,813),(368,1042),(1320,1042)]:
  line(x-14,y-14,x+14,y+14,4);line(x-14,y+14,x+14,y-14,4)
 t(245,881,'Ⅰ',42);t(807,677,'Ⅱ',42);t(244,470,'Ⅲ',42)
 t(1338,517,'减速器');arrow(1248,517,1092,620)
 line(1320,644,1320,702);line(1320,894,1320,1078);box(1208,699,1432,898);t(1320,795,'电动机',45)
 box(215,988,521,1092);box(1266,988,1374,1092)
 line(215,1011,1374,1011);line(215,1073,1374,1073)
 t(942,959,'普通 V 带',43);arrow(931,985,931,1011)
 t(169,677,'独立内支承',38);arrow(272,668,331,629);arrow(272,687,331,725)
 im.save(src/'传动简图.png')
def diagram():
 new(1700,1750)
 pos=[0,60,208,304]; X=lambda q:264+4.28*q
 for j,q in enumerate(pos):
  x=X(q);t(x,34,['A','C','D','B'][j],42)
  for y in range(66,1698,24):line(x,y,x,y+14,2,115)
 for j,(a,b) in enumerate(zip(pos,pos[1:])):
  x=X(a);z=X(b);arrow((x+z)/2,104,x,104);arrow((x+z)/2,104,z,104)
  t((x+z)/2,72,str(b-a),32)
 t(125,75,'y / mm',36)
 r=mid['R'];fx,fy,fz=mid['forces']
 for y,q,values in [(267,'Fx / N',[r[0],*fx,r[1]]),(506,'Fz / N',[r[2],*fz,r[3]])]:
  t(113,y,q,37);line(X(0),y,X(304),y,6)
  for v,p in zip(values,pos):
   x=X(p);sg=1 if v>0 else -1
   arrow(x,y+sg*78,x,y);t(x,y+sg*105,f'{v:+.0f}',34)
 for y,k,label,mul in [(668,1,'水平弯矩',.44),(1146,2,'竖直弯矩',.256),(1430,3,'合成弯矩',.24),(1660,4,'转矩',.35)]:
  t(113,y-21,label,37);t(113,y+23,'N·m',32);line(X(0),y,X(304),y,3)
  data=mid['vals']
  pts=[]
  if k<3:pts=[(a[0],a[k]) for a in data]
  if k==3:
   for a,b in zip(data,data[1:]):
    for j in range(16):
     h=j/16;pts.append((a[0]*(1-h)+b[0]*h,hypot(a[1]*(1-h)+b[1]*h,a[2]*(1-h)+b[2]*h)))
   pts.append((304,0))
  if k==4:pts=[(0,0),(60,0),(60,power[2][3]),(208,power[2][3]),(208,0),(304,0)]
  d.line([(X(a),y-v*mul) for a,v in pts],width=6,fill=0)
  if k==1:
   for j,dx in [(3,-91),(4,87),(9,-84),(10,87)]:
    a=data[j];v=a[1];t(X(a[0])+dx,y-v*mul+(-23 if v>0 else 32),f'{v:.2f}',32)
  if k==2:
   for j in (3,9):
    a=data[j];t(X(a[0])-53,y-a[k]*mul-29,f'{a[k]:.2f}',34)
  if k==3:
   for j in (3,9):
    a=data[j];t(X(a[0])+(-72 if j==3 else 78),y-a[k]*mul-25,f'{a[k]:.2f}',34)
  if k==4:t(X(134),y-power[2][3]*mul-32,f'{power[2][3]:.2f}',35)
 t(851,1719,'A、B 为两轴承支点，C、D 分别为齿轮 2、3 的齿宽中面',34)
 im.save(src/'中间轴弯扭图.png')
if __name__=='__main__':scheme();diagram()

