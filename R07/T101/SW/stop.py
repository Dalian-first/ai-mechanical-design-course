"""输出轴定位端的轴端挡板和沉头螺钉。尺寸用 mm，内外螺纹仅表达公称包络。"""
from common import *
from math import pi,cos,sin
def build(sw,d,i):
 sm=d.SketchManager;fm=d.FeatureManager
 sm._FlagAsMethod('CreateLine','CreateCircleByRadius')
 def start(pl):
  assert plane(d,pl)
  sm.InsertSketch(True);sm.AddToDB=True
 def line(a,b):
  assert sm.CreateLine((260+a[0])*.001,a[1]*.001,0.,(260+b[0])*.001,b[1]*.001,0.)
 def finish(label):
  sm.AddToDB=False;d.ClearSelection2(True)
  fs=feats(d)
  if fs[-1][1]=='ProfileFeature':fs[-1][2].Name=label+'截面'
 def cut(n,start,L):
  finish(n)
  f=fm.FeatureCut3(True,False,False,0,0,L*.001,0.,False,False,False,False,0.,0.,False,False,False,False,False,True,True,True,True,False,3,start*.001,False)
  if not f:raise RuntimeError(n)
  f.Name=n;d.ClearSelection2(True)
 if i in (0,2):
  for r,L,n in [(4.25,26,'轴端螺钉底孔'),(5,22,'轴端M10有效深22')]:
   start(0)
   sm.CreateCircleByRadius(.260 if i==2 else 0.,0.,0.,r*.001)
   cut(n,15.5 if i==2 else 110.5,L+.5)
  return
 start(1)
 sm.CreateCenterLine(.260,-.024,0.,.260,.014,0.)
 if i==158:
  p=[(10,-21.5),(36.5,-21.5),(37,-21),(37,-16),(36.5,-15.5),(5.5,-15.5),(5.5,-17.)]
 else:
  p=[(0,-21.5),(10,-21.5),(5,-16.5),(5,3),(4.5,3.5),(0,3.5)]
 for a,b in zip(p,p[1:]+p[:1]):line(a,b)
 finish('止推板及锥面' if i==158 else '沉头螺钉外形')
 f=fm.FeatureRevolve2(True,True,False,False,False,False,0,0,2*pi,0.,False,False,0.,0.,0,0.,0.,True,True,True)
 if not f:raise RuntimeError('挡板或沉头螺钉')
 f.Name='止推板及锥面' if i==158 else '公称螺杆与沉头'
 if i==159:
  start(0)
  p=[(6/math.sqrt(3)*cos(j*pi/3),6/math.sqrt(3)*sin(j*pi/3))for j in range(6)]
  for a,b in zip(p,p[1:]+p[:1]):line(a,b)
  cut('内六角6',22,4.3)
