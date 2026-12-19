import os,sys,site,time
from PIL import Image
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

if prop(sw,'GetDocumentCount')!=0:raise ValueError('Existing work')
sw.CommandInProgress=True
try:
 for tag in ('open','closed'):
  p=folder/('T6D3_'+tag+'.SLDASM')
  err=iref();warn=iref()
  spec=sw.GetOpenDocSpec(str(p))
  spec.DocumentType=2;spec.ReadOnly=True;spec.Silent=True;spec.UseLightWeightDefault=False;spec.LightWeight=False
  doc=sw.OpenDoc7(spec)
  say('reopen',p.name,spec.Error,spec.Warning)
  if not doc:continue
  try:
   raw=doc._oleobj_.QueryInterface(pc.MakeIID('{83A33D35-27C5-11CE-BFD4-00400513BB57}'),pc.IID_IDispatch)
   ad=w.Dispatch(raw)
   ad._FlagAsMethod('GetComponentCount','GetComponents')
   prop(ad,'ResolveAllLightweight')
   parts=ad.GetComponents(True)
   for comp in parts:
    if prop(comp,'GetSuppression')==1:comp.SetSuppression2(2)
   prop(doc,'EditRebuild3')
   say('count',ad.GetComponentCount(True),'lightweight_or_unloaded',sum(1 for c in parts if not prop(c,'GetModelDoc2')),'fixed',sum(1 for c in parts if prop(c,'IsFixed')))
  except Exception as ex:say('count error',ex)
  doc._FlagAsMethod('SaveBMP','ShowNamedView2')
  try:
   for i,(h,v) in enumerate([(0,0),(.42,-.33),(.27,-.87),(0,.08)]):
    doc.ShowNamedView2('',7)
    view=doc.ActiveView
    view._FlagAsMethod('RotateAboutCenter','ZoomByFactor')
    if h:view.RotateAboutCenter(h,v)
    if not (i==3 or i==1 and tag=='open'):continue
    for j,s in enumerate((1.,.23)):
     prop(doc,'ViewZoomtofit2')
     if j:view.ZoomByFactor(s)
     prop(doc,'GraphicsRedraw2')
     time.sleep(.23)
     if not (j==1 and (i==3 or (i==1 and tag=='open'))):continue
     outpath=Path(os.environ.get('SW_IMAGE_TMP',str(folder.parent)))/('SW_'+('mesh' if i==1 else tag)+'.bmp')
     ok=doc.SaveBMP(str(outpath),2200,1550)
     say('capture',outpath.name,ok)
     if ok:
      with Image.open(outpath) as im: im.save(folder.parent/outpath.with_suffix('.png').name)
  finally:sw.CloseDoc(prop(doc,'GetTitle'))
finally:
 sw.CommandInProgress=False






