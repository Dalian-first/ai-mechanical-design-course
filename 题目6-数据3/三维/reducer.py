"""题目 6 数据 3 · 链式运输机用圆锥－圆柱齿轮减速器三维装配。单位 mm，分箱面 z=0，锥顶为 (0,64,0)，Ⅰ轴沿 X，Ⅱ、Ⅲ轴沿 Y，Ⅲ轴中心 x=140。
Python 3.12, cadquery 2.6.1。运行 python reducer.py；可加 --verify 执行各零件相交体积复核。
齿面按法向标准齿形计算，渐开线采样拟合，沿螺旋线多截面放样。
供课程设计布置和装配说明使用。齿根为简化过渡，无刀具包络；轴承内部结构、螺纹等简化。
"""
from pathlib import Path
from math import sin,cos,tan,atan,acos,sqrt,pi,radians
import time,sys,json
import cadquery as cq
root=Path(__file__).resolve().parent
v=cq.Vector
xaxes=(None,0.,140.)
bearing_data=((40,90,23,73,6308),(45,100,25,61,6309),(60,130,31,80,6312))
# 两对齿轮的轴线坐标；锥齿轮第 5 列为锥面齿宽。
gear_data=[(0,64,19,4,30,0,0),(0,64,51,4,30,0,0),(0,-90,22,3,75,.975,-1),(140,-90,69,3,70,.975,1)]
start=time.time()
def log(*a):
 print(f'{time.time()-start:6.1f}s',*a,flush=True)
def polar(r,a,z):
 return v(r*cos(a),r*sin(a),z)
def gear(i):
 if i<2:return bevel(i).translate((0,64,0))
 x,y,n,m,b,cb,hand=gear_data[i]
 pitch=m*n/(2*cb)
 alpha=atan(tan(radians(20))/cb)
 base=pitch*cos(alpha); tip=pitch+m; foot=pitch-1.25*m
 # 分度圆中点在 w=0，齿3正对 +x；被动轮均奇数，-x 方向恰为齿槽中心
 # 两侧各退让 0.070 mm 形成小量工作侧隙。
 def roll(r): 
  a=acos(min(1,base/r))
  return pi/(2*n)+(tan(alpha)-alpha)-(tan(a)-a)-.070/pitch
 r0=max(foot,base); a0=roll(r0); a1=roll(tip)
 radii=[base*sqrt(1+t*t) for t in [sqrt(max(0,(r0/base)**2-1))+(sqrt((tip/base)**2-1)-sqrt(max(0,(r0/base)**2-1)))*j/7 for j in range(8)]]
 def section(w):
  edges=[]
  shift=hand*w*tan(acos(cb))/pitch
  for k in range(n):
   c=shift+2*pi*k/n
   def pts(sg):return [polar(r,c+sg*roll(r),w) for r in radii]
   L=pts(-1);R=pts(1)
   if foot < r0-1e-6:edges.append(cq.Edge.makeLine(polar(foot,c-a0,w),L[0]))
   edges.append(cq.Edge.makeSpline(L))
   edges.append(cq.Edge.makeThreePointArc(L[-1],polar(tip,c,w),R[-1]))
   edges.append(cq.Edge.makeSpline(R[::-1]))
   if foot < r0-1e-6:edges.append(cq.Edge.makeLine(R[0],polar(foot,c+a0,w)))
   edges.append(cq.Edge.makeThreePointArc(polar(foot,c+a0,w),polar(foot,c+pi/n,w),polar(foot,c+2*pi/n-a0,w)))
  return cq.Wire.assembleEdges(edges)
 # 以七个截面重建曲面。截面使用同一顺序的渐开线、齿顶圆弧和齿根圆弧。
 count=7 if i in (0,2) else 5
 wires=[section(-b/2+j*b/(count-1)) for j in range(count)]
 obj=cq.Solid.makeLoft(wires,False)
 return obj.rotate((0,0,0),(1,0,0),-90).translate((x,y,0))
def cy(x,y0,y1,r,z=0):
 return cq.Solid.makeCylinder(r,y1-y0,v(x,y0,z),v(0,1,0))
def cz(x,y,z0,z1,r):
 return cq.Solid.makeCylinder(r,z1-z0,v(x,y,z0),v(0,0,1))
def cx(x0,x1,y,z,r):
 return cq.Solid.makeCylinder(r,x1-x0,v(x0,y,z),v(1,0,0))
def box(x0,x1,y0,y1,z0,z1):
 return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,v(x0,y0,z0))
def ring(x,y0,y1,ro,ri):
 return cy(x,y0,y1,ro).cut(cy(x,y0-1,y1+1,ri))
