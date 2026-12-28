from common import *
from platform8 import co
from math import *
class Tools:
 def __init__(self,d):
  self.d=d; self.fm=d.FeatureManager; self.sm=d.SketchManager
  self.sm._FlagAsMethod('CreateCircleByRadius','CreateLine','CreateArc','CreateCenterLine','CreateSpline2')
 def pt(self,q):
  return q[0]*.001,q[1]*.001,0.
 def line(self,p,q):
  if math.dist(p,q)<1e-7:return
  assert self.sm.CreateLine(*self.pt(p),*self.pt(q)),(p,q)
 def arc(self,p,c,q,turn=None):
  if turn is None:turn=1 if (p[0]-c[0])*(q[1]-c[1])>(p[1]-c[1])*(q[0]-c[0]) else -1
  assert self.sm.CreateArc(*self.pt(c),*self.pt(p),*self.pt(q),turn),(p,c,q)
 def circ(self,x,y,r):
  assert self.sm.CreateCircleByRadius(x*.001,y*.001,0.,r*.001),(x,y,r)
 def poly(self,p,arcs={}):
  for j,(a,b)in enumerate(zip(p,p[1:]+p[:1])):
   if j in arcs:self.arc(a,arcs[j],b)
   else:self.line(a,b)
 def regular(self,x,y,r,n=6,a=0.):self.poly([(x+r*cos(tau*k/n+a),y+r*sin(tau*k/n+a))for k in range(n)])
 def rect(self,x,y,u,v,r=0.):
  if r==0:self.poly([(x,y),(u,y),(u,v),(x,v)]);return
  assert u-x>=2*r and v-y>=2*r,(x,y,u,v,r)
  self.poly([(x+r,y),(u-r,y),(u,y+r),(u,v-r),(u-r,v),(x+r,v),(x,v-r),(x,y+r)],{1:(u-r,y+r),3:(u-r,v-r),5:(x+r,v-r),7:(x+r,y+r)})
 def semi(self,x,r,side):
  p=(x+side*r,0.);q=(x-side*r,0.);self.arc(p,(x,0),q,1);self.line(q,p)
 def prep(self,n,p,fun):
  say('特征',n)
  assert plane(self.d,p);self.sm.InsertSketch(True);self.sm.AddToDB=True
  try:fun()
  finally:self.sm.AddToDB=False
  self.d.ClearSelection2(True)
  f=feats(self.d)[-1]
  if f[1]=='ProfileFeature':f[-1].Name=n+'_轮廓'
 def post(self,f,n):
  if not f:raise RuntimeError('特征生成失败 '+n)
  f.Name=n;self.d.ClearSelection2(True)
  return f
 def op(self,n,p,a,b,fun,cut=False,draft=0):
  # 0前视 Xh 挤出 s，1俯视 Xs 挤出 h，2右视 sh 挤出 x
  st,ed=(-a,-b)if p==0 else(a,b)
  self.prep(n,p,fun)
  dep=abs(ed-st)*.001;off=abs(st)*.001;start=3 if st else 0
  args=(True,False,(ed>st if cut else ed<st),0,0,dep,0.,bool(draft),False,draft<0,False,abs(draft),0.,False,False,False,False)
  if cut:f=self.fm.FeatureCut3(*args,False,True,True,True,True,False,start,off,st<0)
  else:f=self.fm.FeatureExtrusion2(*args,True,True,True,start,off,st<0)
  return self.post(f,n)
 def turn(self,n,p,x,profile,arcs={},cut=False):
  def draw():
   vs=[s for r,s in profile]
   self.sm.CreateCenterLine((x)*.001,(min(vs)-6)*.001,0.,x*.001,(max(vs)+6)*.001,0.)
   self.poly([(x+r,s)for r,s in profile],{k:(x+r,s)for k,(r,s)in arcs.items()})
  self.prep(n,p,draw)
  return self.post(self.fm.FeatureRevolve2(True,True,False,cut,False,False,0,0,tau,0.,False,False,0.,0.,0,0.,0.,True,True,True),n)
 def cyl(self,n,p,a,b,x,y,r,ri=0,cut=False,draft=0):
  return self.op(n,p,a,b,lambda:(self.circ(x,y,r),self.circ(x,y,ri)if ri>0 else None),cut,draft)
 def box(self,n,p,a,b,x,y,u,v,r=0,cut=False,draft=0):
  return self.op(n,p,a,b,lambda:self.rect(x,y,u,v,r),cut,draft)
def screwends(d,i):
 q=Tools(d)
 for x,s,sign in ({0:[(0,-120,1)],1:[],2:[(0,484,-1)]}if co else{0:[(0,337,-1)],1:[],2:[(140,449,-1),(140,-15.5,1)]})[i]:
  for r,L,n in [(4.25,26,'中心底孔深26'),(5,22,'轴端螺孔M10深22')]:
   q.cyl(n+('前' if sign==1 else '后'),0,s-sign,s+sign*L,x,0,r,cut=True)
