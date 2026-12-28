from common import *
from assemble import *
from PIL import Image
from collections import Counter
import csv
audit=out/'审查'
photos=out/'预览'
def snapshot(d,tag,h=0.,v=0.):
 d._FlagAsMethod('SaveBMP','ShowNamedView2')
 d.ClearSelection2(True)
 d.ShowNamedView2('',7)
 mv=d.ActiveView;mv._FlagAsMethod('RotateAboutCenter','ZoomByFactor')
 if h or v:mv.RotateAboutCenter(h,v)
 prop(d,'ViewZoomtofit2');prop(d,'GraphicsRedraw2')
 time.sleep(.32)
 fname=dir/(tag+'.bmp')
 ok=d.SaveBMP(str(fname),2400,1640)
 say('snapshot',tag,ok)
 if ok:
  with Image.open(fname) as im:im.save(photos/(tag+'.png'))
  if fname.is_file() and fname.parent == dir and fname.suffix == ".bmp":fname.unlink()
def inspectmates(d):
 groups=[]
 for name,k,feat in feats(d):
  if k!='MateGroup':continue
  sub=prop(feat,'GetFirstSubFeature')
  while sub:
   ty=prop(sub,'GetTypeName2')
   if ty.startswith('Mate'):
    warn=VARIANT(com.VT_BYREF|com.VT_BOOL,False)
    groups.append([sub.Name,ty,sub.GetErrorCode2(warn),warn.value])
   sub=prop(sub,'GetNextSubFeature')
 say('mates saved',len(groups),[r for r in groups if r[2]])
 return groups
def inter(a):
 mgr=a.InterferenceDetectionManager
 try:
  mgr.TreatCoincidenceAsInterference=False
  mgr.TreatSubAssembliesAsComponents=False
  mgr.IgnoreHiddenBodies=False
  mgr.IncludeMultibodyPartInterferences=True
  mgr.ShowIgnoredInterferences=True
  say('calculating interference')
  r=prop(mgr,'GetInterferences') or []
  say('interferences',len(r),prop(mgr,'GetInterferenceCount'))
  ret=[]
  for item in r:
   row=[round(item.Volume*1e9,8),*[c.Name2 for c in item.Components]]
   say(row);ret.append(row)
  return ret
 finally:prop(mgr,'Done')
def pack(d,tgt):
 ext=d.Extension
 obj=prop(ext,'GetPackAndGo')
 obj.IncludeDrawings=True;obj.IncludeToolboxComponents=True
 obj.IncludeSuppressed=True;obj.IncludeSimulationResults=False
 obj.FlattenToSingleFolder=True
 count=prop(obj,'GetDocumentNamesCount')
 if tgt.exists():raise FileExistsError(tgt)
 tgt.mkdir()
 ok=obj.SetSaveToName(True,str(tgt))
 say('pack',ok,count,tgt)
 if not ok:raise ValueError('pack')
 ext._FlagAsMethod('SavePackAndGo')
 results=ext.SavePackAndGo(obj)
 say('pack status',Counter(results or []))
 return dict(count=count,result=results)

asmname='T301_展开式二级斜齿减速器.SLDASM'