def flange(x,y0,y1,r,n=6,z=0):
 pts=[polar(r,pi*2*k/n,0) for k in range(n)]
 return cq.Solid.extrudeLinear(cq.Wire.makePolygon(pts,close=True),[],v(0,0,y1-y0)).rotate((0,0,0),(1,0,0),-90).translate((x,y0,z))
def hexz(x,y,z0,z1,r):
 return cq.Solid.extrudeLinear(cq.Wire.makePolygon([polar(r,pi*2*k/6,0) for k in range(6)],close=True),[],v(0,0,z1-z0)).translate((x,y,z0))
def rounded(x0,x1,y0,y1,z0,z1,r):
 return cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0).edges('|Z').fillet(r).val().translate(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))


steel='8799AA'; polish='ADBCCC'; gun='445865'; bronze='BC8B49'; cast='29586D'; rim='4A7C8C'; silver='C4CDD0'; dark='28363E'; red='C76737'
items=[]
def add(name,obj,color,tag='both'):
 if not obj.isValid():raise ValueError(name+' invalid')
 items.append((name,obj,color,tag))
def shaft(x,intervals):
 shapes=[cy(x,a,b,d/2) for a,b,d in intervals]
 return shapes[0].fuse(*shapes[1:]).clean()
def keystock(x,y,width,h,length,bottom,endround):
 if not endround:
  return box(x-width/2,x+width/2,y-length/2,y+length/2,bottom,bottom+h)
 return cq.Workplane('XY',origin=(x,y,bottom)).slot2D(length,width,90).extrude(h).val()

def bevel(i):
 # 背锥当量齿轮渐开线。由实际分锥角将齿厚换算为绕轴的转角，
 # 再通过锥顶沿母线投影；两端用与节锥正交的背锥面截出有效齿长。
 m=4.;n,partner=(19,51) if i==0 else (51,19)
 rp=m*n/2; u=m*partner/2; R=sqrt(rp*rp+u*u)
 s=rp/R;c=u/R;k0=1-30/R
 def A(h):return rp+h*c,u-h*s
 alpha=radians(20);rv=rp/c;rb=rv*cos(alpha)
 h0=max(-5.,rb-rv)
 def half(h):
  a=acos(min(1.,rb/(rv+h)))
  return pi/(2*n)+(tan(alpha)-alpha-tan(a)+a)/c-.100/rp
 a0=half(h0)
 def profile(z):
  def pt(h,theta):
   r,t=A(h);return polar(z*r/t,theta,z)
  ed=[]
  u0=sqrt(max(0.,((rv+h0)/rb)**2-1))
  u1=sqrt(((rv+4)/rb)**2-1)
  hs=[rb*sqrt(1+(u0+(u1-u0)*j/11)**2)-rv for j in range(12)]
  for j in range(n):
   angle=(j*2+(i==1))*pi/n
   L=[pt(h,angle-half(h)) for h in hs];Rr=[pt(h,angle+half(h)) for h in hs]
   if h0>-4.999:ed.append(cq.Edge.makeLine(pt(-5,angle-a0),L[0]))
   ed.append(cq.Edge.makeSpline(L))
   ed.append(cq.Edge.makeThreePointArc(L[-1],pt(4,angle),Rr[-1]))
   ed.append(cq.Edge.makeSpline(Rr[::-1]))
   if h0>-4.999:ed.append(cq.Edge.makeLine(Rr[0],pt(-5,angle+a0)))
   ed.append(cq.Edge.makeThreePointArc(pt(-5,angle+a0),pt(-5,angle+pi/n),pt(-5,angle+2*pi/n-a0)))
  return cq.Wire.assembleEdges(ed)
 rt,ut=A(4);rf,uf=A(-5)
 # 背锥面两端稍许延长，避免裁剪棱线与齿顶相切而生成短边。
 z0=ut*k0-.25;z1=uf+.25
 teeth=cq.Solid.makeLoft([profile(z0-.15),profile(z1+.15)],True)
 r0=(R*k0-z0*c)/s; r1=(R-z1*c)/s
 z2=uf*k0+.25;r2=(R*k0-z2*c)/s
 z3=ut-.25;r3=(R-z3*c)/s
 clipper=cq.Workplane('XZ').polyline([(0,z2),(r2,z2),(r0,z0),(r3,z3),(r1,z1),(0,z1)]).close().revolve().val()
 obj=teeth.intersect(clipper).clean()
 assert len(obj.Solids())==1 and obj.isValid()
 if i==0:
  return obj.rotate((0,0,0),(0,0,1),90).rotate((0,0,0),(0,1,0),-90)
 return obj.rotate((0,0,0),(0,0,1),180).rotate((0,0,0),(1,0,0),-90)

