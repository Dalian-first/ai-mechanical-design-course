from common import *
from forms8 import maker
from layoutW import *
import rebuild as rb
from trysketch import prefs
from verify3 import survey,feature_status
if isA:
 import modules as mod
 from modules import stage,angle3,mainmates,vis
 from modules import *
 hide1=[98,104,116];hide2=[97,98,104,115,116]
else:
 import mate8 as mod
 from mate8 import *
from layoutW import t,case,put,dot,axial
Xname='T'+case+'_'+{'3':'带式运输机','4':'带式运输机','5':'带式运输机','6':'链式运输机','8':'卷扬机'}[t]+'传动总成.SLDASM'
byid={e['index']:e for n,e in M.items()}
def filename(j):return byid[j]['n']
def fpart(j):return stage/(filename(j)+'.SLDPRT')
def wfile(w):return fpart(M[w['typ']]['index'])
def wm(d,i):
 k=byid[i]['m'];pa=partdoc(d)
 pa._FlagAsMethod('SetMaterialPropertyName2')
 pa.SetMaterialPropertyName2('',str(db),k)
 mat=[v/255 for v in bytes.fromhex(byid[i]['color'])]+[.48,.72,.48,.35,0.,0.,0.]
 d.MaterialPropertyValues=dbl(mat)
 pm=d.Extension.CustomPropertyManager('')
 for n,v in [('项目','题目'+t+' 数据'+str(int(case[1:]))+' R05'),('材料牌号',k),('图号',filename(i)),('说明','系统接口尺寸。外购件及工作端按占位与配合包络表达。')]:pm.Add3(n,30,v,2)
 prop(d,'EditRebuild3')
 mp=prop(d.Extension,'CreateMassProperty')
 say('material',k,mp.Density,mp.Mass,mp.Volume*1e9)
 assert abs(mp.Density-dens[k])<.01
def wbuild(sw,i):
 f=rb.rawdir/fpart(i).name
 doc=new(sw,1)
 try:
  maker(doc,byid[i]['cmd'])
  wm(doc,i)
  doc.ClearSelection2(True)
  view(doc,7)
  assert doc.ForceRebuild3(False)
  measure(doc);save(doc,f)
 finally:close(sw,doc)
def buildlist(s,want):
 from types import SimpleNamespace
 rb.create=SimpleNamespace(create=wbuild)
 rb.fn=filename;rb.piece=fpart
 for j in want:
  if fpart(j).exists():continue
  try:rb.build(s,j)
  except Exception:traceback.print_exc()
def datum(c,n):return prop(c.FeatureByName(n),'GetSpecificFeature2')
def cyl(c,r):
 for f in prop(prop(c,'GetBody'),'GetFaces'):
  z=prop(f,'GetSurface')
  if z and prop(z,'IsCylinder') and abs(z.CylinderParams[6]*1000-r)<1.e-4 and abs(z.CylinderParams[5])>.99999:return f
 raise ValueError(('cylinder',c.Name2))
def moving_set(d,keys):
 return mod.addmodules(d,keys)
def wp(w):return [float(v)for v in w['R']]+[v*.001 for v in w['p']]+[1.,0.,0.,0.]
def dump8(n,q):(dir/(n+'.json')).write_text(json.dumps(q,ensure_ascii=False,indent=1),encoding='utf8')
def gear(a,d,n,objects,rp,rev):
 d.ClearSelection2(True);md=a.CreateMateData(10)
 md.EntitiesToMate=VARIANT(com.VT_ARRAY|com.VT_DISPATCH,objects)
 md.GearRatioNumerator,md.GearRatioDenominator=rp
 md.Reverse=rev
 f=a.CreateMate(md)
 assert f,n
 f.Name=n
 d.ClearSelection2(True)
 return f
