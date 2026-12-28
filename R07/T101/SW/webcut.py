from common import *
from math import pi,tau
import drive
def vol(d):return measure(d)
par={3:(120.,38.,86.,40.,82.,17.,12.),4:(260.,105.,175.,52.,87.,25.,10.)}
def cut(d,i):
 sm=d.SketchManager;fm=d.FeatureManager
 sm._FlagAsMethod('CreateArc','CreateLine','CreateCircleByRadius')
 x,a,b,r,R,h,rh=par[i];pitch=(r+R)/2
 for j in [0,1]:
  y0=a if not j else b;sg=1 if j==0 else -1
  plane(d,1);sm.InsertSketch(True);sm.AddToDB=True
  try:
   def P(v,y):return ((x+v)/1000,(y0+y*sg)/1000,0.)
   sm.CreateCenterLine(*P(0,-6),*P(0,h+6))
   sm.CreateLine(*P(r,-1),*P(r,h-3))
   sm.CreateArc(*P(r+3,h-3),*P(r,h-3),*P(r+3,h),-sg)
   sm.CreateLine(*P(r+3,h),*P(R-3,h))
   sm.CreateArc(*P(R-3,h-3),*P(R-3,h),*P(R,h-3),-sg)
   sm.CreateLine(*P(R,h-3),*P(R,-1));sm.CreateLine(*P(R,-1),*P(r,-1))
  finally:sm.AddToDB=False
  key=['A端','B端'][j]
  drive._rename_sketch(d,key+'腹板车槽圆角截面');d.ClearSelection2(True)
  f=fm.FeatureRevolve2(True,True,False,True,False,False,0,0,tau,0.,False,False,0.,0.,0,0.,0.,True,True,True)
  assert f,'槽'
  f.Name=key+'环槽深'+str(int(h))+'底圆角R3'
  say('槽后',vol(d))
  d.ClearSelection2(True)
 plane(d,0);sm.InsertSketch(True);sm.AddToDB=True
 try:
  for u,v in [(0,pitch),(-pitch,0),(0,-pitch),(pitch,0)]:
   sm.CreateCircleByRadius((x+u)*.001,v*.001,0.,rh*.001)
 finally:sm.AddToDB=False
 drive._rename_sketch(d,'腹板四等分孔组定位');d.ClearSelection2(True)
 f=fm.FeatureCut3(True,False,False,1,0,.5,0.,False,False,False,False,0.,0.,False,False,False,False,False,True,True,True,True,False,0,0.,False)
 assert f
 f.Name='腹板四孔直径'+str(int(2*rh))
 d.ClearSelection2(True)
 return 2*(pi*(R**2-r**2)*h-2*pi*(1-pi/4)*9*(R+r))+4*pi*rh*rh*(b-a-2*h)
