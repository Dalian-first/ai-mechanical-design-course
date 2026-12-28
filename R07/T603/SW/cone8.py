"""正交直齿锥齿轮。大端背锥当量渐开线，在两端垂直轴截面取同源点以直母线放样。"""
from common import *
from math import *
import drive
R=hypot(38,102)
K=1-30/R
def bev(i):
 rp,u,n,off=(38,102,19,0.) if i==0 else (102,38,51,227.)
 s=rp/R;c=u/R
 def ah(h,f=1):return (f*(rp+h*c),off+f*(u-h*s))
 return rp,u,n,off,s,c,ah
def blank(d,i):
 rp,u,n,off,s,c,ah=bev(i)
 # 两个背锥边界均超出齿根。小齿轮与轴同件旋转，大轮保留孔及单面轮毂。
 if i==0:
  p=[(0,ah(-6.5,K)[1]),ah(-6.5,K),ah(4,K),ah(4),ah(-7),(28,105.5),(28,110),(25.6,110),(25,110.6),(25,120.5),(20.6,120.5),(20,121.1),(20,257),(18.1,257),(17.5,257.6),(17.5,336),(16.5,337),(0,337)]
  arcs={7:(25.6,110.6),10:(20.6,121.1),13:(18.1,257.6)}
 else:
  # 底缘厚12，孔口倒角 C1。轮毂外圆 84、内凹至246。背锥根部与腹板圆滑连接。
  p=[(26,225),(41,225),(42,226),(42,246),(45,249),(65,249),(68,252),(68,257.5),ah(-6.5,K),ah(4,K),ah(4),ah(-7),(96,273),(26,273),(25,272),(25,226)]
  arcs={3:(45,246),5:(65,252)}
 sm=d.SketchManager;fm=d.FeatureManager
 def pt(a):return a[0]*.001,a[1]*.001,0.
 plane(d,1);sm.InsertSketch(True);sm.AddToDB=True
 try:
  sm.CreateCenterLine(0.,(p[0][1]-10)*.001,0.,0.,.345 if not i else .288,0.)
  for j,(a,b)in enumerate(zip(p,p[1:]+p[:1])):
   if j not in arcs:assert sm.CreateLine(*pt(a),*pt(b))
   else:
    g=arcs[j];ori=(a[0]-g[0])*(b[1]-g[1])-(a[1]-g[1])*(b[0]-g[0])
    assert sm.CreateArc(*pt(g),*pt(a),*pt(b),1 if ori>0 else -1)
 finally:sm.AddToDB=False
 drive._rename_sketch(d,'分锥顶与两端背锥轮廓')
 d.ClearSelection2(True)
 f=fm.FeatureRevolve2(True,True,False,False,False,False,0,0,tau,0.,False,False,0.,0.,0,0.,0.,True,True,True)
 drive._checked(f,'锥齿轮轴一体毛坯' if i==0 else '锥齿轮环与轮毂')
 d.ClearSelection2(True)
def teeth(d,i,ax):
 rp,u,n,off,s,c,ah=bev(i)
 rv=rp/c;rb=rv*cos(pi/9)
 h0=max(-5.,rb-rv)
 def half(h):
  a=acos(min(1.,rb/(rv+h)))
  return pi/(2*n)+(tan(pi/9)-pi/9-tan(a)+a)/c-.1/rp
 u0=sqrt(max(0.,((rv+h0)/rb)**2-1));u1=sqrt(((rv+5.45)/rb)**2-1)
 hs=[rb*sqrt(1+(u0+(u1-u0)*k/15)**2)-rv for k in range(16)]
 start=tau*(n//6)/n
 sm=d.SketchManager;fm=d.FeatureManager
 profiles=[]
 for j,y in enumerate([ah(4,K)[1]-.6,ah(-5)[1]+.65]):
  def pt(h,a):
   r,t=ah(h);rad=(y-off)*r/(t-off)*.001
   return rad*cos(a),rad*sin(a),0.
  plane(d,0);assert fm.InsertRefPlane(264,y*.001,0,0.,0,0.)
  ref=feats(d)[-1][-1];ref.Name='小端基准' if j==0 else '大端基准'
  d.ClearSelection2(True);ref.Select2(False,0);sm.InsertSketch(True);sm.AddToDB=True
  try:
   lo=[pt(h,start+half(h)) for h in hs];hi=[pt(h,start+tau/n-half(h)) for h in hs]
   for seq in (lo,hi[::-1]):assert sm.CreateSpline2(dbl([t for p in seq for t in p]),True)
   assert sm.CreateLine(*lo[-1],*hi[-1])
   p=pt(-5,start+half(h0));q=pt(-5,start+tau/n-half(h0))
   if h0>-4.999:assert sm.CreateLine(*p,*lo[0])and sm.CreateLine(*hi[0],*q)
   assert sm.CreateArc(0.,0.,0.,*p,*q,1)
  finally:sm.AddToDB=False
  d.ClearSelection2(True);sm.InsertSketch(True)
  f=feats(d)[-1][-1];f.Name=('大'if j else'小')+'端背锥当量渐开线'
  profiles.append((f,(lo[6][0],lo[6][1],-y*.001)))
  d.ClearSelection2(True);ref.Select2(False,0);prop(d,'BlankRefGeom');d.ClearSelection2(True)
 for j,(f,loc) in enumerate(profiles):
  assert d.Extension.SelectByID2(f.Name,'SKETCH',*loc,j!=0,1,null,0)
  d.SelectionManager.SetSelectionPoint2(j+1,1,*loc)
 gap=fm.InsertCutBlend(False,False,False,1.,0,0,False,0.,0.,0,True,True)
 drive._checked(gap,'共锥顶直母线齿槽');d.ClearSelection2(True)
 assert ax.Select2(False,1) and gap.Select2(True,4)
 pat=fm.FeatureCircularPattern4(n,tau,False,'',True,True,False)
 drive._checked(pat,'锥齿阵列'+str(n)+'齿');d.ClearSelection2(True)
 if i==3:
  plane(d,0);sm.InsertSketch(True);sm.AddToDB=True
  try:
   for x,y in ((0,55),(-55,0),(0,-55),(55,0)):
    assert sm.CreateCircleByRadius(x*.001,y*.001,0.,.007)
  finally:sm.AddToDB=False
  drive._rename_sketch(d,'锥齿轮腹板四孔');d.ClearSelection2(True)
  feat=fm.FeatureCut3(True,False,False,1,0,.5,0.,False,False,False,False,0.,0.,False,False,False,False,False,True,True,True,True,False,0,0.,False)
  drive._checked(feat,'四孔直径14分布圆110');d.ClearSelection2(True)
def build(sw,d,i):
 sm=d.SketchManager;sm._FlagAsMethod('CreateSpline2','CreateArc','CreateLine','CreateCornerRectangle','CreateCircleByRadius')
 blank(d,i)
 drive._keys(d,i);ax=drive._axis(d,i)
 teeth(d,i,ax)
 prop(d,'EditRebuild3')
 measure(d)
