"""BT31 减速器装配图。外观使用三维模型消隐投影，轴向剖面按齿轮规定画法和名义轴段绘制。"""
from draw import Sheet,Path,pi,cos,sin
from calc import h,l
import json
proj=json.loads(Path(__file__).with_name('assembly_views.json').read_text(encoding='utf8'))
def axis(s,x,y,u,v):
 # 图册 1-4、1-5。短中心线连续，长轴线均分成首尾长画的细点画线。
 from math import hypot
 d=hypot(u-x,v-y)
 if d<1e-6:return
 if d<25:s.line(x,y,u,v,'F');return
 count=max(1,round((d-10)/17))
 seg=(d-5*count)/(count+1)
 def part(a,b):s.line(x+(u-x)*a/d,y+(v-y)*a/d,x+(u-x)*b/d,y+(v-y)*b/d,'F')
 for i in range(count+1):
  t=i*(seg+5)
  part(t,t+seg)
  if i<count:part(t+seg+2,t+seg+3)
def centre_views(s,x,y,rear,f):
 # 轴承盖、吊耳孔及盖上螺栓的轴线同时换算到图纸坐标。
 for u,R,r in [(0,52,46),(120,61,56),(260,76,71)]:
  a=x+f*u
  axis(s,a,y-R*f-4,a,y+R*f+4)
  s.circle(a,y,r*f,'C')
  for k in (0,2,3,5):
   t=pi/6+k*pi/3
   p=cos(t);q=sin(t)
   j=r*f;axis(s,a+(j-5.5*f-3)*p,y+(j-5.5*f-3)*q,a+(j+5.5*f+3)*p,y+(j+5.5*f+3)*q)
 for u,v,r in [(-30,165,10),(362,165,10),(410,-47,8)]:
  a=x+u*f;b=y+v*f;t=r*f+3.5
  axis(s,a-t,b,a+t,b);axis(s,a,b-t,a,b+t)
 axis(s,x-88*f-4,y,x+421*f+4,y)
 # B 向投影面对 +X 端，图右为模型 +Y。油标与放油塞共用轴向位置。
 axis(s,rear-110*f-4,y,rear+364*f+4,y)
 u=rear+107*f
 for z,R in ((-94,17),(-145,9.5)):
  b=y+z*f;d=R*f+2.8
  axis(s,u-d,b,u+d,b)
  axis(s,u,b-d,u,b+d)
def view_marks(s,x,y,b,f):
 # D15 图2-30、2-32b。起点在短粗画外端，朝下投射，字母水平书写。
 # 主视图左侧轴高尺寸界线在短粗线前止，右侧避开轴伸直径。
 a0=x-88*f-(21 if f==1 else 11)
 a1=x+421*f+(23 if f==1 else 20.5)
 for u,t in [(a0,1),(a1,-1)]:
  s.line(u,y,u+t*(12 if f==1 else 7),y,'B')
  s.arrow(u,y,u,y-11,half=.5)
  s.text(u-t*(6 if f==1 else 5.5),y-5.5,'A',6)
 # 右端油标比左端更具识别意义。投影移至图纸右上部，按图2-3标注向视图。
 dx=627 if f==1 else 361
 dy=y+80*f
 s.arrow(dx+11,dy,dx-11,dy,half=.5);s.text(dx,dy+5.4,'B',6)
 s.text(b+107*f,825 if f==1 else 565,'B',7)
