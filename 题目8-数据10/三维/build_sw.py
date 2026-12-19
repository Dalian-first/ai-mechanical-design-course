import os,sys,site,time
from pathlib import Path

import pythoncom as pc
import win32com.client as w
from win32com.client import VARIANT
def iref():return VARIANT(pc.VT_BYREF | pc.VT_I4,0)
null=VARIANT(pc.VT_DISPATCH,None)
def say(*a):
 print(*a,flush=True)
 with (Path(__file__).parent/'sw2024.log').open('a',encoding='utf8') as f:print(*a,file=f)
def prop(o,n):
 p=getattr(o,n)
 return p() if callable(p) and not hasattr(p,'_oleobj_') else p
say('start',sys.argv[1:])
sw=w.DispatchEx('SldWorks.Application')
ours=True
say('SW',prop(sw,'RevisionNumber'),ours,'Count',prop(sw,'GetDocumentCount'))

import json
folder=Path(__file__).resolve().parent/'SW2024'
meta=json.loads((folder/'components.json').read_text())
def make_assembly(tag):
 template=r'C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2024\templates\gb_assembly.asmdot'
 assy=sw.NewDocument(template,0,0.,0.)
 if not assy:raise ValueError('no template')
 err=iref(); warn=iref()
 names=[]; transforms=[];labels=[]
 for name,col,hide,ofs in meta:
  if tag=='open' and hide:continue
  part=folder/(name+'.SLDPRT')
  if not part.exists():raise FileNotFoundError(part)
  names.append(str(part));labels.append('')
  transforms.extend([1.,0.,0.,0.,1.,0.,0.,0.,1.,*ofs,1.,0.,0.,0.])
 say('assembly',len(names))
 try:
  raw=assy._oleobj_.QueryInterface(pc.MakeIID('{83A33D35-27C5-11CE-BFD4-00400513BB57}'),pc.IID_IDispatch)
  ad=w.Dispatch(raw)
  ad._FlagAsMethod('AddComponents3','GetComponentCount')
  say('interface',ad.GetComponentCount(True))
  added=ad.AddComponents3(VARIANT(pc.VT_ARRAY|pc.VT_BSTR,names),VARIANT(pc.VT_ARRAY|pc.VT_R8,transforms),VARIANT(pc.VT_ARRAY|pc.VT_BSTR,labels))
  say('assembled',ad.GetComponentCount(True))
  if ad.GetComponentCount(True)!=len(names): raise ValueError('missing')
  for component in (added or []):
   if component:
    try:
     component.Select4(False,null,False)
     prop(ad,'FixComponent')
    except:break
  assy._FlagAsMethod('ClearSelection2','ShowNamedView2','SaveBMP')
  assy.ClearSelection2(True)
  ok=assy.Extension.SaveAs(str(folder/('T8D10_'+tag+'.SLDASM')),0,1,null,err,warn)
  say('assembly_saved',ok,err.value,warn.value)
  prop(assy,'EditRebuild3')
  assy.ShowNamedView2('',7)
  prop(assy,'ViewZoomtofit2')
  ok=assy.Extension.SaveAs(str(folder/('T8D10_'+tag+'.SLDASM')),0,1,null,err,warn)
  say('assembly_saved',ok,err.value,warn.value)
 finally:
  sw.CloseDoc(prop(assy,'GetTitle'))
interconnect=sw.GetUserPreferenceToggle(691)
say('interconnect',interconnect)
if prop(sw,'GetDocumentCount')!=0:raise ValueError('Existing work')
sw.CommandInProgress=True
try:
 for name,col,tg,nsol in meta:
  p=(folder/(name+'.step')).resolve()
  dest=p.with_suffix('.SLDPRT')
  if dest.exists():continue
  say(name,nsol)
  err=iref();warn=iref()
  data=sw.GetImportFileData(str(p))
  if data:data.MapConfigurationData=False
  doc=sw.LoadFile4(str(p),'' if interconnect else 'r',data if data else null,err)
  if not doc:say('failed',err.value);continue
  try:
   title=prop(doc,'GetTitle')
   say('loaded',title,prop(doc,'GetType'))
   if prop(doc,'GetType')!=1:continue
   rgb=[v/255 for v in bytes.fromhex(col)]
   try:doc.MaterialPropertyValues=VARIANT(pc.VT_ARRAY|pc.VT_R8,rgb+[.5,.8,.42,.38,0.,0.])
   except Exception as e:say('color',e)
   ok=doc.Extension.SaveAs(str(dest),0,1,null,err,warn)
   say('saved',ok,err.value,warn.value)
  finally:sw.CloseDoc(prop(doc,'GetTitle'))
 for tag in ('open','closed'):
  if (folder/('T8D10_'+tag+'.SLDASM')).exists():raise FileExistsError(tag)
  try:make_assembly(tag)
  except Exception as ex:
   import traceback
   say(traceback.format_exc());raise
finally:
 sw.CommandInProgress=False