def tubeX(a,b,ro,ri):
 return cx(a,b,0,0,ro).cut(cx(a-1,b+1,0,0,ri))
def nutX(a,b,y,z,r):
 return flange(y,a,b,r,z=z).rotate((0,0,0),(0,0,1),-90).translate((0,2*y,0))
def drivetrain():
 g1,g2,g3,g4=[gear(i) for i in range(4)]
 log('Gear surfaces completed')
 key1=cq.Workplane('XY',origin=(-297,64,12.5)).slot2D(70,10).extrude(8).val()
 key2=keystock(0,85.5,14,9,45,19.5,False)
 key3=keystock(140,-90,18,11,63,25.5,False)
 key4=keystock(140,243.5,16,10,70,21.5,True)
 a1=[cx(a,b,64,0,d/2) for a,b,d in [(-337,-257,35),(-257,-120.5,40),(-120.5,-110,50),(-110,-88,56)]]
 # 小锥齿轮与轴制成整体，轴承之间为可拆隔套。
 sh1=a1[0].fuse(*a1[1:],g1).clean().cut(key1)
 sh2=shaft(0,[(-175.5,-150.5,45),(-150.5,-127.5,54),(-52.5,52,50),(52,62,56),(62,109,50),(109,157.5,45)]).cut(key2)
 sh3=shaft(140,[(-178.5,-124,60),(-124,-55,65),(-55,-45,76),(-45,114,65),(114,129.5,72),(129.5,201,60),(201,286,55)]).cut(key3,key4)
 # 锥齿大轮的背部轮毂和轮体。靠锥顶一侧的中心内凹至 y=62。
 g2=g2.fuse(cy(0,62,110,42),cy(0,86,110,70),cy(0,105.5,110,96)).clean().cut(cy(0,60,114,25),box(-7,7,60,113,0,28.8)).clean()
 g4=g4.cut(cy(140,-130,-48,32.5),box(131,149,-130,-48,0,36.9))
 add('S1_bevel_Z19',sh1,steel)
 add('S2_Z22_LH',sh2.fuse(g3),steel)
 add('S3_output',sh3,polish)
 add('Gear_Z51_bevel',g2,bronze)
 add('Gear_Z69_RH',g4,bronze)
 for name,shape,*_ in items[-5:]:
  assert len(shape.Solids())==1,name
 log('Gear shafts completed')
 for i,key in enumerate([key1,key2,key3,key4]):add(f'Key_{i+1}',key,gun)
 add('Spacer_1',tubeX(-208.5,-143.5,25,20).translate((0,64,0)),polish)
 add('Spacer_2',ring(0,110,132.5,28,22.5),polish)
 add('Spacer_3',ring(140,-147.5,-125,36,30),polish)
 for i,(x,left,right) in enumerate([(0,27,28),(140,36,36)],1):
  for j,(a,b,rad) in enumerate([(-137,-134.3,left),(115,117.7,right)]):
   add('Oil_slinger_'+str(i+1)+'_'+str(j+1),ring(x,a,b,bearing_data[i][1]/2+1.5,rad),gun)
 add('Oil_slinger_1',tubeX(-115,-112,48,25).translate((0,64,0)),gun)
def bearings():
 for i,x in enumerate(xaxes):
  d,D,w,R,code=bearing_data[i]
  for j,y in enumerate(([-220,-132] if i==0 else [-163,145])):
   pos=x if i else 0
   rm=(d+D)/4;rb=(D-d)*.132
   a,b=y-w/2,y+w/2
   race=cq.Solid.makeTorus(rm,rb+.04,v(pos,y,0),v(0,1,0))
   inner=ring(pos,a,b,rm-.67*rb,d/2).cut(race)
   outer=ring(pos,a,b,D/2,rm+.67*rb).cut(race)
   balls=[cq.Solid.makeSphere(rb,v(pos+rm*cos(2*pi*k/10),y,rm*sin(2*pi*k/10)),angleDegrees1=-90) for k in range(10)]
   obj=cq.Compound.makeCompound([inner,outer]+balls)
   if i==0:obj=obj.rotate((0,0,0),(0,0,1),-90).translate((0,64,0))
   add('B%d_%d'%(code,j+1),obj,silver)

