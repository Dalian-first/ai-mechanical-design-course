from dimension import *
import create,shutil,re
rawdir=dir/'raw';rawdir.mkdir(exist_ok=True)
testdir=dir/'parts';testdir.mkdir(exist_ok=True)
def zero(d,sk,origin,p,ax):
 for key in [('sgVERTICALPOINTS2D','sgHORIZONTALPOINTS2D'),('sgVERTICAL','sgHORIZONTAL'),('sgVERTICALPOINTS','sgHORIZONTALPOINTS')]:
  count=sk.RelationManager.GetRelationsCount(0)
  d.ClearSelection2(True);origin.Select4(False,null);p.Select4(True,null)
  d.SketchAddConstraints(key[ax]);d.ClearSelection2(True)
  if sk.RelationManager.GetRelationsCount(0)>count:return key[ax]
 try:
  rm=sk.RelationManager
  r=rm.AddRelation(VARIANT(com.VT_ARRAY|com.VT_DISPATCH,[origin,p]),26-ax)
  if r:return '轴向对齐'
 except Exception as e:say(str(e))
 return 'no'
def complete(d,f,origin,kind):
 nm=f.Name
 sm=d.SketchManager;d.ClearSelection2(True)
 assert f.Select2(False,0)
 prop(d,'EditSketch');d.ClearSelection2(True)
 sk=sm.ActiveSketch
 try:
  init=geo(sk);orig=state(sk)
  if nm.startswith('检查凸缘_'):kind=int(os.getenv('RIM','526'))
  features=[]
  rounded=any(t in nm for t in ('铸角','圆角7','检查凸缘_','检查孔_','起模半度','安装底板','分箱法兰','套筒通道','放油套筒空间','地脚沉台','两侧腰弧','R24','合箱凸缘','下座支承肋','轴旁承压台','锥齿轮输入座剖分','两侧螺栓台','可拆中座承台','油窗座','放油座','安装足中心','地脚中段','顶部视孔','矩形盖板','盖板主体','沉孔台'))
  if rounded and not nm.startswith('检查凸缘_'):kind=526 if kind!=1023 else 1023
  if orig[0]==2:
   sm.FullyDefineSketch(True,True,kind,True,1,origin,1,origin,0,0)
  d.ClearSelection2(True)
  current=state(sk)
  if current[0]==2:
   pts=prop(sk,'GetSketchPoints2')
   order=sorted(range(len(pts)),key=lambda j:(int(abs(init[j,0])<1e-8)+int(abs(init[j,1])<1e-8),j))
   for j in order:
    if prop(sk,'GetConstrainedStatus')!=2:break
    point=pts[j];x,y=init[j]
    if abs(x)<1e-8 and abs(y)<1e-8:
     d.ClearSelection2(True);origin.Select4(False,null);point.Select4(True,null)
     d.SketchAddConstraints('sgCOINCIDENT');d.ClearSelection2(True)
     features.append('origin')
     continue
    for k in ((1,0) if (('键' in nm and abs(x)<.01) or j>0) else (0,1)):
     if k==0 and j==1 and abs(init[j,0]-init[0,0])<1e-10 and len(pts)>2:continue
     if prop(sk,'GetConstrainedStatus')!=2:break
     if abs(init[j,k])<1e-9:
      t=zero(d,sk,origin,point,k)
      if t!='no':
       features.append(t);continue
     result=setdim(d,sk,origin,point,k)
     features.append(result)
  if prop(sk,'GetConstrainedStatus')==2 and rounded:
   d.ClearSelection2(True)
   sm.FullyDefineSketch(True,True,1023,True,2,origin,2,origin,0,0)
  if prop(sk,'GetConstrainedStatus')==2:
   for seg in prop(sk,'GetSketchSegments'):
    if prop(sk,'GetConstrainedStatus')!=2:break
    if prop(seg,'GetType')!=1:continue
    d.ClearSelection2(True)
    if seg.Select4(False,null):
     dd=d.AddDimension2(.06,.055,0.)
     features.append(['rad',dd and dd.GetDimension2(0).DrivenState])
  manager=sk.RelationManager
  if manager.GetRelationsCount(2):
   for rel in manager.GetRelations(2) or []:
    try:
     ds=prop(rel,'GetDisplayDimension')
     say('extra',prop(rel,'GetRelationType'),ds and ds.GetDimension2(0).DrivenState)
     if ds and ds.GetDimension2(0).DrivenState==1:
      say('deleted',manager.DeleteRelation(rel))
    except Exception:traceback.print_exc()
  after=state(sk)
  final=geo(sk)
  diff=np.max(np.abs(init-final))*1000 if init.shape==final.shape else 9999.
  err=[sk.RelationManager.GetRelationsCount(t) for t in (1,2)]
  say('D',nm,orig,current,after,features[:10],round(diff,9),err)
  return dict(name=nm,initial=orig,automatic=current,final=after,added=features,shift_mm=float(diff),issues=err)
 finally:
  d.ClearSelection2(True)
  if sm.ActiveSketch:sm.InsertSketch(True)
  d.ClearSelection2(True)
