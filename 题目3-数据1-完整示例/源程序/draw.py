"""毫米坐标的工程图双格式输出。依赖 reportlab、ezdxf，长仿宋与 ISOCPEUR 斜体。"""
from pathlib import Path
from math import *
import ezdxf
from ezdxf.enums import TextEntityAlignment as A
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
pdfmetrics.registerFont(TTFont('cn','C:/Windows/Fonts/hyswlongfangsong.ttf'))
import re
pdfmetrics.registerFont(TTFont('iso','C:/Windows/Fonts/isocpeui.ttf'))
CAP=1320/2048
def iso_string(t):
 return str(t).replace('Φ','⌀').replace('Ø','⌀').replace('∅','⌀').replace('∶',':')
def nominal(h):
 # 表1-7、图1-23，主体数字3.5，偏差与上下标2.5。较大字号用于图号、件号及视图。
 return 1.8 if h<2.65 else 2.5 if h<3.75 else 3.5 if h<5.4 else 5 if h<8.6 else 7
def iso_width(t,h):
 return pdfmetrics.stringWidth(iso_string(t),'iso',nominal(h)/CAP)
OUT=Path(__file__).resolve().parent/'基础图'
OUT.mkdir(exist_ok=True)
weights={'V':50,'H':25,'T':25,'C':25,'F':18,'D':25,'B':70,'G':13}
class Sheet:
 def __init__(self,name,title,number,size='A2',scale='1:1',material='组合件'):
  self.path=OUT/name
  W,H={'A2':(594,420),'A1':(841,594),'A0':(1189,841),'A3':(420,297)}[size]
  self.W,self.H=W,H
  self.c=c=Canvas(str(self.path)+'.pdf',pagesize=(W*mm,H*mm))
  c.setTitle(title);c.scale(mm,mm)
  self.d=d=ezdxf.new('R2010',setup=True);d.units=4
  self.m=d.modelspace()
  d.styles.add('ZH',font='hyswlongfangsong.ttf').set_extended_font_data('HYSWLongFangSong')
  iso=d.styles.add('ISO_DIM',font='isocpeui.ttf')
  iso.set_extended_font_data('ISOCPEUR',italic=True)
  for l,w in weights.items():
   d.layers.add(l,linetype={'C':'CENTER','H':'DASHED'}.get(l,'CONTINUOUS'),color=8 if l=='G' else 7,lineweight=w)
  self.rect(25,10,W-35,H-20,'B')
  # D15 表1-4，图1-3、1-6。X型留装订边，四边中点由纸边进框5。
  for v,w in [(0,30),(W,W-15)]:self.line(v,H/2,w,H/2,'V')
  for v,w in [(0,15),(H,H-15)]:self.line(W/2,v,W/2,w,'V')
  # 图23-2，外框180×56，80更改与签字区，50材料及比例区，50名称代号区。
  x=W-190
  def h(a,b,z,k='D'): self.line(x+a,z,x+b,z,k)
  def v(a,z,j,k='D'): self.line(x+a,z,x+a,j,k)
  def tx(a,z,msg,ht=3.5):
   if msg:self.text(x+a,z,msg,ht)
  h(0,180,66,'V')
  for a in [0,80,130]:v(a,10,66,'V')
  for z in range(17,66,7):h(0,80,z,'V' if z==38 else 'D')
  for a in (10,20,36,52,64):v(a,38,66)
  for a in (12,24,40,52,64):v(a,10,38)
  for a,label in zip((5,15,28,44,58,72),('标记','处数','分区','更改文件号','签名','年、月、日')):tx(a,41.5,label)
  for a,label in zip((6,18,32,46,58,72),('设计','签名','年月日','标准化','签名','年月日')):tx(a,34.5,label)
  for a,z,msg in [(6,27.5,'制图'),(6,20.5,'审核'),(6,13.5,'工艺'),(46,13.5,'批准')]:tx(a,z,msg)
  for z in [38,28,19]:h(80,130,z,'V')
  for a in [106,118]:v(a,19,38,'V')
  for a in [86.5,93,99.5]:v(a,19,28)
  for a,msg in [(93,'阶段标记'),(112,'重量'),(124,'比例')]:tx(a,33,msg)
  tx(124,23.5,scale,4.6)
  tx(105,14.5,'共 1 张   第 1 张')
  if material and material!='组合件':tx(105,52,material,6.4)
  for z in [49,31]:h(130,180,z,'V')
  h(130,180,19)
  tx(155,57.5,'机械设计课程设计',5)
  if '减速器' in title:
   tx(155,43.8,'展开式二级斜齿',5);tx(155,36.5,'圆柱齿轮减速器',5)
  elif '中间轴' in title:
   tx(155,44,'中间轴',5);tx(155,36.5,'（低速级齿轮轴）',3.5)
  elif '草图' in title:
   tx(155,44,'三视图布置草图',5);tx(155,36.5,'（手绘参考）',3.5)
  else:tx(155,40,title,6.8)
  tx(155,25,number,6.5)
  # 第一角投影，圆台小端向右，小端端视图放左侧。
  u=x+150
  self.poly([(u+6,11.5),(u+13,13),(u+13,16),(u+6,17.5)],'V',True)
  for rad in [3,1.5]: self.circle(u,14.5,rad)
  self.line(u-4,14.5,u+14,14.5,'C');self.line(u,10.8,u,18.2,'D')
 def pen(self,l):
  self.c.setStrokeGray(.8 if l=='G' else 0)
  self.c.setLineWidth(weights[l]*.01);self.c.setDash({'C':[12,2,1,2],'H':[4,2]}.get(l,[]))
 def line(self,x,y,X,Y,l='V'):
  if hypot(X-x,Y-y)<1e-7:return
  self.pen(l);self.c.line(x,y,X,Y);self.m.add_line((x,y),(X,Y),dxfattribs={'layer':l})
 def rect(self,x,y,w,h,l='V'):
  self.poly([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],l,True)
 def poly(self,pts,l='V',closed=False):
  ps=list(pts)
  if closed:ps.append(ps[0])
  for a,b in zip(ps,ps[1:]):self.line(*a,*b,l)
 def circle(self,x,y,r,l='V'):
  self.pen(l);self.c.circle(x,y,r);self.m.add_circle((x,y),r,dxfattribs={'layer':l})
 def arc(self,x,y,r,a,b,l='V'):
  self.pen(l);self.c.arc(x-r,y-r,x+r,y+r,a,(b-a)%360)
  self.m.add_arc((x,y),r,a,b,dxfattribs={'layer':l})
 def text(self,x,y,t,h=4,align='c',rot=0,l='T'):
  t=iso_string(t).replace('–','－')
  # 工程尺寸、平键、孔组和螺纹使用15度斜体。正文保留中文字体。
  cn=any(ord(a) not in pdfmetrics.getFont('iso').face.charWidths for a in t)
  if cn:h=3.5 if h<4.3 else 5 if h<6 else 7
  if cn and '⌀' in t:
   runs=re.split(r'(⌀[0-9.×]+)',t)
   ww=[iso_width(a,h) if a.startswith('⌀') else pdfmetrics.stringWidth(a,'cn',h) for a in runs]
   u=-sum(ww)*{'c':.5,'r':1,'l':0}[align]
   for a,w in zip(runs,ww):
    if a:self.text(x+u*cos(radians(rot)),y+u*sin(radians(rot)),a,h,'l',rot,l)
    u+=w
   return
  if not cn:h=nominal(h)/.76
  c=self.c;c.saveState()
  # 对右斜字的实际字面居中
  if not cn:
   x-=.102*h*cos(radians(rot));y-=.102*h*sin(radians(rot))
  c.translate(x,y);c.rotate(rot)
  c.setFont('cn' if cn else 'iso',h if cn else h*.76/CAP)
  {'c':c.drawCentredString,'l':c.drawString,'r':c.drawRightString}[align](0,(-.305 if cn else -.38)*h,t);c.restoreState()
  self.m.add_text(t,height=(715/1024 if cn else .76)*h,dxfattribs={'style':'ZH' if cn else 'ISO_DIM','rotation':rot,'layer':l}).set_placement((x,y),align={'c':A.MIDDLE_CENTER,'l':A.MIDDLE_LEFT,'r':A.MIDDLE_RIGHT}[align])
 def arrow(self,x,y,X,Y,*,half=.25):
  self.line(x,y,X,Y,'D')
  a=atan2(Y-y,X-x)
  # 图3-3(a)，粗实线0.5，箭头长3.5，宽0.5，尾部内收。
  u,v=cos(a),sin(a)
  pts=[(X,Y),(X-3.5*u-half*v,Y-3.5*v+half*u),(X-3.12*u,Y-3.12*v),(X-3.5*u+half*v,Y-3.5*v-half*u)]
  b=self.c.beginPath();b.moveTo(*pts[0]);b.lineTo(*pts[1]);b.lineTo(*pts[2]);b.lineTo(*pts[3]);b.close()
  self.c.drawPath(b,fill=1,stroke=0)
  for j in (1,3):self.m.add_solid([pts[0],pts[j],pts[2]],dxfattribs={'layer':'D'})
 def mark(self,x,y,r=1.0):
  self.c.circle(x,y,r,stroke=0,fill=1)
  self.m.add_lwpolyline([(x-r/2,y,1),(x+r/2,y,1)],format='xyb',close=True,dxfattribs={'layer':'D','const_width':r})
 def stacked(self,x,y,base,upper,lower,angle=0,h=4.5,kind='value'):
  # 以基本尺寸中心为局部坐标基准。零偏差保留为单个 0。
  def pos(u,v):
   return (x-v,y+u) if angle==90 else (x+u,y+v)
  def w(t,size):return iso_width(t,size)
  h=3.5/.76 if h>=3.75 else 2.5/.76
  sub=(2.5 if h>4 else 1.8)/.76; b=w(base,h); tw=max(w(t,sub) for t in [upper,lower])
  gap=(.25 if kind=='fit' else .17)*h; pad=.57*h if kind=='both' else 0
  left=-(b+gap+tw+2*pad)/2
  mid=left+b+gap+pad+tw/2
  self.text(*pos(left+b/2,-.30*h if kind=='fit' else -.395*h+.38*(h-sub)),base,h,'c',angle)
  if kind=='both':
   for sign in (-1,1):
    # 直接绘制括号以避免不同 CAD 字库的括号宽度差异。
    u=mid+sign*(tw/2+.09*h)
    self.poly([pos(u+sign*(.28*h*cos(t*pi/18)),.77*h*sin(t*pi/18)) for t in range(-9,10)],'D')
  if kind=='fit':self.line(*pos(mid-tw/2-.48,.11*h),*pos(mid+tw/2+.48,.11*h),'D')
  for sign,t in [(1,upper),(-1,lower)]:
   off=0 if kind=='fit' else (w(t,sub)-tw)/2
   # D13 图3-23。将零偏差定位到另一偏差小数点前的个位，正负号计入宽度。
   if kind!='fit' and t=='0':
    partner=lower if sign==1 else upper
    whole=partner.split('.')[0]
    off=-tw/2+w(whole,sub)-w(whole[-1],sub)/2
   self.text(*pos(mid+off+(.09*h*sign if kind=='fit' else 0),h*(.11+sign*.415 if kind=='fit' else sign*.395)),t,sub,'c',angle)
 def tolerance(self,a,b,ya,yb,z,value,upper,lower,*,vertical=False,ratio=1):
  # 以图上实际长度定义 CAD 尺寸，局部放大图设置独立测量比例。
  assert abs(abs(b-a)/ratio-float(value))<1e-6
  space=self.m
  p1,p2,loc=((ya,a),(yb,b),(z,a)) if vertical else ((a,ya),(b,yb),(a,z))
  angle=90 if vertical else 0
  q=space.add_linear_dim(loc,p1,p2,angle=angle,dxfattribs={'layer':'D'},
      override={'dimlfac':1/ratio,'dimscale':1.0,'dimtxt':3.5,'dimasz':3.6,'dimtad':1,'dimgap':1.,'dimdec':1,'dimzin':8,'dimdsep':46,'dimexe':2.,'dimexo':0.,'dimtih':0,'dimtoh':0})
  q.set_tolerance(float(upper),-float(lower),hfactor=.72,align=1,dec=2,leading_zeros=True,trailing_zeros=True)
  q.commit()
  m=(a+b)/2; tx,ty=((z-4.7,m) if vertical else (m,z+4.7))
  block=self.d.blocks.new_anonymous_block('D')
  q.dimension.dxf.geometry=block.name
  q.dimension.dxf.text_midpoint=(tx,ty,0)
  self.m=block
  for xx,yy in ((a,ya),(b,yb)):
   end=z+copysign(2,z-yy)
   if vertical:self.line(yy,xx,end,xx,'D');self.arrow(z,m,z,xx)
   else:self.line(xx,yy,xx,end,'D');self.arrow(m,z,xx,z)
  self.stacked(tx,ty,value,upper,lower,angle)
  self.m=space
 def dim(self,x1,x2,y1,y2,ydim,t=None):
  for x,y in [(x1,y1),(x2,y2)]:self.line(x,y,x,ydim+copysign(2,ydim-y),'D')
  m=(x1+x2)/2
  for x in [x1,x2]:self.arrow(m,ydim,x,ydim)
  self.text(m,ydim+3.1,f'{abs(x2-x1):g}' if t is None else t,3.8)
 def vdim(self,y1,y2,x1,x2,xdim,t=None):
  for y,x in [(y1,x1),(y2,x2)]:self.line(x,y,xdim+copysign(2,xdim-x),y,'D')
  m=(y1+y2)/2
  for y in [y1,y2]:self.arrow(xdim,m,xdim,y)
  self.text(xdim-3.1,m,f'{abs(y2-y1):g}' if t is None else t,3.8,'c',90)
 def hatch(self,x,y,w,h,g=4,flip=False):
  for i in range(1,ceil((w+h)/g)):
   v=i*g; a=max(0,v-h);b=min(v,w)
   if b>a:self.line(x+(w-a if flip else a),y+v-a,x+(w-b if flip else b),y+v-b,'F')
 def save(self):
  self.c.showPage(); self.c.save()
  self.d.set_modelspace_vport(self.H*1.1,center=(self.W/2,self.H/2))
  self.d.saveas(str(self.path)+'.dxf')
  test=ezdxf.readfile(str(self.path)+'.dxf')
  assert not test.audit().errors
  print(self.path.name,len(test.modelspace()))
