import platform8 as E
from common import *
from math import *
def point(sw,p):return tuple(float(z)/1000 for z in (p[0],p[1],-p[2]))
def body(d):
 bds=partdoc(d).GetBodies2(0,False)
 if len(bds)!=1:raise RuntimeError(('multiple bodies',len(bds)))
 return bds[0]
def findnear(d,where,kind='edge',tol=.15):
 # Cache the list only for the active feature. Do not keep topology from a previous rebuild.
 ps=np.array([point(None,p) for p in where]);best=[(1e5,None) for _ in where]
 b=body(d);items=prop(b,'GetEdges' if kind=='edge' else 'GetFaces')
 for g in items:
  try:
   bb=None
   if kind!='edge':
    q=prop(g,'GetBox');lim=np.array(q[:6]).reshape((2,3))
    flags=np.all((ps>=lim[0]-.0005-tol*.001)&(ps<=lim[1]+.0005+tol*.001),axis=1)
   else:flags=[True]*len(ps)
   for k,p in enumerate(ps):
    if not flags[k]:continue
    v=g.GetClosestPointOn(*map(float,p))
    if v is not None:
     dist=math.dist(v[:3],p)*1000
     if dist<best[k][0]:best[k]=(dist,g)
  except Exception as e:continue
 if any(q[0]>tol for q in best):
  raise ValueError(('selector',kind,where,[round(q[0],4)for q in best]))
 return [q[1]for q in best]
def fillet(d,name,r,where,tol=.15,critical=True,flags=195):
 d.ClearSelection2(True)
 try:
  sel=findnear(d,where,tol=tol)
  for ed in sel:
   if not ed.Select4(True,null):raise RuntimeError('edge selection '+name)
  if d.SelectionManager.GetSelectedObjectCount2(-1)!=len(where):raise RuntimeError('重复边 '+name)
  fm=d.FeatureManager;fm._FlagAsMethod('FeatureFillet3','FeatureFillet2')
  f=fm.FeatureFillet3(flags,float(r)/1e3,0.,0.,0,0,0,*([None]*7))
  if not f:raise RuntimeError('Fillet failed '+name)
  f.Name=name+'_R'+str(r).replace('.','点')
  say('圆角',name,r,len(sel))
  return True
 except Exception as ex:
  say('fillet-warning',name,r,str(ex))
  if critical:raise
  return False
 finally:d.ClearSelection2(True)
def sloped(d,sm,planeh):
 # The face is shared by the coaming and its true-normal hole pattern. Obtain the sketch basis in situ.
 d.ClearSelection2(True)
 q=E.pose(22,planeh,36)
 if planeh<145:q=E.pose(36,planeh,82)
 face=findnear(d,[q],'face',.006)[0]
 assert face.Select4(False,null)
 sm.InsertSketch(True)
 xf=sm.ActiveSketch.ModelToSketchTransform
 p=np.array(xf.ArrayData)
 def transform(x,s):
  world=E.pose(x,planeh,s)
  u=np.array(point(None,world))@p[:9].reshape((3,3))*p[12]+p[9:12]
  if abs(u[2])>1e-7:raise ValueError('sloped plane '+repr(u))
  return u[:2]*1000
 x0=transform(0.,0.);a=transform(1.,0.)-x0;b=transform(0.,1.)-x0
 sign=1 if a[0]*b[1]-a[1]*b[0]>0 else -1
 say('工作面',planeh,np.round(x0,4),a,b,sign)
 return transform,sign

def draftfaces(d,name,where,angle,reverse=False):
 d.ClearSelection2(True)
 items=findnear(d,where,'face',.015)
 plane0=[f for nm,k,f in feats(d) if k=='RefPlane'][1]
 assert plane0.Select2(False,1)
 sd=prop(d.SelectionManager,'CreateSelectData')
 sd.Mark=2
 for a in items:
  if not a.Select4(True,sd):raise RuntimeError(('draft select',name))
 assert d.SelectionManager.GetSelectedObjectCount2(2)==len(where)
 try:
  fm=d.FeatureManager;fm._FlagAsMethod('InsertMultiFaceDraft')
  ft=fm.InsertMultiFaceDraft(float(angle)*pi/180,reverse,False,0,False,False)
  if not ft:raise RuntimeError(('draft',name))
  ft.Name=name+'_起模'+str(angle).replace('.','点')+'度'
  say('拔模',name,len(where),angle,reverse)
 finally:d.ClearSelection2(True)
 q=findnear(d,[where[0]],'face',2.8)[0]
 say('拔模抽检',where[0],list(prop(q,'Normal')))