def foot_sections(s,x,y,b,f):
 # 每个孔在两个投影上只定一次位。图 2-26：细波浪线止于底板的上下边。
 # 两端地脚沿孔轴局部剖开，479 和 230 分别在主视、B 向标注。
 lo=y-175*f;hi=y-155*f
 def slice_end(c,side):
  c0,c1=c-11*f,c+11*f
  for u in (c0,c1):s.line(u,lo,u,hi)
  axis(s,c,lo-2.5,c,hi+2.5)
  # 只在实体内铺同向等距的细剖面线。用直线 x+y=k 逐段求交并截断。
  def fill(pts):
   gap=4.8 if f==1 else 3.5
   ks=[i+j for i,j in pts]
   for k0 in range(int(min(ks)/gap),int(max(ks)/gap)+1):
    k=k0*gap;cut=[]
    for (u,v),(p,q) in zip(pts,pts[1:]+pts[:1]):
     if min(u+v,p+q)<=k<max(u+v,p+q):
      cut.append(u+(p-u)*(k-u-v)/(p+q-u-v))
    cut.sort()
    for l,r in zip(cut[::2],cut[1::2]):
     if r-l>.06:s.line(l,k-l,r,k-r,'F')
  out=c+22*f*side;u=c+11*f*side
  fill([(u,lo),(out,lo),(out,hi),(u,hi)])
  wave=[(c-side*f*(26+1.65*sin(2*pi*i/24)),lo+(hi-lo)*i/24) for i in range(25)]
  s.poly(wave,'D')
  fill([(2*c-u,lo),*wave,(2*c-u,hi)])
 for a,u in ((x-73*f,x+406*f),(b-8*f,b+222*f)):
  slice_end(a,-1);slice_end(u,1)
  s.dim(a,u,lo-2.5,lo-2.5,lo-(12 if f==1 else 9),str(round((u-a)/f)))
 m=x-73*f
 if f==1:
  s.dim(m-11,m+11,hi,hi,hi+17,'4×Φ22')
 else:
  for u in (m-5.5,m+5.5):
   s.line(u,hi,u,hi+12,'D')
   s.arrow(u+(-6 if u<m else 6),hi+10,u,hi+10)
  s.line(m-11.5,hi+10,m-24,hi+10,'D')
  s.text(m-16,hi+13.2,'4×Φ22',4.5)
def outside(s,name,x,y):
 for _,typ,*a in proj[name]:
  if typ=='line':
   # 键与键槽等宽，消隐计算会把两端贴合的轮廓延长到键槽底。
   # B 向仅露出轴颈表面以上的键端，槽内贴合部分被轴体遮挡。
   if name=='right' and a[0]==a[2]:
    if a[0] in (-103,-47) and a[1:4:2]==[11,18]:a[1]=15
    if a[0] in (259,359) and a[1:4:2]==[21.5,31.5]:a[1]=27.5
   s.line(x+a[0],y+a[1],x+a[2],y+a[3])
  if typ=='circle':s.circle(x+a[0],y+a[1],a[2])
  if typ=='arc':s.arc(x+a[0],y+a[1],*a[2:])
def flag(s,n,x,y,X,Y):
 start=X+(5.5 if x>X else -5.5)
 if n in (14,26):
  s.arrow(start,Y-3,x,y)
 else:
  s.line(start,Y-3,x,y,'D');s.mark(x,y,.82 if n in (17,18,19,22,28,29) else 1.1)
 # 手册图8-2a。序号基准线与指引线同为细实线，序号比尺寸数字大一号。
 s.line(X-5.5,Y-3,X+5.5,Y-3,'D')
 s.text(X,Y+1.6,str(n),9.2)
