"""题 4 数据 3 · 同轴式两级斜齿减速器三维装配。单位 mm，分箱面 z=0，Ⅰ、Ⅲ轴同轴，Ⅱ轴平行 +Y。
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
xaxes=(0.,120.,0.)
bearing_data=((40,80,18,55,6208),(50,110,27,68,6310),(60,110,22,68,6212))
ba_centres=((0,110),(0,304),(143,304))
# x轴中心、y齿宽中面、齿数、法向模数、宽、cosβ、旋向（右正左负）
gear_data=[(0,60,23,2.5,53,95/96,1),(120,60,72,2.5,48,95/96,-1),
           (120,208,23,2.5,91,95/96,-1),(0,208,72,2.5,86,95/96,1)]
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
 # 分度圆中点在 w=0，高速级小轮+x为齿，-x处大轮需错半齿距；低速级小轮-x本是槽，+x大轮为齿
 # 两侧各退让 0.070 mm 形成小量工作侧隙。
 def roll(r): 
  a=acos(min(1,base/r))
  return pi/(2*n)+(tan(alpha)-alpha)-(tan(a)-a)-.070/pitch
 r0=max(foot,base); a0=roll(r0); a1=roll(tip)
 radii=[base*sqrt(1+t*t) for t in [sqrt(max(0,(r0/base)**2-1))+(sqrt((tip/base)**2-1)-sqrt(max(0,(r0/base)**2-1)))*j/7 for j in range(8)]]
 def section(w):
  edges=[]
  shift=hand*w*tan(acos(cb))/pitch+(pi/n if i==1 else 0)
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
 key1=keystock(0,-80,10,8,70,17.5-5,True)
 key2=keystock(120,60.5,16,10,45,27.5-6,False)
 key3=keystock(0,208,20,12,80,35-7.5,False)
 key4=keystock(0,414,18,11,125,30-7,True)
 sh1=shaft(0,[(-120,-40,35),(-40,9,40),(9,33.5,48),(86.5,101,48),(101,119,40)]).cut(key1)
 sh2=shaft(120,[(-13.5,37,50),(37,84,55),(84,94,62),(94,162.5,50),(253.5,280.5,50),(280.5,290.5,60),(290.5,317.5,50)]).cut(key2)
 sh3=shaft(0,[(132,154,60),(154,165,80),(165,250,70),(250,484,60)]).cut(key3,key4)
 g2=g2.cut(cy(120,35,85,27.5),box(112,128,35,85,0,31.8))
 g4=g4.cut(cy(0,164,252,35),box(-10,10,164,252,0,39.9))
 add('S1_Z23_RH',sh1.fuse(g1).clean(),steel)
 add('S2_Z23_LH',sh2.fuse(g3).clean(),steel)
 add('S3_output',sh3,polish)
 add('Gear_Z72_LH',g2,bronze)
 add('Gear_Z72_RH',g4,bronze)
 log('Gear shafts completed')
 for i,key in enumerate([key1,key2,key3,key4]):add(f'Key_{i+1}',key,gun)
 # 定距套和封油盘。轴承与齿轮箱油池分隔。
 for i,(x,a,b,ro,ri) in enumerate([(120,13.5,36,30,25),(0,251,293,35,30),(0,315,344,35,30)]):
  sleeve=ring(x,a,b,ro,ri)
  if i==1:sleeve=sleeve.fuse(ring(x,251,259,39,30)).clean() # 轮毂孔70，凸缘78贴紧端面
  add('Spacer_'+str(i+1),sleeve,polish)
 for i,(x,a,b,ro,ri) in enumerate([(0,20,23,42,24),(0,93,96,42,24),(120,20,23,57,30),(120,281,284,57,30),(0,158,161,57,40),(0,281,284,57,35)]):
  add('Oil_slinger_'+str(i+1),ring(x,a,b,ro,ri),gun)

def bearings():
 for i,x in enumerate(xaxes):
  d,D,w,R,code=bearing_data[i]
  for j,y in enumerate(ba_centres[i]):
   rm=(d+D)/4;rb=(D-d)*.132
   # 保持标准轴承的 d / D / B 外形，滚道与钢球仅示意，未建保持架。
   a,b=y-w/2,y+w/2
   race=cq.Solid.makeTorus(rm,rb+.04,v(x,y,0),v(0,1,0))
   inner=ring(x,a,b,rm-.67*rb,d/2).cut(race)
   outer=ring(x,a,b,D/2,rm+.67*rb).cut(race)
   balls=[cq.Solid.makeSphere(rb,v(x+rm*cos(2*pi*k/10),y,rm*sin(2*pi*k/10)),angleDegrees1=-90) for k in range(10)]
   add('B%d_%d'%(code,j+1),cq.Compound.makeCompound([inner,outer]+balls),silver)


joint=[(x,y,77) for x in (-78,198) for y in (-7,311)]+[(x,y,16) for x in (-140,260) for y in (80,224)]
pins=[(-140,180),(260,124)]
jacks=[(-140,125),(260,179)]
centre_bolts=[(x,y) for x in (-70,70) for y in (111,143)]
# 轴线、朝向、轴承座半径、孔半径、轴承外侧面、透盖密封接触半径（0为闷盖）
ends=[(0,-1,55,40,-9,20),(120,-1,68,55,-13.5,0),(120,1,68,55,317.5,0),(0,1,68,55,315,35)]
def housing():
 shell=rounded(-122,242,10,294,-162,135,14)
 skirt=rounded(-158,278,-26,330,-16,16,9)
 for xa,xb in [(-165,-103),(223,285)]:
  for ya,yb in [(-30,26),(278,336)]:
   skirt=skirt.cut(box(xa,xb,ya,yb,-17,17))
 shell=shell.fuse(rounded(-160,280,-32,336,-175,-150,12),skirt)
 for x,side,R,r,edge,through in ends:
  a,b=(-26,20) if side<0 else (284,330)
  shell=shell.fuse(cy(x,a,b,R),box(x-4,x+4,a+8,b-8,-150,0))
 for x,y,h in joint:
  if h>16:shell=shell.fuse(cz(x,y,-h,h,15))
 # 箱座和箱盖吊耳
 for x in (-137,257):
  for y in (60,244):
   arm=cy(x,y-6,y+6,13,-54).fuse(box(min(x,x-18 if x>0 else x+18),max(x,x-18 if x>0 else x+18),y-6,y+6,-67,-41))
   shell=shell.fuse(arm.cut(cy(x,y-7,y+7,8,-54)))
 for x in (-90,210):
  ear=cy(x,145,159,18,155).fuse(box(x-18,x+18,145,159,134,155))
  shell=shell.fuse(ear.cut(cy(x,144,160,10,155)))
 shell=shell.cut(rounded(-112,232,20,284,-150,125,8))
 for x,side,R,r,edge,through in ends:
  a,b=(-27,21) if side<0 else (283,331)
  c,e=(-23,-18) if side<0 else (322,327)
  shell=shell.cut(cy(x,a,b,r),cy(x,c,e,r+2))
 for x,y,h in joint:shell=shell.cut(cz(x,y,-h-2,h+2,6.75))
 for x,y in pins:shell=shell.cut(cz(x,y,-20,20,4))
 for x,y in jacks:shell=shell.cut(cz(x,y,0,17,5))
 for x in (-138,258):
  for y in (-10,314):shell=shell.cut(cz(x,y,-180,-148,11))
 shell=shell.cut(cx(230,244,152,-141.9,8),cx(242,250,152,-141.9,10.5),cx(230,244,152,-88,12))
 # 检查口
 shell=shell.cut(rounded(-5,125,39,229,120,140,6))
 hatch=rounded(-20,140,24,244,135,141,7).cut(cz(60,134,134,142,10))
 for x in (-12,60,132):
  for y in (32,134,236):
   if x==60 and y==134:continue
   shell=shell.cut(cz(x,y,124,136,3))
   hatch=hatch.cut(cz(x,y,134,142,3.4))
   add(f'Hatch_fastener_{x}_{y}',hexz(x,y,141,145,5.6).fuse(cz(x,y,125,141,3)),polish,'closed')
 shell=shell.clean()
 # 可拆中支承。下部与底座合铸，上压盖独立，A端、B端各有独立轴承座。
 bottom=shell.intersect(box(-175,300,-50,360,-200,0)).fuse(box(-112,85,96,158,-150,0))
 top=shell.intersect(box(-175,300,-50,360,0,200))
 centre=box(-95,85,96,158,0,82)
 for x,y in centre_bolts:
  centre=centre.cut(cz(x,y,-1,83,5.5))
  bottom=bottom.cut(cz(x,y,-20,1,5))
  add(f'Bridge_bolt_{x}_{y}',cz(x,y,-18,82,5).fuse(hexz(x,y,82,89,9.5)),polish)
 for a,b,r in [(95,101,30),(101,119,40),(119,122,35),(129,132,49),(132,154,55),(154,159,45)]:
  bore=cy(0,a,b,r)
  bottom=bottom.cut(bore);centre=centre.cut(bore)
 add('Lower_housing',bottom.clean(),cast)
 add('Bridge_cap',centre.clean(),rim)
 add('Upper_housing',top, rim,'closed')
 add('Inspection_hatch',hatch,cast,'closed')
 vent=cz(60,134,130,145,10).fuse(hexz(60,134,141,147,14),cz(60,134,146,166,8),cz(60,134,164,172,16),cz(60,134,172,175,12))
 add('Breather',vent.cut(cz(60,134,128,167,3),cx(45,75,134,160,2)),bronze,'closed')
 add('Drain_plug',cx(232,246,152,-141.9,8).fuse(cx(242,248,152,-141.9,9.5)),gun)
 add('Sight_glass_rim',cx(232,242,152,-88,12).fuse(cx(242,248,152,-88,17)).cut(cx(230,250,152,-88,9)),bronze)
 add('Sight_glass',cx(236,247,152,-88,9),red)
 for x,y,h in joint:
  bolt=cz(x,y,-h-15,h+2,6).fuse(hexz(x,y,h+2,h+10,10.8),cz(x,y,h,h+2,11),cz(x,y,-h-2,-h,11),hexz(x,y,-h-12,-h-2,10.8))
  add(f'Joint_bolt_{x}_{y}',bolt,steel,'closed')
 for x,y in pins:add(f'Pin_{x}_{y}',cz(x,y,-16,16,4),steel)
 log('Casting completed')
def lids():
 for i,(x,side,R,r,edge,seal) in enumerate(ends):
  # 径向嵌合，凸圈完全落入分箱后铣出的环槽
  a,b=(-26,-18) if side<0 else (322,330)
  c,e=(-23,-18) if side<0 else (322,327)
  f,g=(-18,edge) if side<0 else (edge,322)
  lid=cy(x,a,b,r-.1).fuse(cy(x,c,e,r+1.9),ring(x,f,g,r-.1,r-4)).clean()
  if seal:
   lid=lid.cut(cy(x,a-1,b+1,seal+5))
   add(f'Seal_{i+1}',ring(x,a+.1,b-.1,seal+5,seal),dark)
  add(f'Endcap_{i+1}',lid,cast)

def pack(which):
 asm=cq.Assembly(name='T4D3_' + which)
 for name,obj,color,tag in items:
  if tag not in ['both',which]:continue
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
  out=root/('T4D3_'+which+'.step')
  asm.export(str(out))
  log(out.name,out.stat().st_size)
 if '--verify' in sys.argv:verify()
if __name__=='__main__':run()





