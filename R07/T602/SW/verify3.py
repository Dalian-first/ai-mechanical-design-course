from modules import *
import shutil,hashlib
from trysketch import prefs
def dump(name,o):
 (audit/name).write_text(json.dumps(o,ensure_ascii=False,indent=1),encoding='utf8')
def survey(d,idx):
 cfg=d.ConfigurationManager.ActiveConfiguration
 pd=partdoc(d);pd._FlagAsMethod('GetMaterialPropertyName2','GetBodies2')
 database=VARIANT(com.VT_BYREF|com.VT_BSTR,'')
 name=pd.GetMaterialPropertyName2(cfg.Name,database)
 mp=prop(d.Extension,'CreateMassProperty')
 tree=[];sketch={};err=[]
 for nm,k,f in feats(d):
  if k=='ProfileFeature':
   try:sketch[nm]=prop(prop(f,'GetSpecificFeature2'),'GetConstrainedStatus')
   except Exception:sketch[nm]=0
  if k in ('ICE','Boss','BossThin','Cut','Revolution','CirPattern','CutLoft','BlendCut','Cavity','Imported','Blend','Loft','Extrusion','CutExtrude','CutSweep','CutBlend') or (sketch and k not in ('ProfileFeature','RefPlane','RefAxis','OriginProfileFeature')):
   tree.append([nm,k])
   w=VARIANT(com.VT_BYREF|com.VT_BOOL,False)
   er=f.GetErrorCode2(w)
   if er:err.append((nm,er,w.value))
 bds=pd.GetBodies2(0,False)
 return dict(id=idx,part=Path(prop(d,"GetPathName")).stem,config=cfg.Name,units=prop(d,'GetUnits'),material=name,db=database.value,density=mp.Density,mass=mp.Mass,volume=mp.Volume*1e9,centroid=[v*1e3 for v in mp.CenterOfMass],features=tree,sketch=sketch,errors=err,bodies=len(bds))
def extpts(b):
 out=[]
 for i in range(3):
  for s in (-1.,1.):
   v=[0.]*3;v[i]=s
   a=[VARIANT(com.VT_BYREF|com.VT_R8,0.)for j in range(3)]
   b._FlagAsMethod('GetExtremePoint')
   if not b.GetExtremePoint(*v,*a):raise RuntimeError('no ext')
   out.append(round(a[i].value*1000,6))
 return out
def profile(d,i):
 b=partdoc(d).GetBodies2(0,False)[0]
 result=dict(box_mm=extpts(b))
 if i<=18 or i in [19,20,43,44,67,68,114,150,97,98,158,159,121,128,135,142,149,157]:
  seen=set()
  for f in prop(b,'GetFaces'):
   surf=prop(f,'GetSurface')
   if not surf or not prop(surf,'IsCylinder'):continue
   params=surf.CylinderParams
   if abs(params[5])<.999999:continue
   x,y,r=[round(params[j]*1000,5)for j in [0,1,6]]
   if abs(y)>.0001:continue
   if any((x,r)==(pt[0],pt[1]/2) and len(pt)>4 for pt in seen) and i in (0,1,3,4):continue
   verts=[]
   for e in prop(f,'GetEdges'):
    curve=prop(e,'GetCurve')
    if curve and prop(curve,'IsCircle') and abs(curve.CircleParams[5])>.999999:
     verts.append(round(-curve.CircleParams[2]*1000,5))
     continue
    for tag in ['GetStartVertex','GetEndVertex']:
     vert=prop(e,tag)
     if vert:verts.append(round(-1000*prop(vert,'GetPoint')[2],5))
   if verts:
    item=(x,round(r*2,5),min(verts),max(verts))
    if i in (0,1,3,4) and r>24:
     if i in (3,4) or r>(24 if i==0 else 30):item=item+(1,)
    seen.add(item)
  result['cylinders_X_D_start_end_mm']=sorted(set(q[:4] for q in seen))
 return result
def top(d,tag):
 d.ShowNamedView2('',5)
 prop(d,'ViewZoomtofit2');prop(d,'GraphicsRedraw2');time.sleep(.15)
 fname=dir/(tag+'.bmp')
 if d.SaveBMP(str(fname),2400,1640):
  with Image.open(fname) as im:im.save(photos/(tag+'.png'))
"""从 R03 实体读取平键槽底面和槽端圆弧。仅对 0～4 号件调用。"""
from common import *
def slotprofile(doc,i):
    if i not in range(5):return []
    values=[]
    b=partdoc(doc).GetBodies2(0,False)[0]
    for f in prop(b,'GetFaces'):
        sf=prop(f,'GetSurface')
        if not sf or not prop(sf,'IsPlane'):continue
        pp=sf.PlaneParams
        if abs(pp[1])<.999999:continue
        pts=[];circ=[]
        for edge in prop(f,'GetEdges'):
            curve=prop(edge,'GetCurve')
            if curve and prop(curve,'IsCircle'):
                cp=curve.CircleParams
                if abs(cp[4])>.999999:
                    circ.append([round(-cp[2]*1000,6),round(cp[6]*1000,6)])
            for method in ('GetStartVertex','GetEndVertex'):
                v=prop(edge,method)
                if v:pts.append([round(z*1000,6) for z in prop(v,'GetPoint')])
        if not pts:continue
        X,Y,Z=zip(*pts)
        ends=[-v for v in Z]+[q+r*s for q,r in circ for s in (-1,1)]
        if min(Y)<0 or max(Y)-min(Y)>.00001:continue
        values.append(dict(Xmin=min(X),Xmax=max(X),height=min(Y),width=round(max(X)-min(X),6),
                           begin=round(min(ends),6),end=round(max(ends),6),
                           arcs=sorted(circ),area_mm2=round(prop(f,'GetArea')*1e6,6)))
    return sorted(values,key=lambda z:z['begin'])
def feature_status(d):
 info={}
 for nm,k,f in feats(d):
  if k!='ProfileFeature':continue
  sk=prop(f,'GetSpecificFeature2')
  rm=sk.RelationManager
  count=rm.GetRelationsCount(0)
  rel=Counter()
  for r in (rm.GetRelations(0) or []):
   typ=prop(r,'GetRelationType')
   rel[typ]+=1
  info[nm]=dict(status=prop(sk,'GetConstrainedStatus'),relations=count,dangling=rm.GetRelationsCount(1),over=rm.GetRelationsCount(2),types=rel)
 return info