def section(s,X,Y,sk=False):
 def line(x,y,u,v,t='V'):
  if t!='C':s.line(X+x,Y+y,X+u,Y+v,t)
  elif sk:axis(s.s,(X+x)/2,(Y+y)/2,(X+u)/2,(Y+v)/2)
  else:axis(s,X+x,Y+y,X+u,Y+v)
 ext=7 if sk else 4
 def rect(x,y,w,t,hatch=0,layer='V'):
  s.rect(X+x,Y+y,w,t,layer)
  if hatch:s.hatch(X+x,Y+y,w,t,4.7,hatch<0)
 def circle(x,y,r,t='V'):s.circle(X+x,Y+y,r,t)
 def txt(x,y,a,h=4):s.text(X+x,Y+y,a,h)
 def hd(x,u,y,v,w,t=None):s.dim(X+x,X+u,Y+y,Y+v,Y+w,t)
 def vd(y,v,x,u,w,t=None):s.vdim(Y+y,Y+v,X+x,X+u,X+w,t)
 # 俯视，水平剖切
 # 下箱体轮廓及分箱面。
 def rounded(x,y,w,h,r,t):
  for u,v,p,q,i in [(x+r,y+r,-1,-1,180),(x+w-r,y+r,1,-1,270),(x+w-r,y+h-r,1,1,0),(x+r,y+h-r,-1,1,90)]:
   s.arc(X+u,Y+v,r,i,i+90,t)
  # 两长边在投影上被透盖、闷盖挡住，轮廓线不能穿过端盖剖面。
  for z in (y,y+h):
   for a,b in [(x+r,-52),(52,59),(181,184),(336,x+w-r)]:line(a,z,b,z,t)
  for z in (x,x+w):line(z,y+r,z,y+h-r,t)
 # 手册图2-77。A—A 沿上下箱体结合面，不在箱体的分箱面画剖面线。
 rounded(-95,-30,523,274,12,'V')
 for x0,x1 in [(-88,-52),(385,421)]:
  line(x0,-24,x0,238) if x0==-88 else line(x1,-24,x1,238)
  u=x1 if x0==-88 else x0
  line(u,20,u,194)
  for v in (-24,238):line(x0,v,x1,v)
 for x0,x1 in [(-52,-40),(40,70),(170,195),(325,385)]:
  for z in [-24,194]:
   for v in (z,z+44):line(x0,v,x1,v)
   for u in (x0,x1):
    if u not in (-52,385):line(u,z,u,z+44)
 # 地脚孔在主视、B 向局部剖出，A—A 不再叠印与剖分螺栓重合的虚线孔。
 def cross_cut(x,y,r):
  circle(x,y,r)
  # 剖分螺栓和圆锥销均被横切。结合面本身留白。
  for i in range(-3,4):
   k=(i+.5)*(4.5 if sk else 3.7)
   if 2*r*r>k*k:
    span=(2*r*r-k*k)**.5
    u=(k-span)/2;v=(k+span)/2
    line(x+u,y+v,x+v,y+u,'F')
 for x,y in [(-75,45),(408,169)]:
  cross_cut(x,y,4);line(x-4-ext,y,x+4+ext,y,'F');line(x,y-4-ext,x,y+4+ext,'F')
 for x in (-65,55,182,357):
  for y in (-7,221):
   circle(x,y,6.75);cross_cut(x,y,6)
   line(x-6.75-ext,y,x+6.75+ext,y,'F');line(x,y-6.75-ext,x,y+6.75+ext,'F')
 for x,d,D,w,co in [(0,35,80,21,104),(120,45,100,25,122),(260,60,130,31,152)]:
  for sign in [-1,1]:
   y=0 if sign<0 else 214
   for side in [-1,1]:
    def sym(a,b,c,e,k=0,ly='V'):
     rect(x+side*(a if side==1 else b),y+sign*(c if sign==1 else e),b-a,e-c,k,ly)
    r=d/2;R=D/2;dr=R-r
    # 图12-1、表12-22。A=(D-d)/2，钢球直径 A/2，滚道交角 60°。
    # 装配图 1∶1、网格 1∶2 都使用同一组几何。左侧规定画法，右侧通用画法。
    sym(r,R,-w/2,w/2)
    rb=dr/4;mid=(r+R)/2
    u=x+side*mid
    if side>0:
     line(u-dr/3,y,u+dr/3,y)
     line(u,y-w/3,u,y+w/3)
    else:
     # 两圈同斜率、同节距。剖面线裁剪到滚道的钢球轮廓。
     for direction in (-1,1):
      rr=u+direction*rb*.5
      dy=rb*sin(pi/3)
      for sy in (-1,1):
       line(rr,y+sy*dy,rr,y+sy*w/2)
     gap=5.4 if sk else 4.1
     for signk in (-1,1):
      left,right=sorted((signk*rb/2,signk*dr/2))
      for i in range(-10,11):
       k=(i+.28)*gap
       # 局部剖线满足 y=k-x，同时不穿越滚动体。
       a=max(left,k-w/2); b=min(right,k+w/2)
       v=2*rb**2-k*k
       if v>0:
        if signk<0:b=min(b,(k-v**.5)/2)
        else:a=max(a,(k+v**.5)/2)
       if b>a:line(u+a,y+k-a,u+b,y+k-b,'F')
     circle(u,y,rb)
     line(u,y-rb-1,u,y+rb+1,'F')
    sym(R-4,R,w/2,24,-1)
    thru=(x==0 and sign==-1) or (x==260 and sign==1)
    if thru:sym(r+6,co/2,24,34,-1)
    elif side==1:rect(x-co/2,y+(24 if sign==1 else -34),co,10,-1)
    if thru:
     sym(r,r+6,24,34)
     # 橡胶密封采用非金属网格剖面，区别于金属端盖。
     for flip in (False,True):
      s.hatch(X+x+(r if side>0 else -r-6),Y+y+(24 if sign>0 else -34),6,10,4,flip)
    rad=({0:20.5,120:29,260:36} if sign<0 else {0:20,120:27,260:36})[x]
    sym(rad,R+1.5,-23,-20.3,1)
  for sign in (-1,1):
   for a,b,r,ri in {0:[(10.5,35.5,20.5,17.5)],120:[(12.5,38,29,22.5)],260:[(15.5,35,36,30),(175,198.5,36,30)]}[x]:
    rect(x+(ri if sign==1 else -r),a,r-ri,b-a,-1)
 A=-110 if sk else -74;B=364 if sk else 302
 for x,steps in [(0,[(A,-40,30),(-40,35.5,35),(35.5,88.5,h['df'][0]),(88.5,203.5,40),(203.5,224.5,35)]),(120,[(-12.5,39,45),(39,86,50),(86,96,56),(96,102.5,52),(102.5,177.5,l['df'][0]),(177.5,201.5,54),(201.5,226.5,45)]),(260,[(-15.5,35,60),(35,95,68),(95,105,76),(105,174,65),(174,254,60),(254,B,55)])]:
  for a,b,d in steps:
    for sign in [-1,1]:
     u=x+sign*d/2
     if not sk and (a==A or b==B):
      z=-57 if a==A else 278
      line(u,a,u,z-2);line(u,z+2,u,b)
     else:line(u,a,u,b)
    R=d/2
    if a==steps[0][0]:line(x-R,a,x+R,a)
    else:
     for sign in (-1,1):line(x+sign*prev,a,x+sign*R,a)
    prev=R
  line(x-d/2,b,x+d/2,b)
  lo=steps[0][0]-ext;hi=steps[-1][1]+ext
  if sk:line(x,lo,x,hi,'C')
  elif x==0:
   # 断口两侧轮廓分开，中心线长画连续跨过断口。
   line(x,lo,x,-63,'C');line(x,-63,x,-51,'F');line(x,-51,x,hi,'C')
  else:
   sy=51 if x==120 else 123
   line(x,lo,x,sy+1,'C')
   if x==260:
    line(x,sy+10,x,272,'C');line(x,272,x,284,'F');line(x,284,x,hi,'C')
   else:line(x,sy+10,x,hi,'C')
 # 齿顶、分度线与啮合区，齿轮轴纵剖不画剖面线
 for g,x,x2,y,w1,w2,bore in [(h,0,120,62,53,48,50),(l,120,260,140,75,70,65)]:
  rf=g['df'][1]/2; r=bore/2; ca=g['da'][0]/2;cb=g['da'][1]/2
  for sign in [-1,1]:
   a=y-w1/2;b=y+w1/2
   line(x+sign*ca,a,x+sign*ca,b)
   for z in [a,b]:line(x+sign*g['df'][0]/2,z,x+sign*ca,z)
   line(x+sign*g['ds'][0]/2,a-3,x+sign*g['ds'][0]/2,b+3,'C')
   a=y-w2/2;b=y+w2/2
   s.hatch(X+x2+(r if sign>0 else -rf),Y+a,rf-r,w2,5.8,x2!=120);line(x2+sign*rf,a,x2+sign*rf,b)
   for z in (a,b):line(x2+sign*r,z,x2+sign*rf,z)
   line(x2+sign*r,a,x2+sign*r,b)
   line(x2+sign*cb,a,x2+sign*cb,b,'H' if sign<0 else 'V')
   for z in [a,b]:line(x2+sign*rf,z,x2+sign*cb if sign>0 else x+ca,z)
   if sign>0:line(x2+sign*g['ds'][1]/2,a-4,x2+sign*g['ds'][1]/2,b+4,'C')
 for x,y,w,k in [(0,(A-40)/2,8,56 if sk else 20),(120,62,14,45),(260,140,18,63),(260,(B+254)/2,16,100 if sk else 38)]:
   if x in (0,260) and y!=140:
    rad=w/2
    for sy in (-1,1):
     z=y+sy*(k/2-rad)
     start=0 if sy>0 else 180
     s.arc(X+x,Y+z,rad,start,start+180,'H')
     for sx in (-1,1):
      line(x+sx*rad,z,x+sx*rad,y+(0 if sk else sy*2),'H')
   elif sk:rect(x-w/2,y-k/2,w,k,0,'H')
   else:
    sy=51 if x==120 else 123
    for sg in (-1,1):
     u=x+sg*w/2
     line(u,y-k/2,u,sy+1,'H');line(u,sy+10,u,y+k/2,'H')
     line(x-w/2,y+sg*k/2,x+w/2,y+sg*k/2,'H')
 if not sk:
  for x,y,r in [(0,-57,18),(260,278,30)]:
   a=6 if x==0 else 14
   for off in [-2,2]:s.poly([(X+x-r,Y+y+off),(X+x+a,Y+y+off),(X+x+a+2,Y+y+off+1.6),(X+x+a+4,Y+y+off-1.6),(X+x+a+6,Y+y+off),(X+x+r,Y+y+off)],'D')
 hd(0,120,248,248,256,'120 ±0.027');hd(120,260,248,254,256,'140 ±0.030')
 vd(-30,244,428,428,458)
 vd(0,214,-95,-95,-111,'214')
 for z in (0,214):
  # 细点画线在右侧通用画法处断开，保留与粗实线十字形的间隙。
  for a,b in ((-95-ext,17.5),(40,142.5),(170,290),(325,428+ext)):
   line(a,z,b,z,'C')
  line(-111,z,-95-ext,z,'D')
 for x,y,t in [(9,150,'I'),(110,114,'II'),(275,54,'III')]:
  txt(x,y,t,6)
 if sk:return
 for n,x,y,u,v in [(3,-11,-67,-61,-78),(4,102,90,66,110),(5,174,65,191,29),(6,276,43,323,33),(7,334,145,373,163),(8,-31,2.6,-36.5,62),(9,86,-2.3,72,-61),(10,314,222,385,263),(11,-37,-29,-55,-51),(12,107,243,84,294),(13,93,29,45,30),(14,-38.5,23,-70,99),(15,123,74,140,135),(16,264,149,272,188),(17,263,290,300,306),(18,2,-64,42,-78),(19,409.5,170.5,463,191),(22,20,-31,44,-51)]:
  flag(s,n,X+x,Y+y,X+u,Y+v)
 # 轴毂配合用直径尺寸线。孔在上，轴在下，分隔线止于配合代号。
 for cx,sy,dia in [(120,51,50),(260,123,65)]:
  for sign in (-1,1):s.arrow(X+cx,Y+sy,X+cx+sign*dia/2,Y+sy)
  s.stacked(X+cx,Y+sy+4.95,'Φ'+str(dia),'H7','m6',h=4.8,kind='fit')


