"""题目 8 数据 10 · 电动卷扬机用展开式二级斜齿减速器三维装配。单位 mm，分箱面 z=0，三轴平行 +Y。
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
xaxes=(0.,120.,260.)
bearing_data=((35,80,21,55,6307),(45,100,25,65,6309),(60,130,31,80,6312))
# 中心 x、中心 y、齿数、法向模数、宽、cos β、旋向（右正左负）
gear_data=[(0,62,23,2,53,116/120,1),(120,62,93,2,48,116/120,-1),
           (120,140,22,3,75,.975,-1),(260,140,69,3,70,.975,1)]
start=time.time()
def log(*a):
 print(f'{time.time()-start:6.1f}s',*a,flush=True)
def polar(r,a,z):
 return v(r*cos(a),r*sin(a),z)
def gear(i):
 x,y,n,m,b,cb,hand=gear_data[i]
 pitch=m*n/(2*cb)
 alpha=atan(tan(radians(20))/cb)
 base=pitch*cos(alpha); tip=pitch+m; foot=pitch-1.25*m
 # 分度圆中点在 w=0，齿1、齿3正对 +x；被动轮均奇数，-x 方向恰为齿槽中心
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
def drivetrain():
 g1,g2,g3,g4=[gear(i) for i in range(4)]
 log('Gear lofts completed')
 key1=keystock(0,294,8,7,70,15-4,True)
 key2=keystock(120,62,14,9,45,25-5.5,False)
 key3=keystock(260,140,18,11,63,32.5-7,False)
 key4=keystock(260,309,16,10,100,27.5-6,True)
 # 两根外伸轴均在 y 正侧，前侧为闷盖。轴承 6307 的最小挡肩直径 44，前侧用可拆短套，后侧用轴肩。
 sh1=shaft(0,[(-10.5,25.5,35),(25.5,35.5,40),(88.5,188.5,40),(188.5,203.5,44),(203.5,254,35),(254,334,30)]).cut(key1)
 sh2=shaft(120,[(-12.5,39,45),(39,86,50),(86,96,56),(96,102.5,52),(177.5,201.5,54),(201.5,226.5,45)]).cut(key2)
 sh3=shaft(260,[(-15.5,35,60),(35,95,68),(95,105,76),(105,174,65),(174,254,60),(254,364,55)]).cut(key3,key4)
 g2=g2.cut(cy(120,36,88,25),box(113,127,36,88,0,28.8))
 g4=g4.cut(cy(260,103,177,32.5),box(251,269,103,177,0,36.9))
 add('S1_Z23_RH',sh1.fuse(g1),steel)
 add('S2_Z22_LH',sh2.fuse(g3),steel)
 add('S3_output',sh3,polish)
 add('Gear_Z93_LH',g2,bronze)
 add('Gear_Z69_RH',g4,bronze)
 log('Gear shafts completed')
 for i,key in enumerate([key1,key2,key3,key4]):add(f'Key_{i+1}',key,gun)
 # 定距套和封油盘。与装配端轴肩及轴承内圈相接。
 for i,(x,a,b,ro,ri) in enumerate([(0,10.5,25.5,22,17.5),(120,12.5,38,29,22.5),(260,15.5,35,36,30),(260,175,198.5,36,30)]):
  add('Spacer_'+str(i+1),ring(x,a,b,ro,ri),polish)
 for i,(x,left,right) in enumerate([(0,22,22),(120,29,27),(260,36,36)]):
  for j,(s0,s1,rad) in enumerate([(20.3,23,left),(191,193.7,right)]):
   add('Oil_slinger_'+str(i+1)+'_'+str(j+1),ring(x,s0,s1,bearing_data[i][1]/2+1.5,rad),gun)
def bearings():
 for i,x in enumerate(xaxes):
  d,D,w,R,code=bearing_data[i]
  for j,y in enumerate([0,214]):
   rm=(d+D)/4;rb=(D-d)*.132
   # 保持标准轴承的 d / D / B 外形，滚道与钢球仅示意，未建保持架。
   a,b=y-w/2,y+w/2
   race=cq.Solid.makeTorus(rm,rb+.04,v(x,y,0),v(0,1,0))
   inner=ring(x,a,b,rm-.67*rb,d/2).cut(race)
   outer=ring(x,a,b,D/2,rm+.67*rb).cut(race)
   balls=[cq.Solid.makeSphere(rb,v(x+rm*cos(2*pi*k/10),y,rm*sin(2*pi*k/10)),angleDegrees1=-90) for k in range(10)]
   add('B%d_%d'%(code,j+1),cq.Compound.makeCompound([inner,outer]+balls),silver)


joint=[(x,y,(61 if x<100 else 80)) for x in (-65,55,182,357) for y in (-7,221)]
pins=[(-75,45),(408,169)]
jacks=[(-75,169),(408,45)]
capPCD=(92,112,142)
capOD=(104,122,152)
def holeC(i):
 return [(xaxes[i]+capPCD[i]/2*cos(a),capPCD[i]/2*sin(a)) for a in [pi/6+k*pi/3 for k in range(6)]]
def housing():
 shell=rounded(-62,395,10,204,-165,145,14)
 shell=shell.fuse(rounded(-95,428,-30,244,-175,-155,12),rounded(-88,421,-24,238,-16,16,9))
 for i,x in enumerate(xaxes):
  shell=shell.fuse(cy(x,-24,238,bearing_data[i][3]),box(x-4,x+4,-8,222,-155,0))
 for x,y,h in joint:shell=shell.fuse(cz(x,y,-h,h,13))
 # 端壁起吊耳与盖吊耳
 for x in (-77,410):
  for y in [45,169]:
   arm=cy(x,y-6,y+6,13,-47).fuse(box(min(x,x-18 if x>0 else x+18),max(x,x-18 if x>0 else x+18),y-6,y+6,-60,-34))
   shell=shell.fuse(arm.cut(cy(x,y-7,y+7,8,-47)))
 for x in (-30,362):
  ear=cy(x,100,114,18,165).fuse(box(x-18,x+18,100,114,144,165))
  shell=shell.fuse(ear.cut(cy(x,99,115,10,165)))
 shell=shell.cut(rounded(-52,385,20,194,-155,135,8))
 # 轴承座内孔，与端盖六孔，法兰连接孔及地脚孔
 for i,x in enumerate(xaxes):
  shell=shell.cut(cy(x,-25,239,bearing_data[i][1]/2))
  for u,z in holeC(i):shell=shell.cut(cy(u,-25,-10,3,z),cy(u,224,239,3,z))
 for x,y,h in joint:shell=shell.cut(cz(x,y,-100,100,6.75))
 for x,y in pins:shell=shell.cut(cz(x,y,-20,20,4))
 for x,y in jacks:shell=shell.cut(cz(x,y,0,20,5))
 for x in (-73,406):
  for y in (-8,222):shell=shell.cut(cz(x,y,-180,-150,11))
 shell=shell.cut(cx(380,400,107,-145,8),cx(380,400,107,-94,12))
 # 检查口
 shell=shell.cut(rounded(75,205,69.5,144.5,130,150,6))
 hatch=rounded(60,220,54.5,159.5,145,151,7).cut(cz(140,107,144,152,10))
 for x in (68,140,212):
  for y in (62,152):
   shell=shell.cut(cz(x,y,135,146,3))
   hatch=hatch.cut(cz(x,y,144,152,3.4))
   add(f'Hatch_fastener_{x}_{y}',hexz(x,y,151,155,5.6).fuse(cz(x,y,136,151,3)),polish,'closed')
 shell=shell.clean()
 add('Lower_housing',shell.intersect(box(-100,440,-50,270,-200,0)),cast)
 add('Upper_housing',shell.intersect(box(-100,440,-50,270,0,200)),rim,'closed')
 add('Inspection_hatch',hatch,cast,'closed')
 vent=cz(140,107,140,155,10).fuse(hexz(140,107,151,157,14),cz(140,107,156,176,8),cz(140,107,174,182,16),cz(140,107,182,185,12))
 add('Breather',vent.cut(cz(140,107,138,177,3),cx(125,155,107,170,2)),bronze,'closed')
 add('Drain_plug',cx(385,399,107,-145,8).fuse(cx(395,401,107,-145,9.5)),gun)
 add('Sight_glass_rim',cx(385,395,107,-94,12).fuse(cx(395,401,107,-94,17)).cut(cx(384,402,107,-94,9)),bronze)
 add('Sight_glass',cx(390,400,107,-94,9),red)
 for x,y,h in joint:
  bolt=cz(x,y,-h-15,h+2,6).fuse(hexz(x,y,h+2,h+10,10.8),cz(x,y,h,h+2,11),cz(x,y,-h-2,-h,11),hexz(x,y,-h-12,-h-2,10.8))
  add(f'Joint_bolt_{x}_{y}',bolt,steel,'closed')
 for x,y in pins:add(f'Pin_{x}_{y}',cz(x,y,-16,16,4),steel)
 log('Casting completed')
def lids():
 for i,(x,(d,D,w,R,code)) in enumerate(zip(xaxes,bearing_data)):
  for j in (0,1):
   a,b=(-34,-24) if j==0 else (238,248)
   e,f=(-24,-w/2) if j==0 else (214+w/2,238)
   obj=cy(x,a,b,capOD[i]/2).fuse(ring(x,e,f,D/2-.1,D/2-6))
   if (i,j) in [(0,1),(2,1)]:
    obj=obj.cut(cy(x,a-1,b+1,d/2+6))
    add(f'Seal_{i}_{j}',ring(x,a+.2,b-.2,d/2+6,d/2),dark)
   for k,(u,z) in enumerate(holeC(i)):
    obj=obj.cut(cy(u,a-1,b+1,3.3,z))
    fast=flange(u,a-4,a,5.5,z=z).fuse(cy(u,a,b+12,3,z)) if j==0 else flange(u,b,b+4,5.5,z=z).fuse(cy(u,a-12,b,3,z))
    add(f'Cap_screw_{i}_{j}_{k}',fast,silver)
   add(f'Endcap_{i}_{j}',obj,cast)
def pack(which):
 asm=cq.Assembly(name='T8D10_' + which)
 for name,obj,color,tag in items:
  if tag not in ['both',which]:continue
  if which=='open' and (name.startswith('Cap_screw') and not name.endswith(('3','4','5'))):continue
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
  out=root/('T8D10_'+which+'.step')
  asm.export(str(out))
  log(out.name,out.stat().st_size)
 if '--verify' in sys.argv:verify()
if __name__=='__main__':run()