joint=[(x,y,80) for x in (-95,62,235) for y in (-174,156)]+[(-144,-91,16),(-143,150,16)]
pins=[(-144,-37),(287,-100)]
jacks=[(-144,-119),(287,90)]
capPCD=(100,112,142)
capOD=(110,122,152)
def holeI(r):
 return [(64+r*cos(a),r*sin(a)) for a in [pi/6+k*pi/3 for k in range(6)]]
def holeC(i):
 return [(xaxes[i]+capPCD[i]/2*cos(a),capPCD[i]/2*sin(a)) for a in [pi/6+k*pi/3 for k in range(6)]]
def housing():
 shell=rounded(-133,277,-149,131,-165,145,14)
 shell=shell.fuse(rounded(-166,310,-203,185,-175,-155,12),rounded(-157,301,-197,179,-16,16,9))
 shell=shell.fuse(cx(-213,-123,64,0,73))
 for i,x in enumerate(xaxes[1:],1):
  shell=shell.fuse(cy(x,-197,179,bearing_data[i][3]),box(x-4,x+4,-181,163,-155,0))
 for x,y,h in joint:shell=shell.fuse(cz(x,y,-h,h,13))
 # 端壁起吊耳与盖吊耳
 for x in (-145,289):
  for y in [-105,102]:
   arm=cy(x,y-6,y+6,13,-84).fuse(box(min(x,x-18 if x>0 else x+18),max(x,x-18 if x>0 else x+18),y-6,y+6,-97,-71))
   shell=shell.fuse(arm.cut(cy(x,y-7,y+7,8,-84)))
 for x in (-85,239):
  ear=cy(x,-16,-2,18,165).fuse(box(x-18,x+18,-16,-2,144,165))
  shell=shell.fuse(ear.cut(cy(x,-17,-1,10,165)))
 shell=shell.cut(rounded(-123,267,-139,121,-155,135,8))
 # 轴承座内孔，与端盖六孔，法兰连接孔及地脚孔
 shell=shell.cut(cx(-214,-119,64,0,55))
 for y,z in holeI(63):shell=shell.cut(cx(-214,-193,y,z,4))
 for i,x in enumerate(xaxes[1:],1):
  shell=shell.cut(cy(x,-198,180,bearing_data[i][1]/2))
  for u,z in holeC(i):shell=shell.cut(cy(u,-198,-183,3,z),cy(u,165,180,3,z))
 for x,y,h in joint:shell=shell.cut(cz(x,y,-100,100,6.75))
 for x,y in pins:shell=shell.cut(cz(x,y,-20,20,4))
 for x,y in jacks:shell=shell.cut(cz(x,y,0,20,5))
 for x in (-144,288):
  for y in (-181,163):shell=shell.cut(cz(x,y,-180,-150,11))
 shell=shell.cut(cx(265,280,-9,-145,8),cx(265,280,-9,-94,12))
 # 检查口
 shell=shell.cut(rounded(75,205,-91.5,-16.5,130,150,6))
 hatch=rounded(60,220,-106.5,-1.5,145,151,7).cut(cz(140,-54,144,152,10))
 for x in (68,140,212):
  for y in (-99,-9):
   shell=shell.cut(cz(x,y,135,146,3))
   hatch=hatch.cut(cz(x,y,144,152,3.4))
   add(f'Hatch_fastener_{x}_{y}',hexz(x,y,151,155,5.6).fuse(cz(x,y,136,151,3)),polish,'closed')
 shell=shell.clean()
 add('Lower_housing',shell.intersect(box(-350,350,-250,250,-200,0)),cast)
 add('Upper_housing',shell.intersect(box(-350,350,-250,250,0,200)),rim,'closed')
 add('Inspection_hatch',hatch,cast,'closed')
 vent=cz(140,-54,140,155,10).fuse(hexz(140,-54,151,157,14),cz(140,-54,156,176,8),cz(140,-54,174,182,16),cz(140,-54,182,185,12))
 add('Breather',vent.cut(cz(140,-54,138,177,3),cx(125,155,-54,170,2)),bronze,'closed')
 add('Drain_plug',cx(267,281,-9,-145,8).fuse(cx(277,283,-9,-145,9.5)),gun)
 add('Sight_glass_rim',cx(267,277,-9,-94,12).fuse(cx(277,283,-9,-94,17)).cut(cx(266,284,-9,-94,9)),bronze)
 add('Sight_glass',cx(272,282,-9,-94,9),red)
 for x,y,h in joint:
  bolt=cz(x,y,-h-15,h+2,6).fuse(hexz(x,y,h+2,h+10,10.8),cz(x,y,h,h+2,11),cz(x,y,-h-2,-h,11),hexz(x,y,-h-12,-h-2,10.8))
  add(f'Joint_bolt_{x}_{y}',bolt,steel,'closed')
 for x,y in pins:add(f'Pin_{x}_{y}',cz(x,y,-16,16,4),steel)
 log('Casting completed')