def vol(d):
 pa=partdoc(d);bds=pa.GetBodies2(0,False)
 if len(bds)!=1:raise ValueError('body count')
 return bds[0].GetMassProperties(1.)[3]*1e9
def build(sw,i,kind=518):
 key=fn(i)
 raw=rawdir/piece(i).name
 final=piece(i)
 say('part',i,key,kind)
 if final.exists():return
 if not raw.exists():
  create.stage=rawdir
  create.piece=lambda i:rawdir/(fn(i)+'.SLDPRT')
  create.create(sw,i)
 loc=testdir/final.name
 shutil.copyfile(raw,loc)
 d=load(sw,loc,1,False)
 try:
  ref=vol(d);origin=originpt(d)
  try:d.ActiveView.EnableGraphicsUpdate=False
  except Exception:pass
  rec=[]
  for nm,k,f in feats(d):
   if k!='ProfileFeature':continue
   if re.fullmatch('草图[0-9]+',nm):
    f.Name=({(2,'草图4'):'端螺纹底孔定位',(2,'草图5'):'端螺纹直径定位',(158,'草图1'):'止推环轴向剖面',(159,'草图1'):'沉头螺钉回转截面',(159,'草图2'):'内六角截面'}.get((i,nm),key[7:]+'轮廓'+nm[2:]))
   r=complete(d,f,origin,kind);rec.append(r)
   if r['final'][0]!=3 or r['shift_mm']>.00001 or any(r['issues']):say('suspect',i,nm)
  assert d.ForceRebuild3(False)
  actual=vol(d)
  try:d.ActiveView.EnableGraphicsUpdate=True
  except Exception:pass
  view(d,7)
  say('delta',i,actual-ref)
  if abs(actual-ref)>max(.0001,ref*1e-6) or any(x['final'][0]!=3 or x['shift_mm']>.00001 or any(x['issues']) for x in rec):
   say('failed',i)
   return
  d.ClearSelection2(True)
  e=iv();w=iv()
  if not d.Save3(1,e,w) or e.value:raise RuntimeError(('save',e.value,w.value))
  (testdir/(key+'.json')).write_text(json.dumps(dict(id=i,initial_volume=ref,final_volume=actual,sketches=rec),ensure_ascii=False,indent=1),encoding='utf8')
  if i<900:
   dest=globals().get('stepdir',dir/'gearcheck')/f'g{i}.step'
   if not dest.exists():
    try:save(d,dest)
    except Exception:traceback.print_exc()
 finally:close(sw,d)
 shutil.copyfile(loc,final)
 say('success',i)
def run(ids,kind=518):
 with session(True) as sw,prefs(sw):
  for i in ids:
   try:build(sw,i,kind)
   except Exception:traceback.print_exc()
