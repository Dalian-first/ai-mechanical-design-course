from modules import *
from platform8 import axes,L
from platform8 import T
RIGID={0:'高速轴组',1:'中间轴组',2:'低速轴组',97:'下箱座及油路',98:'上箱盖及通气'}
def modulepath(k):return stage/(T+'_'+RIGID[k]+'.SLDASM')
groups={j:[j]+Rig[j] for j in range(3)}
KIND={}
for n,ids in groups8.items():
 if n=='上箱':ids=[98]+[i for i in ids if i!=98]
 key=ids[0];KIND[n]=key
 groups[key]=ids
 if key not in RIGID:RIGID[key]={'端盖':'轴承端盖与密封','紧固':'合箱紧固组件','端盖上排':'端盖上排螺钉','压盖':'中间支承压盖及螺栓'}.get(n,n)
assert sorted(sum(groups.values(),[]))==list(range(len(meta)))
import modules
modules.modulepath=modulepath
hide1=[KIND[k]for k in ['上箱','紧固','端盖上排','压盖']if k in KIND]
hide2=hide1+[97,KIND['端盖']]
def angle3(cs):
 def obs(i):
  m=cs[i].Transform2.ArrayData
  return atan2(m[5],m[4])if i==0 and not co else atan2(m[1],m[0])
 return [round(degrees8(obs(i)),8)for i in range(3)]
def degrees8(a):return a*180/pi
def gearwrap(a,d,n,faces,ratio,rev):
 d.ClearSelection2(True)
 md=a.CreateMateData(10)
 md.EntitiesToMate=VARIANT(com.VT_ARRAY|com.VT_DISPATCH,faces)
 md.GearRatioNumerator,md.GearRatioDenominator=ratio
 md.Reverse=rev
 f=a.CreateMate(md)
 assert f,n
 f.Name=n;d.ClearSelection2(True)
 m=prop(f,'GetDefinition')
 say('gear',n,m.GearRatioNumerator,m.GearRatioDenominator,m.Reverse)
 return f
def mainmates(a,d,cs,r1,r2):
 for i,c in cs.items():
  if i in [0,1,2]:
   n='支承轴'+str(1 if co and i==2 else i+1)
   getmates(a,d,'孔轴同心_'+str(i+1),0,[subref(cs[97],n),subref(c,'轮心轴线')])
   plane_name='右视基准面'if i==0 and not co else '前视基准面'
   getmates(a,d,'轴向定位_'+str(i+1),0,[subref(cs[97],plane_name),subref(c,plane_name)])
  elif i!=97:
   for pn in ['上视基准面','前视基准面','右视基准面']:
    getmates(a,d,RIGID[i]+'_'+pn,0,[subref(cs[97],pn),subref(c,pn)])
 assert d.ForceRebuild3(False)
 for i,r in [(0,[float(Z[0]),float(Z[1])]),(1,[float(Z[2]),float(Z[3])])]:
  faces=[]
  for j in (i,i+1):
   slave=next(c for c in prop(cs[j],'GetChildren') if Path(prop(c,'GetPathName')).stem==fn(j))
   faces.append(surface(slave,j))
  gearwrap(a,d,['高速啮合','低速啮合'][i],faces,r,(r1,r2)[i])
 assert d.ForceRebuild3(False)
 f=getmates(a,d,'输入控制角',6,[subref(cs[97],'上视基准面'),subref(cs[0],'右视基准面'if co else'前视基准面')])
 assert d.ForceRebuild3(False)
 return prop(f,'GetFirstDisplayDimension').GetDimension2(0)
def vis(d,cs):
 cfg=d.ConfigurationManager.ActiveConfiguration
 base=prop(cfg,'GetDisplayStates')[0]
 if cfg.RenameDisplayState(base,'完整总装'):base='完整总装'
 for title,keys in [('开盖检查',hide1),('传动轴系',hide2)]:
  assert cfg.CreateDisplayState(title) and cfg.ApplyDisplayState(title)
  for k,c in cs.items():
   if (c.Visible==0)!=(k in keys):c.Visible=int(k not in keys)
  prop(d,'EditRebuild3')
  say('hidden',title,[k for k,c in cs.items()if c.Visible==0])
  assert cfg.ApplyDisplayState(base)
 for k,c in cs.items():
  if c.Visible==0:c.Visible=1
 prop(d,'EditRebuild3')
def master(s,r1=False,r2=False,depth=0):
 keys=[97,0,1,2]+[k for k in groups if k not in (0,1,2,97)]
 d=new(s,2)
 try:
  a,cs=addmodules(d,keys)
  say('inserted',list(cs))
  dm=mainmates(a,d,cs,r1,r2)
  adjust=[]
  for step in [0,-5,-57,0]:
   dm.SystemValue=(90+step)*pi/180
   ok=d.ForceRebuild3(False);act=angle3(cs)
   say('driven',ok,step,act);assert ok
   if step:
    assert abs(abs(act[0])-abs(step))<.00001
    if not np.allclose(act,[act[0],-act[0]*I1,act[0]*I1*I2],atol=.00001):
     assert depth<2
     adjust=[r1^(act[0]*act[1]>0),r2^(act[1]*act[2]>0),depth+1]
     break
  if not adjust:
   assert not any(v[2] for v in inspectmates(d))
   vis(d,cs);view(d,7)
   save(d,stage/asmname)
   (dir/'sign.json').write_text(json.dumps([r1,r2]))
   rr=inter(a);(dir/'assemblytest.json').write_text(json.dumps(rr,ensure_ascii=False))
 finally:close(s,d)
 if adjust:master(s,*adjust)
def buildmodules(s):
 data={}
 for k,ids in groups.items():
  if not all(piece(i).is_file()for i in ids):say('missing module',k);continue
  try:makegroup(s,k,ids,data)
  except Exception:traceback.print_exc()
 if all(modulepath(k).exists() for k in groups)and not (stage/asmname).exists():master(s)