class Half:
 """按 1∶2 转换几何，标注保持真实值。"""
 def __init__(self,s):self.s=s
 def line(self,x,y,u,v,l='V'):self.s.line(x/2,y/2,u/2,v/2,l)
 def circle(self,x,y,r,l='V'):self.s.circle(x/2,y/2,r/2,l)
 def arc(self,x,y,r,a,b,l='V'):self.s.arc(x/2,y/2,r/2,a,b,l)
 def rect(self,x,y,w,h,l='V'):self.s.rect(x/2,y/2,w/2,h/2,l)
 def hatch(self,x,y,w,h,g,flip):self.s.hatch(x/2,y/2,w/2,h/2,2.7,flip)
 def text(self,x,y,t,h):self.s.text(x/2,y/2,t,4.2)
 def dim(self,x,u,y,v,w,t=None):self.s.dim(x/2,u/2,y/2,v/2,w/2,t or f'{abs(u-x):g}')
 def vdim(self,y,v,x,u,w,t=None):self.s.vdim(y/2,v/2,x/2,u/2,w/2,t or f'{abs(v-y):g}')
def sketch():
 s=Sheet('05-A1网格草图参考','三视图布置草图（手绘参考）','BT31-S','A1','1:2','')
 for i in range(40,666,5):s.line(i,80 if i<390 else 350,i,570,'G')
 for i in range(80,571,5):s.line(40,i,385 if i<350 else 665,i,'G')
 q=Half(s)
 section(q,260,322,True)
 outside(q,'front',260,920);outside(q,'right',926,920)
 centre_views(s,130,460,463,.5)
 s.vdim(372.5,460,82.5,73,62,'175');s.vdim(372.5,552.5,82.5,115,49,'360')
 foot_sections(s,130,460,463,.5)
 s.dim(82.5,344,372.5,372.5,354,'523')
 s.dim(408,645,452.5,446.25,354,'474')
 s.dim(408,443,467.5,467.5,488,'70')
 s.dim(590,645,473.75,473.75,495,'110')
 s.text(213,325,'A—A',6)
 view_marks(s,130,460,463,.5)
 s.text(420,329,'主视图与水平剖视图对正，B 向由右向左投射',5.6,'l')
 for j,t in enumerate(['图中尺寸取零件实际值，单位 mm。','网格边长 5 mm，按 1∶2 每格代表 10 mm。','Ⅰ 轴到Ⅱ轴 12 格，Ⅱ轴到Ⅲ轴 14 格。','两排轴承跨距 21.4 格，留足两轴伸空间。','由下排轴承中心线向上量 6.2、14 格，','分别得到高速、低速齿轮中面。','输入轴外伸 Φ30×70，输出轴外伸 Φ55×110。','外廓为 523×474×360，轴心高 175。','画完后按 A0 装配图复查安装尺寸与配合。']):
  s.text(420,306-21*j,t,4.7,'l')
 s.text(682,544,'A1 手绘顺序',7,'l')
 lines=['1  先在下方定位水平剖视图。','三轴中心线贯穿主视图。','绘制轴承、轴肩与轮毂。','高速齿宽 53 / 48。','低速齿宽 75 / 70。','高速外径 55.724 / 192.276。','低速外径 76.769 / 215.231。','座孔 Φ80、100、130。','2  在主视图标出剖切位置。','箱壁厚 10，剖分凸缘 16。','底板厚 20，地脚孔 4×Φ22。','3  画 B 向视图，对齐轴心高。','补油标、放油塞和两轴伸。','4  检查齿轮、轴与内壁间隙。','复核油面与两级浸油深度。','5  补全主要尺寸和标题栏。','用网格纸独立完成。']
 for i,t in enumerate(lines):s.text(682,507-i*25,t,4.7,'l')
 s.text(52,56,'题目 3   数据 1      展开式二级斜齿圆柱齿轮减速器',7.2,'l')
 s.text(52,35,'草图按 1∶2 排布，正式装配图按 1∶1 绘制。零件尺寸、技术要求和明细栏见 BT31-00。',4.9,'l')
 s.save()
