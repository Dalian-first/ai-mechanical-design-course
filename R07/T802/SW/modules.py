from finish import *
import drive,housing
RIGID={0:'高速轴组',1:'中间轴组',2:'低速轴组',97:'下箱座及油路',98:'上箱盖及通气',104:'合箱紧固组件',115:'端盖与密封',116:'端盖上排螺钉',20:'轴承外圈与滚珠'}
def modulepath(k):
 return stage/('T802_'+RIGID[k]+'.SLDASM')
groups={i:[i]+RIG[i] for i in range(3)}
groups.update({97:[97,101,102,103,112,113,184,185],98:[98,99,100]+list(range(91,97)),104:list(range(104,112))+list(range(160,184)),20:[i for i in range(19,91) if i not in moving]})
del groups[20]
for j,idx in enumerate((20,32,44,56,68,80)):
 RIGID[idx]=str((6307,6309,6312)[j//2])+('B游动' if j%2 else 'A定位')+'外圈及滚珠'
 groups[idx]=list(range(idx,idx+11))
for k in (115,116):
 groups[k]=[i for i in range(114,158)if bool(meta[i][2])==(k==116)]
assert sorted(sum(groups.values(),[]))==list(range(len(meta)))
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
def mainmates(a,d,cs):
 for i,c in cs.items():
  if i in (0,1,2):
   getmates(a,d,'孔轴同心_'+str(i+1),0,[subref(cs[97],'支承轴'+str(i+1)),subref(c,'轮心轴线')])
   getmates(a,d,'端面定位_'+str(i+1),0,[subref(cs[97],'前视基准面'),subref(c,'前视基准面')])
  elif i!=97:
   for plane_name in ['上视基准面','前视基准面','右视基准面']:
    getmates(a,d,RIGID[i]+'_'+plane_name,0,[subref(cs[97],plane_name),subref(c,plane_name)])
 d.ForceRebuild3(False)
 for i,r in [(0,(23.,93.)),(1,(22.,69.))]:
  faces=[]
  for j in (i,i+1):
   slave=next(c for c in prop(cs[j],'GetChildren') if Path(prop(c,'GetPathName')).stem==fn(j))
   faces.append(surface(slave,j))
  f=getmates(a,d,['高速啮合','低速啮合'][i],10,faces,ratio=r)
  m=prop(f,'GetDefinition')
  say('gear',m.GearRatioNumerator,m.GearRatioDenominator,m.Reverse)
 d.ForceRebuild3(False)
 f=getmates(a,d,'输入控制角',6,[subref(cs[97],'上视基准面'),subref(cs[0],'右视基准面')])
 d.ForceRebuild3(False)
 return prop(f,'GetFirstDisplayDimension').GetDimension2(0)
def angle3(cs):
 return [round(atan2(c.Transform2.ArrayData[1],c.Transform2.ArrayData[0])*180/pi,8) for c in (cs[i] for i in range(3))]
def vis(d,cs):
 cfg=d.ConfigurationManager.ActiveConfiguration
 base=prop(cfg,'GetDisplayStates')[0]
 if cfg.RenameDisplayState(base,'完整总装'):base='完整总装'
 for title,keys in [('开盖检查',[98,104,116]),('传动轴系',[97,98,104,115,116])]:
  assert cfg.CreateDisplayState(title)
  assert cfg.ApplyDisplayState(title)
  for k,c in cs.items():
   if (c.Visible==0)!=(k in keys):c.Visible=int(k not in keys)
  prop(d,'EditRebuild3')
  say('hidden',title,[k for k,c in cs.items()if c.Visible==0])
  assert cfg.ApplyDisplayState(base)
 for k,c in cs.items():
  if c.Visible==0:c.Visible=1
 prop(d,'EditRebuild3')
def master(s):
 keys=[97,0,1,2,20,32,44,56,68,80,98,104,115,116]
 d=new(s,2)
 try:
  a,cs=addmodules(d,keys)
  say('inserted',list(cs))
  dm=mainmates(a,d,cs)
  for step in [0,-5,-57,0]:
   dm.SystemValue=(90+step)*pi/180
   ok=d.ForceRebuild3(False)
   act=angle3(cs)
   say('driven',ok,step,act)
   assert np.allclose(act,[-step,step*23/93,-step*23*22/(93*69)],atol=.00001)
  warnings=inspectmates(d)
  assert not any(v[2] for v in warnings)
  vis(d,cs);view(d,7)
  save(d,stage/asmname)
  rr=inter(a)
  (dir/'assemblytest.json').write_text(json.dumps(rr,ensure_ascii=False))
 finally:close(s,d)
def buildmodules(s):
 data={}
 for k,ids in groups.items():
  if not all(piece(i).is_file()for i in ids):say('missing module',k);continue
  try:makegroup(s,k,ids,data)
  except Exception:traceback.print_exc()
 if all(modulepath(k).exists() for k in groups) and not (stage/asmname).exists():master(s)
