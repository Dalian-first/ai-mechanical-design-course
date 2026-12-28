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
meta=json.loads((lib/'layout.json').read_text('utf8'))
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
names=['输入齿轮轴23','中间齿轮轴22','输出轴','高速大齿轮93','低速大齿轮69','输入平键','中间平键','轮毂平键','输出平键']
meta+=[['T810_轴端挡板','889BA8',0,[0.,0.,0.]],['T810_沉头螺钉','445865',0,[0.,0.,0.]]]
names[2]='输出轴'
meta[18][3][2]=-0.1698
if (dir/'boltdata.py').exists():
 import boltdata
 boltdata.add(meta)
def fn(i):
 k=meta[i][0]
 j=next(n for n,r in enumerate(meta) if r[0]==k)
 v=names[j] if j<len(names) else {9:'输入轴隔套',10:'中间轴隔套',11:'输出轴隔套',12:'输出轴锁紧螺套M64',13:'输入轴A封油盘',14:'输入轴B封油盘',15:'中间轴A封油盘',16:'中间轴B封油盘',17:'输出轴封油盘',19:'6307内圈',20:'6307外圈',21:'6307滚珠',43:'6309内圈',44:'6309外圈',45:'6309滚珠',67:'6312内圈',68:'6312外圈',69:'6312滚珠',91:'检查盖螺钉M6x16',115:'A端盖螺钉M6x22',122:'B端盖螺钉M6x22',121:'输入轴A闷盖',128:'输入轴B透盖',135:'中间轴A闷盖',142:'中间轴B闷盖',149:'输出轴A闷盖',157:'输出轴B透盖',97:'下箱座',98:'上箱盖',99:'检查盖',100:'通气塞',101:'放油塞',102:'油标座',103:'油窗',104:'合箱螺栓M12x140',108:'合箱螺栓M12x180',112:'定位销',114:'输入密封',150:'输出密封'}.get(j,k.removeprefix('T810_'))
 return ('T810_%02d_' if j in (3,4) else 'T810_%02d_')%(j+1)+v
def piece(i):
 return stage/(fn(i)+'.SLDPRT')
dens={'40Cr':7850,'45钢':7850,'HT200':7200,'GCr15':7810,'NBR':1200,'黄铜':8500,'玻璃':2500,'Q235':7850,'T2':8900,'PA66':1150}
for j in (97,98): meta[j][1]=('276A74' if j==97 else '377E86')
for j in (3,4):meta[j][1]='C09A61'
for j in range(5,9):meta[j][1]='A6603A'
db=stage/'T810.sldmat'
if not db.exists():
 db.write_text('<?xml version="1.0" encoding="utf-16"?>\n<mstns:materials xmlns:mstns="http://www.solidworks.com/sldmaterials" version="2008.03"><classification name="T810">'+''.join(f'<material name="{k}" matid="{5000+i}"><physicalproperties><DENS displayname="质量密度" value="{v:.6f}"/></physicalproperties></material>'for i,(k,v) in enumerate(dens.items()))+'</classification></mstns:materials>',encoding='utf-16')
for _j in range(6):meta[91+_j][3]=[.040*(_j//2),0.,-.125*(_j%2)]
import envB
for _j in (91,92,93,94,95,96,99):meta[_j][3]=envB.tr(meta[_j][3])
def material(i):
 if i in (184,185):return 'T2'
 if i<5:return '40Cr'
 if i in [97,98]:return 'HT200'
 if i==99:return 'Q235'
 if 'Endcap' in meta[i][0]:return '45钢'
 if i in [114,150]:return 'NBR'
 if i in [100,102]:return '黄铜'
 if i==103:return '玻璃'
 if 19<=i<=90:return 'GCr15'
 if i in range(13,19):return 'Q235'
 return '45钢'
def appearance(d,i):
 pa=partdoc(d)
 k=material(i);pa._FlagAsMethod('SetMaterialPropertyName2')
 pa.SetMaterialPropertyName2('',str(db),k)
 d.MaterialPropertyValues=dbl([v/255 for v in bytes.fromhex(meta[i][1])]+[.5,.76,.42,.35,0.,0.])
 pm=d.Extension.CustomPropertyManager('')
 for nm,v in [('材料牌号',k),('来源','电动卷扬机 题目8 数据10 T810-R05'),('图号',fn(i)),('热处理','调质+齿面淬火'+('54~58 HRC' if i<2 else '50~54 HRC') if i in (0,1,3,4) else '调质' if i==2 else '按设计资料')]:
  pm.Add3(nm,30,v,2)
 if i in (91,104,108,115,122,159,160,176):
  grade='200 HV' if i==160 else '8' if i==176 else '8.8'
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