def assembly():
 s=Sheet('01-减速器装配图','展开式二级斜齿圆柱齿轮减速器','BT31-00','A0','1:1','')
 x=183;y=620
 b=780
 outside(s,'front',x,y);outside(s,'right',b,y)
 centre_views(s,x,y,b,1)
 s.vdim(y-175,y,x-95,72,57,'175');s.vdim(y-175,y+185,x-95,x+128,39,'360')
 foot_sections(s,x,y,b,1)
 s.dim(x-95,x+428,445,445,420,'523')
 s.dim(b-110,b+364,y-15,y-27.5,423,'474')
 s.dim(b-110,b-40,y+15,y+15,669,'70')
 s.dim(b+254,b+364,y+27.5,y+27.5,691,'110')
 s.vdim(y-15,y+15,b-110,b-110,650,'Φ30 k6');s.vdim(y-27.5,y+27.5,b+364,b+364,1164,'Φ55 k6')
 s.dim(b-24,b+238,y+16,y+16,812,'262')
 for n,X,Y,u,v in [(1,207,511,170,479),(2,258,735,213,790),(20,323,797,381,819),(21,358,768,405,798),(23,504.49,655.5,563,702),(24,540,706,593,747),(25,540,533,566,497),(26,118,683,79,714),(27,395,773,466,819)]:
  flag(s,n,X,Y,u,v)
 # 在 B 向清楚可见的环面、塞头内指引件号，取代从主视图薄侧边引出。
 flag(s,28,b+118,y-87,940,547)
 flag(s,29,b+111,y-141,940,498)
 view_marks(s,x,y,b,1)
 section(s,x,105)
 s.text(306,401,'A—A',7)
 s.text(306,389,'两轴伸断开绘制',4.5)
 # 明细栏
 rows=[
 ('下箱体','BT31-02',1,'HT200'),('上箱盖','壁厚 10',1,'HT200'),('高速齿轮轴','25 齿  右旋',1,'40Cr'),('中间齿轮轴','BT31-03',1,'40Cr'),('高速级大齿轮','91 齿  左旋',1,'40Cr'),('低速轴','轴伸 Φ55',1,'40Cr'),('低速级大齿轮','BT31-04',1,'40Cr'),('深沟球轴承','6307',2,'轴承钢'),('深沟球轴承','6309',2,'轴承钢'),('深沟球轴承','6312',2,'轴承钢'),('透盖','输入、输出各 1',2,'HT200'),('闷盖','配各座孔',4,'HT200'),('定距套','按轴段配制',4,'45'),('封油盘','每轴两件',6,'钢'),('平键 B','14×9×45',1,'45'),('平键 B','18×11×63',1,'45'),('平键 A','16×10×100',1,'45'),('平键 A','8×7×56',1,'45'),('锥销','Φ8   1∶50',2,'45'),('通气器','M20',1,'组合件'),('观察孔盖','160×105×6',1,'钢板'),('轴伸密封圈','Φ35、Φ60 各 1',2,'橡胶'),('端盖螺钉','M6×22',36,'8.8级'),('剖分面螺栓','M12  两种长度',8,'8.8级'),('六角螺母','M12',8,'钢'),('平垫圈','M12 配套',16,'钢'),('孔盖螺钉','M6×16',6,'8.8级'),('油标','M24×1.5',1,'组合件'),('放油塞','M16×1.5',1,'钢')]
 # 第六版图 23-3。与 180 mm 标题栏同宽，栏头高 14，每行高 7，自下而上。
 # 代号仅填本套图号；规格置入名称或备注。没有称量数据的质量栏留空。
 xx=[999,1007,1047,1091,1099,1137,1147,1159,1179]
 y0=66;top=y0+14+len(rows)*7
 for i,u in enumerate(xx):
  if i==6:
   s.line(u,y0,u,y0+7,'D')
   s.line(u,y0+14,u,top,'D')
  else:s.line(u,y0,u,top,'V' if i in (0,8) else 'D')
 s.line(xx[0],y0,xx[-1],y0)
 s.line(xx[5],y0+7,xx[7],y0+7,'D')
 for i in range(len(rows)+1):
  s.line(xx[0],y0+14+7*i,xx[-1],y0+14+7*i,'V' if i in (0,len(rows)) else 'D')
 for i,t in ((0,'序号'),(3,'数量')):
  for j,ch in enumerate(t):s.text((xx[i]+xx[i+1])/2,y0+10.5-7*j,ch,3.5)
 for i,t in ((1,'代号'),(2,'名称'),(4,'材料'),(7,'备注')):
  s.text((xx[i]+xx[i+1])/2,y0+7,t,3.8)
 s.text((xx[5]+xx[7])/2,y0+10.5,'质量',3.5)
 for i,t in ((5,'单件'),(6,'总计')):s.text((xx[i]+xx[i+1])/2,y0+3.5,t,3.25)
 for i,(name,spec,qty,mat) in enumerate(rows,1):
  code=spec if spec.startswith('BT31') else ''
  note=''
  if not code:
   if i==11:note='各1';name='输入、输出透盖'
   elif i==22:note='各1';name='密封圈 ⌀35、⌀60'
   elif i==24:note='两种长度';name='剖分面螺栓 M12'
   elif i in (13,14):note=spec
   elif i==19:name='圆锥销 ⌀8';note='1∶50'
   elif i==21:name='观察孔盖';note='160×105×6'
   elif i==26:name='平垫圈 12'
   else:name+=' '+spec
  if i in (23,24,27):
   if i==24:name='剖分螺栓 M12 两种长度'
   note=mat;mat=''
  for a,b,v in zip(xx,xx[1:],(i,code,name,qty,mat,'','',note)):
   if v!='':s.text((a+b)/2,y0+10.5+7*i,v,3.5 if len(str(v))<=10 else 3.12)
 def col(y,t,sz=7):s.text(705,y,t,sz,'l')
 col(389,'主要技术参数',7)
 for i,t in enumerate(['输入所需功率    5.221 kW      输入转速    1440 r/min','输出轴转速    133.81 r/min      箱内传动比    10.762','输出转矩    347.22 N·m        外接 LX4 弹性柱销联轴器','法向压力角 20°   7 级精度    两级均为外啮合标准斜齿','高速级    25 / 91     法模数 2     螺旋角 14°50′06″','低速级    23 / 68     法模数 3     螺旋角 12°50′19″']):col(369-12*i,t)
 col(275,'装配技术要求',7)
 for i,t in enumerate(['1.  箱盖与箱座配对，装销紧固后合镗，勿调换。','2.  轴承内、外圈安装尺寸及公差带见右上表。','     轴伸配用联轴器孔采用 H7，装前核对轴承游隙。','3.  输入轴伸侧作轴向定位基准，另一侧轴承外圈留热伸长余量。','     端盖配垫片调整，核对轴肩、套筒与内圈贴合。','4.  盘车无卡滞。高、低级法向侧隙分别不小于','     0.12、0.15 mm，接触斑点不得集中在齿端。','5.  齿轮用 L-CKC 320 浸油，静油面低于轴线 91.64。','     轴承用 2 号锂基脂，设封油盘，轴伸装唇形密封。','6.  键宽 h8，轴槽 N9，毂槽 JS9。端面倒钝、去毛刺。','7.  右端油标 28、放油塞 29 位于同一纵向中心面。','     上盖吊耳与上盖一体铸出，下箱体吊耳与箱座一体铸出。','8.  剖分面涂薄层密封胶，试运转检查温升及渗漏。','9.  地脚孔中心距相邻底板边各 22。','10. 装配后按规定油位试运转，检查高速级供油情况。','11. 箱盖设 2×M10-6H 起盖通孔，按 BT31-02 俯视坐标系，','     孔心位于（20，199）、（503，75）。拆盖时装入 M10×25 平端螺钉。']):col(250-13.4*i,t,7)
 s.text(1089,374,'轴承安装尺寸及公差带',6)
 s.rect(999,305,180,52)
 for i in (1,2,3):s.line(999,305+13*i,1179,305+13*i,'D')
 for u in (1032,1079,1129):s.line(u,305,u,357,'D')
 for j,row in enumerate([('轴号','轴承','轴颈','座孔'),('Ⅰ','6307','Φ35 k6','Φ80 H7'),('Ⅱ','6309','Φ45 k6','Φ100 H7'),('Ⅲ','6312','Φ60 k6','Φ130 H7')]):
  for u,t in zip((1015.5,1055.5,1104,1154),row):s.text(u,350.5-13*j,t,4.6)
 s.save()
if __name__=='__main__':assembly();sketch()