def master(sw,flipdir=None):
 keys=[97,0,1,2]+[k for k in mod.groups if k not in (97,0,1,2)]
 d=new(sw,2);retry=None
 try:
  a,cs=moving_set(d,keys)
  if isA:dm=mod.mainmates(a,d,cs)
  else:
   inv=json.loads((dir/'sign.json').read_text())
   dm=mod.mainmates(a,d,cs,*inv)
  fs=[str(wfile(e))for e in W]
  poses=sum([wp(w)for w in W],[])
  got=a.AddComponents3(strarr(fs),dbl(poses),strarr(['']*len(fs)))
  assert got and len(got)==len(fs)
  ex=dict(enumerate(got))
  setfixed(a,d,ex,set())
  say('插入',len(W))
  ref={u:ex[j]for u,j in cx.items()}
  special='mshaft' if isB else ('wdrum' if t=='8' else 'trax' if t=='6'else '')
  extra=ref.get(special)
  bases={'f':cs[97],'i':cs[0],'o':cs[2],'m':extra,'d':extra}
  for j,c in ex.items():
   w=W[j];assert Path(prop(c,'GetPathName')).name==Path(fs[j]).name
   if w['typ']==special:continue
   parent=bases[w['base']]
   if j%4==0:say('mate',j,time.strftime('%H:%M:%S'))
   assert parent
   mod.getmates(a,d,'传动装置定位_'+str(j)+'_'+w['typ'],16,[parent,c])
  if special:
   b=ref['motor'if isB else 's6datum']
   for fnm in ['轮心轴线','前视基准面']:mod.getmates(a,d,'机外轴定位_'+fnm,0,[datum(z,fnm)for z in (b,extra)])
   assert d.ForceRebuild3(False)
   eq=0 if isB else 2
   pin=next(c for c in prop(cs[eq],'GetChildren')if Path(prop(c,'GetPathName')).stem==fn(eq))
   if isB:
    oo=[cyl(extra,19),surface(pin,0)]
    r=[197.,568.];rev=True;ux='V带传动计滑差百分之一点五'
   else:
    oo=[surface(pin,2),cyl(extra,40 if t=='6'else 42.5)]
    r=[float(v)for v in J['chain'if t=='6'else'outer']['z']];rev=t=='6'
    ux='双排滚子链平均传动比'if t=='6'else'开式直齿轮啮合'
   gear(a,d,ux,oo,r,rev if flipdir is None else flipdir)
  assert d.ForceRebuild3(False)
  mm=inspectmates(d)
  assert not any(p[2]for p in mm)
  records=[]
  for n in [0,4,17,42,0]:
   dm.SystemValue=(90-n)*pi/180
   ok=d.ForceRebuild3(False);assert ok
   got=mod.angle3(cs)
   ratio1=J['h']['z'][0]/J['h']['z'][1]
   ratio2=J['l']['z'][0]/J['l']['z'][1]
   ide=[got[0],-got[0]*ratio1,got[0]*ratio1*ratio2]
   assert abs(abs(got[0])-n)<.00001
   if special:
    X=extra.Transform2.ArrayData
    got.append(degrees(atan2(X[1],X[0])))
    ide.append(ide[0]*568/197 if isB else ide[2]*r[0]/r[1]*(1 if t=='6'else -1))
   errors=[(x-y+180)%360-180 for x,y in zip(got,ide)]
   say(n,got,'差',errors)
   if max(map(abs,errors))>.00001:
    assert special and flipdir is None
    retry=not rev;break
   records.append(dict(n=n,actual=got,ideal=ide,errors=errors))
  if retry is None:
   dump8('out_kin',records)
   mod.vis(d,cs)
   view(d,7);ints=inter(a)
   dump8('out_contacts',ints)
   snapshot(d,'传动总成')
   snapshot(d,'背向观测',.92,1.83)
   if not ints:
    view(d,7);save(d,stage/Xname)
   else:raise RuntimeError('干涉 '+repr(ints[:5]))
 finally:close(sw,d)
 if retry is not None:master(sw,retry)
if __name__=='__main__':
 ids=[int(k)for k in sys.argv[1:] if k.isdigit()]or sorted(byid)
 dump8('W01',dict(M=M,W=W))
 with session(True)as s,prefs(s):
  if 'onlyasm' not in sys.argv[1:]:buildlist(s,ids)
  miss=[i for i in byid if not fpart(i).exists()]
  say('外部缺项',miss)
  if not miss and any('asm'in x for x in sys.argv[1:])and not (stage/Xname).exists():master(s)
