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
   ad._FlagAsMethod('ResolveAllLightWeightComponents','GetLightWeightComponentCount')
   state=prop(ad,'ResolveAllLightweight')
   parts=ad.GetComponents(True)
   for c in parts:
    if prop(c,'GetSuppression')==1:
     try:c.SetSuppression2(2)
     except:pass
   say('resolve',state,'remaining lightweight',prop(ad,'GetLightWeightComponentCount'))
   count=0;diff=[];missing=[];shared=set();states=[]
   for c in parts:
    path=Path(prop(c,'GetPathName'))
    shared.add(path.name)
    if not path.is_file():missing.append(path.name)
    if path.parent!=folder:diff.append(path.name)
    states.append(prop(c,'GetSuppression'))
    if prop(c,'GetModelDoc2') is not None:count+=1
   say('components_checked',len(parts),'paths',len(shared),'resolved',count,'missing',missing[:3],'mismatch',diff[:3],'states',set(states))
  finally:sw.CloseDoc(prop(doc,'GetTitle'))
finally:
 sw.CommandInProgress=False






