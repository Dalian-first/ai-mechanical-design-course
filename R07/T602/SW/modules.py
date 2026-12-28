from finish import *
from platform8 import co,BEARINGS,axes,I1,I2,Rig,Z,groups8
def getmates(a,d,n,k,objs,align=2,ratio=None):
 d.ClearSelection2(True)
 md=a.CreateMateData(k)
 md.EntitiesToMate=VARIANT(com.VT_ARRAY|com.VT_DISPATCH,objs)
 if k==0:md.MateAlignment=align
 if k==10:
  md.GearRatioNumerator,md.GearRatioDenominator=ratio
  md.Reverse=False
 if k==6:md.Angle=pi/2
 f=a.CreateMate(md)
 if not f:raise RuntimeError(('mate',n))
 f.Name=n
 d.ClearSelection2(True)
 return f
def setfixed(a,d,cs,static):
 for condition,cmd in [(True,'FixComponent'),(False,'UnfixComponent')]:
  d.ClearSelection2(True)
  for k,c in cs.items():
   if (k in static)==condition and prop(c,'IsFixed')!=condition:
    assert c.Select4(True,null,False)
  if d.SelectionManager.GetSelectedObjectCount2(-1):prop(a,cmd)
  d.ClearSelection2(True)
def makegroup(s,key,ids,project=None):
 file=modulepath(key)
 if file.exists():return
 d=new(s,2)
 try:
  a,cs=addparts(s,d,ids)
  mark=ids[0]
  setfixed(a,d,cs,{mark})
  for i in ids[1:]:
   getmates(a,d,'刚性定位_'+str(i+1),16,[cs[mark],cs[i]])

  assert d.ForceRebuild3(False)
  view(d,7)
  errors=inspectmates(d)
  if len(errors)!=len(ids)-1 or any(e[2] for e in errors):raise RuntimeError('bad mate')
  save(d,file)
  interference=inter(a)
  (dir/('sub'+str(key)+'.json')).write_text(json.dumps({'mates':errors,'interference':interference},ensure_ascii=False),encoding='utf8')
  if project is not None:project[str(key)]=dict(ids=ids,mates=errors)
 finally:close(s,d)
def addmodules(d,keys):
 a=assydoc(d);a._FlagAsMethod('AddComponents3','GetComponents','GetComponentCount')
 identity=[1.,0.,0.,0.,1.,0.,0.,0.,1.,0.,0.,0.,1.,0.,0.,0.]
 got=a.AddComponents3(strarr([str(modulepath(i)) for i in keys]),dbl(identity*len(keys)),strarr(['']*len(keys)))
 assert got and len(got)==len(keys)
 cs=dict(zip(keys,got))
 for i,c in cs.items():
  assert Path(prop(c,'GetPathName'))==modulepath(i)
 setfixed(a,d,cs,{97})
 return a,cs
def subref(c,n):
 if n.startswith('支承轴') or n=='轮心轴线':
  c=next(q for q in prop(c,'GetChildren') if Path(prop(q,'GetPathName')).stem in [fn(i) for i in (97,0,1,2)])
 return prop(c.FeatureByName(n),'GetSpecificFeature2')