def lids():
 # 输入端套杯及两个端部支承。内侧外圈用孔用挡圈限位。
 sleeve=cx(-233.5,-213,64,0,71).fuse(cx(-213,-116.5,64,0,55))
 sleeve=sleeve.cut(cx(-235,-115,64,0,39),cx(-235,-208.5,64,0,45),cx(-143.9,-115,64,0,45))
 sleeve=sleeve.cut(cx(-120.5,-117.5,64,0,47))
 snap=tubeX(-120.5,-117.5,47,39).translate((0,64,0)).cut(box(-121,-117,62,66,34,49))
 add('Retaining_ring_1',snap,gun)
 cap=cx(-246,-233.5,64,0,55).fuse(tubeX(-233.5,-231.5,44.9,39).translate((0,64,0))).cut(cx(-247,-232,64,0,26))
 add('Seal_0_0',tubeX(-245.8,-233.7,26,20).translate((0,64,0)),dark)
 for k,(y,z) in enumerate(holeI(63)):
  sleeve=sleeve.cut(cx(-234,-212,y,z,4.5))
  fast=nutX(-241.5,-233.5,y,z,7).fuse(cx(-233.5,-197.5,y,z,4))
  add(f'Input_bolt_0_{k}',fast,silver)
 for k,(y,z) in enumerate(holeI(50)):
  sleeve=sleeve.cut(cx(-235,-218,y,z,3))
  cap=cap.cut(cx(-247,-233,y,z,3.3))
  fast=nutX(-250,-246,y,z,5.5).fuse(cx(-246,-221,y,z,3))
  add(f'Input_bolt_1_{k}',fast,silver)
 add('Input_carrier',sleeve,cast)
 add('Endcap_0_0',cap,rim)
 for i,(x,(d,D,w,R,code)) in enumerate(zip(xaxes,bearing_data)):
  if i==0:continue
  for j in (0,1):
   a,b=(-207,-197) if j==0 else (179,189)
   e,f=(-197,-163-w/2) if j==0 else (145.4+w/2,179)
   obj=cy(x,a,b,capOD[i]/2).fuse(ring(x,e,f,D/2-.1,D/2-6))
   if (i,j)==(2,1):
    obj=obj.cut(cy(x,a-1,b+1,d/2+6))
    add(f'Seal_{i}_{j}',ring(x,a+.2,b-.2,d/2+6,d/2),dark)
   for k,(u,z) in enumerate(holeC(i)):
    obj=obj.cut(cy(u,a-1,b+1,3.3,z))
    fast=flange(u,a-4,a,5.5,z=z).fuse(cy(u,a,b+12,3,z)) if j==0 else flange(u,b,b+4,5.5,z=z).fuse(cy(u,a-12,b,3,z))
    add(f'Cap_screw_{i}_{j}_{k}',fast,silver)
   add(f'Endcap_{i}_{j}',obj,cast)

def pack(which):
 asm=cq.Assembly(name='T6D3_' + which)
 for name,obj,color,tag in items:
  if tag not in ['both',which]:continue
  if which=='open' and (name.startswith(('Cap_screw','Input_bolt')) and not name.endswith(('3','4','5'))):continue
  c=cq.Color(*[(a/255)**2.2 for a in bytes.fromhex(color)])
  asm.add(obj,name=name,color=c)
 return asm
def verify():
 problems=[]
 for ia,(an,a,*_) in enumerate(items):
  A=a.BoundingBox()
  for bn,b,*_ in items[ia+1:]:
   B=b.BoundingBox()
   if any(min(getattr(A,axis+'max'),getattr(B,axis+'max'))-max(getattr(A,axis+'min'),getattr(B,axis+'min'))<1e-5 for axis in ('x','y','z')):continue
   common=a.intersect(b)
   vol=common.Volume()
   if vol>1e-3:
    problems.append((an,bn,vol));log('Overlap',an,bn,vol)
 log('Overlaps',len(problems))
 if problems:raise ValueError(problems)

def run():
 drivetrain();bearings();housing();lids()
 log('Group count',len(items))
 for which in ['open','closed']:
  asm=pack(which)
  out=root/('T6D3_'+which+'.step')
  asm.export(str(out))
  log(out.name,out.stat().st_size)
 if '--verify' in sys.argv:verify()
if __name__=='__main__':run()





