from extension import *
from common import session as own
from verify3 import survey,feature_status,dump,profile
import subprocess,hashlib
D=des.mx;H=des.mh;ph=des.theta
layout=[(-1,0,0,0,0),(6,D,H,0,0),(0,D,H,0,0),(1,0,0,0,0),(2,D,H,0,0),(3,D,H,117,0),(3,0,0,112,0),(4,D,H,117,0),(4,0,0,112,0)]+[(5,0,0,y,ph)for y in (60,75,90)]
layout.append((7,0,0,0,0))
for xx in (D-108,D+108):
 for yy in (54,194):
  layout.extend([(8,xx,210,-yy,pi),(9,xx,244,-yy,0),(9,xx,210,-yy,0),(10,xx,246,-yy,0)])
assy=EXT/'T101_输送机传动总成.SLDASM'
parents={}
for flip,start,sign in ((0,254,1),(888,481,-1)):
 j=len(layout)
 layout.extend([(11,260,0,-start,flip),(12,260,31.5,-start-sign*32,flip),(14,260,0,-start-sign*63,flip)])
 for k in range(4):
  angle=pi*k/2+pi/8
  layout.append((15,260+sign*76*cos(angle),76*sin(angle),-start-sign*63,flip))
 for m in range(j+1,j+7):parents[m]=j
for k in range(8):
 angle=pi*k/4
 parents[len(layout)]=29
 layout.append((13,260+76*cos(angle),76*sin(angle),-321.5,0))
parents[len(layout)+1]=len(layout)
layout.extend([(16,260,0,0,0),(17,260,0,0,0)])
layout.append((18,D,H,0,0))
assert len(layout)==54


def file(i):return stage/(asmname if i<0 else fil(i).name)
def pose(x,y,z,t):
 if t==888:return[-1.,0.,0.,0.,1.,0.,0.,0.,-1.,x/1000,y/1000,z/1000,1.,0.,0.,0.]
 return[cos(t),sin(t),0.,-sin(t),cos(t),0.,0.,0.,1.,x/1000,y/1000,z/1000,1.,0.,0.,0.]
keyorder=[97,0,1,2,20,32,44,56,68,80,98,104,115,116]
def angleof(c):
 v=c.Transform2.ArrayData
 return degrees(atan2(v[1],v[0]))
def datum(c,n):
 return prop(c.FeatureByName(n),'GetSpecificFeature2')
def cyl(c,R):
 for f in prop(prop(c,'GetBody'),'GetFaces'):
  y=prop(f,'GetSurface')
  if y and prop(y,'IsCylinder') and abs(y.CylinderParams[6]-R/1000)<1e-7 and abs(y.CylinderParams[5])>.999:return f
 raise ValueError(('no cylinder',c.Name2))
def diagnostic(cs,ex):
 return [round(angleof(c),8) for c in [ex[53],ex[2],ex[3],cs[0],cs[1],cs[2],ex[29],ex[51]]]
def normup(x):return (x+180.)%360.-180.
def ratio(n):return [n*des.ib,n*des.ib,n,n,-n*23/93,n/des.ir,n/des.ir,n/des.ir]
def positions(sw):
 for i in range(len(PATH)):
  if not file(i).is_file():shutil.copyfile(fil(i),file(i))
 d=new(sw,2)
 try:
  a,cs=addmodules(d,keyorder)
  driver=mainmates(a,d,cs)
  fs=[str(file(i))for i,*_ in layout[1:]]
  ts=sum([pose(*v)for i,*v in layout[1:]],[])
  got=a.AddComponents3(strarr(fs),dbl(ts),strarr(['']*len(fs)))
  assert len(got)==len(fs)
  ex=dict(enumerate(got,1));setfixed(a,d,ex,set())
  say('外传动及输出接口',len(ex),diagnostic(cs,ex))
  # 3、6、8 是大带轮和轴端压紧件，53为合同转轴。安装件与运动件保持分组约束。
  for j,c in ex.items():
   assert Path(prop(c,'GetPathName')).name==Path(fs[j-1]).name
   if j==53:continue
   base=ex[53] if j in (2,4,5,7) else cs[0] if j in (3,6,8) else ex[parents[j]] if j in parents else cs[2] if j>=29 else ex[12] if j in [1]+list(range(13,29)) else cs[97]
   label='同转定位' if j in (2,3,4,5,6,7,8) or j>=29 else '机架安装'
   getmates(a,d,label+str(j)+'_'+PATH[layout[j][0]].split('_')[1],16,[base,c])
  say('刚性等效',diagnostic(cs,ex))
  getmates(a,d,'电动机轴伸定心',0,[datum(ex[q],'轮心轴线') for q in [1,53]])
  getmates(a,d,'电动机止推面定位',0,[datum(ex[q],'前视基准面') for q in [1,53]])
  assert d.ForceRebuild3(False)
  say('轴线定位后',diagnostic(cs,ex))
  pin=next(c for c in prop(cs[0],'GetChildren') if Path(prop(c,'GetPathName')).stem==fn(0))
  # 节径 125 与 315，弹性滑动率取 1.5%，125 * .985 / 315 = 197 / 504
  d.ClearSelection2(True)
  md=a.CreateMateData(10)
  md.EntitiesToMate=VARIANT(com.VT_ARRAY|com.VT_DISPATCH,[cyl(ex[53],19),surface(pin,0)])
  md.GearRatioNumerator=197.;md.GearRatioDenominator=504.;md.Reverse=True
  b=a.CreateMate(md);assert b
  b.Name='开口带同向联动_滑动百分之一点五'
  d.ClearSelection2(True)
  ok=d.ForceRebuild3(False)
  mates=inspectmates(d)
  say('传动联调',ok,diagnostic(cs,ex),[m for m in mates if m[2]]);assert ok
  res=[]
  for n in (0,3,16,33,66,12,0):
   driver.SystemValue=(90-n)*pi/180
   assert d.ForceRebuild3(False)
   ang=diagnostic(cs,ex);delta=[normup(u-v)for u,v in zip(ang,ratio(n))]
   say('测试',n,ang,'误差',np.round(delta,5))
   assert max(map(abs,delta))<.00002
   res.append([n,ang,delta])
  dump('联动首测.json',res)
  assert not any(m[2] for m in mates)
  view(d,7)
  snapshot(d,'传动全景')
  snapshot(d,'输出侧',.91,1.72)
  view(d,1);d.ClearSelection2(True);prop(d,'ViewZoomtofit2');redraw(d)
  d._FlagAsMethod('SaveBMP')
  if d.SaveBMP(str(dir/'正面.bmp'),2200,2200):
   Image.open(dir/'正面.bmp').save(photos/'传动全景正面.png')
  view(d,7)
  ii=inter(a);dump('整机验算干涉.json',ii)
  if ii:raise ValueError(ii)
  save(d,stage/assy.name)
 finally:close(sw,d)
