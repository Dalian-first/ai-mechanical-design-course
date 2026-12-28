import sys,os,time,math,ctypes,site,json,traceback
from pathlib import Path
dir=Path(__file__).resolve().parent
base=dir.parents[1]
lib=dir
out=dir/'pack'
stage=dir/'build'

import pythoncom as com,win32com.client as wc,win32gui,win32process
import numpy as np
from win32com.client import VARIANT
try:ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
except:pass
pid=0
def say(*args):print(*args,flush=True)
def prop(obj,key):
 a=getattr(obj,key)
 return a() if callable(a) and not hasattr(a,'_oleobj_') else a
null=VARIANT(com.VT_DISPATCH,None)
def iv():return VARIANT(com.VT_BYREF|com.VT_I4,0)
def dbl(seq):return VARIANT(com.VT_ARRAY|com.VT_R8,seq)
def strarr(seq):return VARIANT(com.VT_ARRAY|com.VT_BSTR,seq)
def save(doc,file):
 if file.exists():raise FileExistsError(file)
 err=iv();warn=iv()
 ok=doc.Extension.SaveAs(str(file),0,1,null,err,warn)
 say('Saved',file.name,ok,err.value,warn.value)
 if not ok or err.value:raise RuntimeError(file)
def asdisp(doc,iid):return wc.Dispatch(doc._oleobj_.QueryInterface(com.MakeIID(iid),com.IID_IDispatch))
def partdoc(doc):return asdisp(doc,'{83A33D32-27C5-11CE-BFD4-00400513BB57}')
def assydoc(doc):return asdisp(doc,'{83A33D35-27C5-11CE-BFD4-00400513BB57}')
def new(sw,kind):
 p=Path(r'C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2024\templates')/('gb_part.prtdot' if kind==1 else 'gb_assembly.asmdot')
 d=sw.NewDocument(str(p),0,0.,0.)
 if not d:raise RuntimeError('template')
 d._FlagAsMethod('ShowNamedView2','ClearSelection2','ViewZoomTo2')
 return d
def feats(d):
 f=prop(d,'FirstFeature');a=[]
 while f:
  a.append((f.Name,prop(f,'GetTypeName2'),f));f=prop(f,'GetNextFeature')
 return a
def plane(d,num):
 ps=[f for nm,k,f in feats(d) if k=='RefPlane']
 d.ClearSelection2(True)
 return ps[num].Select2(False,0)
def redraw(d):prop(d,'GraphicsRedraw2')
def view(d,n,scale=1.0):
 if n:d.ShowNamedView2('',n)
 prop(d,'ViewZoomtofit2')
 if scale!=1:d.ActiveView.ZoomByFactor(scale)
 redraw(d)
def measure(doc):
 pa=partdoc(doc);bodies=pa.GetBodies2(0,False)
 if len(bodies)!=1:raise RuntimeError(str(len(bodies))+' solids')
 b=bodies[0];mass=b.GetMassProperties(1.)
 say('mass',np.round(np.array(mass[:5])*[1e3,1e3,1e3,1e9,1e6],3))
 return mass[3]*1e9
import platform8 as envB
from platform8 import meta,fn,material
def load(sw,path,kind=1,ro=True):
 spec=sw.GetOpenDocSpec(str(path))
 spec.DocumentType=kind;spec.ReadOnly=ro;spec.Silent=True;spec.UseLightWeightDefault=False;spec.LightWeight=False
 d=sw.OpenDoc7(spec)
 if not d:raise ValueError((path,spec.Error,spec.Warning))
 d._FlagAsMethod('ShowNamedView2','ClearSelection2','ViewZoomTo2','SaveBMP')
 return d
def close(sw,d):
 sw.CloseDoc(prop(d,'GetTitle'))

from contextlib import contextmanager
@contextmanager
def session(edit=False):
 old=set(win32process.EnumProcesses())
 sw=wc.DispatchEx('SldWorks.Application.32')
 pid0=prop(sw,'GetProcessID')
 say('SW',pid0,prop(sw,'RevisionNumber'),prop(sw,'GetDocumentCount'))
 if pid0 in old or prop(sw,'GetDocumentCount'):raise RuntimeError('新建专用实例失败，已停止。')
 try:
  say('工作实例',pid0)
  sw.CommandInProgress=True
  if not edit:
   yield sw
   return
  oldloc=sw.GetUserPreferenceStringValue(28)
  try:
   if not sw.SetUserPreferenceStringValue(28,oldloc+';'+str(stage)):raise RuntimeError('database')
   prop(sw,'GetMaterialDatabases')
   yield sw
  finally:
   sw.SetUserPreferenceStringValue(28,oldloc)
   say('restored',sw.GetUserPreferenceStringValue(28)==oldloc)
 finally:
  sw.CommandInProgress=False
  if prop(sw,'GetDocumentCount')==0:prop(sw,'ExitApp')
def piece(i):
 return stage/(fn(i)+'.SLDPRT')
dens={'20CrMnTi':7850,'40Cr':7850,'45钢':7850,'HT200':7200,'GCr15':7810,'NBR':1200,'黄铜':8500,'玻璃':2500,'Q235':7850,'T2':8900,'PA66':1150}
db=stage/'T602.sldmat'
if not db.exists():
 db.write_text('<?xml version="1.0" encoding="utf-16"?>\n<mstns:materials xmlns:mstns="http://www.solidworks.com/sldmaterials" version="2008.03"><classification name="T602">'+''.join(f'<material name="{k}" matid="{5000+i}"><physicalproperties><DENS displayname="质量密度" value="{v:.6f}"/></physicalproperties></material>'for i,(k,v) in enumerate(dens.items()))+'</classification></mstns:materials>',encoding='utf-16')
def appearance(d,i):
 pa=partdoc(d)
 k=material(i);pa._FlagAsMethod('SetMaterialPropertyName2')
 pa.SetMaterialPropertyName2('',str(db),k)
 d.MaterialPropertyValues=dbl([v/255 for v in bytes.fromhex(meta[i][1])]+[.5,.76,.42,.35,0.,0.])
 pm=d.Extension.CustomPropertyManager('')
 for nm,v in [('材料牌号',k),('来源','链式运输机 题目6 数据2 T602-R05'),('图号',fn(i)),('热处理','调质+齿面淬火'+('54~58 HRC' if i<2 else '50~54 HRC') if i in (0,1,3,4) else '调质' if i==2 else '按设计资料')]:
  pm.Add3(nm,30,v,2)
 if '螺栓' in fn(i) or '螺钉' in fn(i):
  grade='8.8'
  pm.Add3('性能要求',30,grade,2)
  pm.Add3('装配',30,'按装配要求使用中强度防松胶' if i not in (160,176) else '配合M12螺栓',2)
 prop(d,'EditRebuild3')
 mp=prop(d.Extension,'CreateMassProperty')
 say('material',k,mp.Density,mp.Mass,mp.Volume*1e9)
 if abs(mp.Density-dens[k])>.01:raise RuntimeError('Density mismatch')
def logrun(name):
 class Log:
  def __init__(self):
   self.fd=(dir/name).open('a',encoding='utf-8')
  def write(self,s):self.fd.write(s);self.fd.flush();sys.__stdout__.write(s)
  def flush(self):self.fd.flush();sys.__stdout__.flush()
 sys.stdout=Log();sys.stderr=sys.stdout
