"""毫米坐标的工程图双格式输出。依赖 reportlab、ezdxf，Windows SimHei。"""
from pathlib import Path
from math import *
import ezdxf
from ezdxf.enums import TextEntityAlignment as A
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
pdfmetrics.registerFont(TTFont('cn','C:/Windows/Fonts/simhei.ttf'))
OUT=Path(__file__).resolve().parent.parent/'图纸'
OUT.mkdir(exist_ok=True)
weights={'V':50,'H':25,'T':25,'C':18,'F':18,'D':25,'B':70,'G':13}
class Sheet:
 def __init__(self,name,title,number,size='A2',scale='1:1',material='组合件'):
  self.path=OUT/name
  self.lines=set()
  W,H={'A2':(594,420),'A1':(841,594),'A0':(1189,841),'A3':(420,297)}[size]
  self.W,self.H=W,H
  self.c=c=Canvas(str(self.path)+'.pdf',pagesize=(W*mm,H*mm))
  c.setTitle(number+'  '+title);c.setAuthor('机械设计课程设计');c.setSubject('链式运输机   题目 6   数据编号 3');c.scale(mm,mm)
  self.d=d=ezdxf.new('R2010',setup=True);d.units=4
  self.m=d.modelspace()
  d.styles.add('ZH',font='simhei.ttf')
  for l,w in weights.items():
   d.layers.add(l,linetype={'C':'CENTER','H':'DASHED'}.get(l,'CONTINUOUS'),color=8 if l=='G' else 7,lineweight=w)
  self.rect(25,10,W-35,H-20,'B')
  x=W-180
  self.rect(x,10,170,44);self.line(x,26,x+170,26);self.line(x,40,x+170,40)
  for i in [50,112]:self.line(x+i,10,x+i,26,'D')
  self.text(x+85,47,title,6.4)
  self.text(x+85,33,number+'    '+size+'    比例 '+scale+'    '+material,4.3)
  self.text(x+3,18,'设计',3.6,'l');self.text(x+54,18,'校核',3.6,'l');self.text(x+141,18,'题 6   组 3    共 1 张',3.6)
 def pen(self,l):
  self.c.setStrokeGray(.8 if l=='G' else 0)
  self.c.setLineWidth(weights[l]*.01);self.c.setDash({'C':[12,2,1,2],'H':[4,2]}.get(l,[]))
 def line(self,x,y,X,Y,l='V'):
  if hypot(X-x,Y-y)<1e-7:return
  # 公共配合边与连续尺寸的界线可能重合，同一图层的同段线只绘一次。
  seg=(l,*sorted([(round(x,5),round(y,5)),(round(X,5),round(Y,5))]))
  if seg in self.lines:return
  self.lines.add(seg)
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
  t=str(t).replace('Ø','Φ').replace('⌀','Φ').replace('∅','Φ')
  c=self.c;c.saveState();c.translate(x,y);c.rotate(rot);c.setFont('cn',h)
  {'c':c.drawCentredString,'l':c.drawString,'r':c.drawRightString}[align](0,-.34*h,t);c.restoreState()
  self.m.add_text(t,height=.76*h,dxfattribs={'style':'ZH','rotation':rot,'layer':l}).set_placement((x,y),align={'c':A.MIDDLE_CENTER,'l':A.MIDDLE_LEFT,'r':A.MIDDLE_RIGHT}[align])
 def arrow(self,x,y,X,Y):
  self.line(x,y,X,Y,'D')
  a=atan2(Y-y,X-x)
  for off in (-.19,.19): self.line(X,Y,X-3.7*cos(a+off),Y-3.7*sin(a+off),'D')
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




class View:
 """零件坐标（mm）到图幅坐标。标注按真实尺寸，字高与箭头按纸面毫米。"""
 def __init__(self,s,ox,oy,k=2/3):
  self.s,self.ox,self.oy,self.k=s,ox,oy,k
 def x(self,x):return self.ox+x*self.k
 def y(self,y):return self.oy+y*self.k
 def line(self,x,y,u,v,l='V'):self.s.line(self.x(x),self.y(y),self.x(u),self.y(v),l)
 def rect(self,x,y,w,h,l='V'):self.s.rect(self.x(x),self.y(y),self.k*w,self.k*h,l)
 def circle(self,x,y,r,l='V'):self.s.circle(self.x(x),self.y(y),self.k*r,l)
 def arc(self,x,y,r,a,b,l='V'):self.s.arc(self.x(x),self.y(y),self.k*r,a,b,l)
 def poly(self,pts,l='V',closed=False):self.s.poly([(self.x(x),self.y(y)) for x,y in pts],l,closed)
 def text(self,x,y,t,h=4,align='c',rot=0,l='T'):self.s.text(self.x(x),self.y(y),t,h,align,rot,l)
 def arrow(self,x,y,u,v):self.s.arrow(self.x(x),self.y(y),self.x(u),self.y(v))
 def dim(self,x,u,y,v,w,t=None):self.s.dim(self.x(x),self.x(u),self.y(y),self.y(v),self.y(w),t or f'{abs(u-x):g}')
 def vdim(self,y,v,x,u,w,t=None):self.s.vdim(self.y(y),self.y(v),self.x(x),self.x(u),self.x(w),t or f'{abs(v-y):g}')
 def hatch(self,x,y,w,h,g=3.5,flip=False):self.s.hatch(self.x(x),self.y(y),w*self.k,h*self.k,g,flip)
 def xmark(self,x,y,r):
  self.line(x-r,y,x+r,y,'C')
  self.line(x,y-r,x,y+r,'C')
 def note(self,x,y,u,v,w,msg,h=4):
  self.arrow(u,v,x,y)
  self.line(u,v,u+w,v,'D')
  self.text(u+w/2,v+3.5/self.k,msg,h)
 def tag(self,n,x,y,u,v):
  x,y,u,v=self.x(x),self.y(y),self.x(u),self.y(v)
  self.s.arrow(u+(5.5 if x>=u else -5.5),v-3,x,y)
  self.s.line(u-5.5,v-3,u+5.5,v-3)
  self.s.text(u,v+1,str(n),5.5)
 def paint(self,segments,step=3.5,flip=False):
  """逐扫描线配对，内孔留空；反向时关于 y 轴镜像。"""
  gap=step/self.k; side=-1 if flip else 1
  ss=[[x*side,y,u*side,v] for x,y,u,v in segments]
  bounds=[y-x for x,y,u,v in ss]+[v-u for x,y,u,v in ss]
  for it in range(floor(min(bounds)/gap),ceil(max(bounds)/gap)+1):
   k=it*gap
   xx=sorted(x+(u-x)*(k-y+x)/(v-u-y+x) for x,y,u,v in ss if min(y-x,v-u)<=k<max(y-x,v-u))
   for a,b in zip(xx[::2],xx[1::2]):self.line(a*side,a+k,b*side,b+k,'F')
 def shape(self,pts,flip=False,step=3.5):
  self.poly(pts,closed=True)
  self.paint([(*a,*b) for a,b in zip(pts,pts[1:]+pts[:1])],step,flip)

def table(s,x,y,widths,rows,step=10,h=4):
 w=sum(widths)
 s.rect(x,y-step*len(rows),w,step*len(rows))
 for j in range(1,len(widths)):
  a=x+sum(widths[:j])
  s.line(a,y,a,y-step*len(rows),'D')
 for i,r in enumerate(rows):
  if i:s.line(x,y-i*step,x+w,y-i*step,'V' if i==1 else 'D')
  for j,t in enumerate(r):
   s.text(x+sum(widths[:j])+widths[j]/2,y-step*(i+.5),t,h if i else h+.2)

