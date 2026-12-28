from trysketch import *
def geo(sk):
 return np.array([[p.X,p.Y] for p in prop(sk,'GetSketchPoints2')])
def setdim(d,sk,p0,p,ax,ddrive=True):
 d.ClearSelection2(True)
 if not (p0.Select4(False,null) and p.Select4(True,null)):return -2
 x,y=p.X,p.Y
 fn=('AddHorizontalDimension2','AddVerticalDimension2')[ax];d._FlagAsMethod(fn)
 dd=getattr(d,fn)(x*.5 if not ax else x+.013,y+.014 if not ax else y*.5,0.)
 if not dd:return -1
 dm=dd.GetDimension2(0)
 flag=dm.DrivenState
 if flag==1 and ddrive:
  d.ClearSelection2(True)
  ann=prop(dd,'GetAnnotation')
  if ann.Select3(False,null):prop(d,'EditDelete')
 return flag
def constrain(d,sk,origin,kind=518):
 sm=d.SketchManager
 d.ClearSelection2(True)
 init=geo(sk);orig=state(sk)
 if kind:
  r=sm.FullyDefineSketch(True,True,kind,True,1,origin,1,origin,0,0)
 d.ClearSelection2(True)
 say('auto',orig,state(sk),'diff',np.max(abs(geo(sk)-init)) if init.shape==geo(sk).shape else 'cnt')
 pts=prop(sk,'GetSketchPoints2')
 log=[]
 for n,p in enumerate(pts):
  if prop(sk,'GetConstrainedStatus')!=2:break
  for k in (0,1):
   if prop(sk,'GetConstrainedStatus')!=2:break
   if abs((p.X,p.Y)[k])<1e-9:
    d.ClearSelection2(True)
    if origin.Select4(False,null) and p.Select4(True,null):
     d.SketchAddConstraints(('sgVERTICALPOINTS','sgHORIZONTALPOINTS')[k])
     d.ClearSelection2(True)
     log.append('HV');continue
   log.append(setdim(d,sk,origin,p,k))
  if n<3:say(n,p.Type,log[-2:],state(sk))
 if prop(sk,'GetConstrainedStatus')==2:
  for g in prop(sk,'GetSketchSegments'):
   if prop(g,'GetType')==1:
    d.ClearSelection2(True)
    g.Select4(False,null)
    dd=d.AddDimension2(.1,.06,0.)
    say('circle',dd and dd.GetDimension2(0).DrivenState)
    if prop(sk,'GetConstrainedStatus')==3:break
 d.ClearSelection2(True)
 say('end',len(log),state(sk),'diff',np.max(abs(geo(sk)-init)) if init.shape==geo(sk).shape else 'cnt')
def originpt(d):
 fo=next(f for nm,ty,f in feats(d) if ty=='OriginProfileFeature')
 return prop(prop(fo,'GetSpecificFeature2'),'GetSketchPoints2')[0]
