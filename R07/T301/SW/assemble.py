from common import *
from math import tau,pi,cos,sin,atan2
RIG={0:[5,9,13,14,19,31],1:[3,6,10,15,16,43,55],2:[4,7,8,11,12,17,18,67,79,158,159]}
moving={0,1,2}|{i for row in RIG.values() for i in row}
def addparts(sw,d,ids):
 a=assydoc(d)
 a._FlagAsMethod('AddComponents3','GetComponentCount','GetComponents','AddMate5')
 names=[];tr=[]
 for i in ids:
  p=piece(i)
  if not p.is_file():raise FileNotFoundError(p)
  names.append(str(p));tr.extend([*envB.rot(i),*meta[i][3],1.,0.,0.,0.])
 got=a.AddComponents3(strarr(names),dbl(tr),strarr(['']*len(ids)))
 if not got or len(got)!=len(ids):raise ValueError('not all added')
 assert all(c and Path(prop(c,'GetPathName')).stem==fn(i) for i,c in zip(ids,got))
 cs=dict(zip(ids,got))
 say('added',len(got),[(k,v.Name2,prop(v,'IsFixed')) for k,v in list(cs.items())[:6]])
 for condition,cmd in [(False,'FixComponent'),(True,'UnfixComponent')]:
  d.ClearSelection2(True)
  for i,c in cs.items():
   if (i in moving)==condition and prop(c,'IsFixed')==condition:
    if not c.Select4(True,null,False):raise ValueError('fix')
  if d.SelectionManager.GetSelectedObjectCount2(-1):prop(a,cmd)
  d.ClearSelection2(True)
 prop(d,'EditRebuild3')
 return a,cs
def surface(c,i):
 body=prop(c,'GetBody')
 for face in prop(body,'GetFaces'):
  surf=prop(face,'GetSurface')
  if surf and prop(surf,'IsCylinder'):
   params=surf.CylinderParams
   if abs(params[5])>.999 and abs(params[6]-[.0175,.0225,.030][i])<1e-7 and abs(params[0]-[0.,.12,.26][i])<1e-6:
    say('radius',i,params[6])
    return face
 raise RuntimeError('no face '+str(i))
