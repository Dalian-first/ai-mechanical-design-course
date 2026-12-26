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
 new(1600,790)
 box(382,92,1080,195,5)
 box(914,73,1072,214,5)
 line(993,20,993,370)
 for yy in (42,242):
  for dy in (-7,7):line(964,yy+dy,1022,yy+dy,4)
 arrow(539,48,304,48);t(424,22,'F',40)
 arrow(510,144,751,144);t(452,144,'v',43)
 t(1232,140,'卷筒  Φ280',41)
 box(939,270,1047,301);box(939,308,1047,339)
 t(1203,307,'联轴器',38)
 box(467,371,1213,717)
 line(75,507,590,507);d.rounded_rectangle((17,442,226,572),30,fill=255,outline=0,width=4)
 t(123,507,'电动机',42)
 for x in [265,304]:box(x,462,x+32,552,4)
 box(367,442,467,572,4)
 for x in [398,442]:
  for y in [500,514]:line(x-13,y,x+13,y,3)
 t(301,409,'联轴器',38);t(416,615,'Ⅰ',40)
 for x in [699,993]:
  for y in [371,717]:
   for j in [-7,7]:line(x+j,y-22,x+j,y+22,3)
  line(x,371 if x==699 else 284,x,717,4)
 for pts in [[(524,419),(877,419),(817,460),(584,460)],[(524,419),(584,460),(584,554),(524,595)]]:
  d.line(pts+pts[:1],fill=0,width=5)
 t(553,507,'×',34);t(699,439,'×',34)
 t(830,507,'直齿锥齿轮',36)
 box(631,574,767,669);box(767,585,1193,658)
 for x in [699,993]:t(x,622,'×',40)
 t(699,755,'Ⅱ',39);t(993,755,'Ⅲ',39);t(1396,614,'斜齿圆柱齿轮',39)
 arrow(1396,658,1198,643)
 im.save(src/'传动简图.png')
def diagram():
 new(1700,1750)
 pos=mid["positions"]; X=lambda q:264+4.24*q
 for j,q in enumerate(pos):
  x=X(q);t(x,34,['A','C','D','B'][j],42)
  for y in range(66,1698,24):line(x,y,x,y+14,2,115)
 for j,(a,b) in enumerate(zip(pos,pos[1:])):
  x=X(a);z=X(b);arrow((x+z)/2,104,x,104);arrow((x+z)/2,104,z,104)
  t((x+z)/2,72,f"{b-a:.2f}",32)
 t(125,75,'s / mm',36)
 r=mid['R'];fx,fy,fz=mid['forces']
 for y,q,values in [(267,'Fx / N',[r[0],*fx,r[1]]),(506,'Fz / N',[r[2],*fz,r[3]])]:
  t(113,y,q,37);line(X(0),y,X(308),y,6)
  for v,p in zip(values,pos):
   x=X(p);sg=1 if v>0 else -1
   arrow(x,y+sg*70,x,y);t(x,y+sg*96,f'{v:+.0f}',34)
 for y,k,label,mul in [(855,1,'水平弯矩',1.92),(977,2,'竖直弯矩',.74),(1440,3,'合成弯矩',.76),(1660,4,'转矩',1.00)]:
  t(113,y-21,label,37);t(113,y+23,'N·m',32);line(X(0),y,X(308),y,3)
  data=mid['vals']
  pts=[]
  if k<3:pts=[(a[0],a[k]) for a in data]
  if k==3:
   for a,b in zip(data,data[1:]):
    for j in range(16):
     h=j/16;pts.append((a[0]*(1-h)+b[0]*h,hypot(a[1]*(1-h)+b[1]*h,a[2]*(1-h)+b[2]*h)))
   pts.append((308,0))
  if k==4:pts=[(0,0),(73,0),(73,power[2][3]),(pos[2],power[2][3]),(pos[2],0),(308,0)]
  d.line([(X(a),y-v*mul) for a,v in pts],width=6,fill=0)
  if k==1:
   for j,dx in [(3,-91),(4,87),(9,-84),(10,87)]:
    a=data[j];v=a[1];t(X(a[0])+dx,y-v*mul+(-46 if v>0 else 31),f'{v:.2f}',32)
  if k==2:
   for j in (3,9):
    a=data[j];t(X(a[0])-53,y-a[k]*mul+32,f'{a[k]:.2f}',34)
  if k==3:
   for j in (3,10):
    a=data[j];t(X(a[0])+(-72 if j==3 else 78),y-a[k]*mul-30,f'{a[k]:.2f}',34)
  if k==4:t(X(156),y-power[2][3]*mul-32,f'{power[2][3]:.2f}',35)
 t(851,1719,'A、B 为两轴承支点，C、D 分别为齿轮 3、2 的载荷作用点',34)
 im.save(src/'中间轴弯扭图.png')
if __name__=='__main__':scheme();diagram()
