from pathlib import Path
import sys,math,time,shutil,os,json,traceback
work=Path(__file__).resolve().parent
sys.path.insert(0,str(work))
from modules import *
from trysketch import prefs
dest=out;nd=stage;records=dest/'审查'
def title(i):return ['','减速器装配图','下箱座','中间轴','低速大齿轮'][i]
def model(i):return nd/([None,asmname,piece(97).name,piece(1).name,piece(4).name][i])
def drawdoc(d):
 a=asdisp(d,'{83A33D33-27C5-11CE-BFD4-00400513BB57}')
 a._FlagAsMethod('CreateDrawViewFromModelView3','ActivateView','SetupSheet5','CreateSectionViewAt5')
 return a
def drawing(s,i):
 no=min(i-1,2)
 tpl=Path(r'C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2024\templates')/f'gb_a{no}.drwdot'
 d=s.NewDocument(str(tpl),0,0.,0.)
 if not d:raise RuntimeError(tpl.name)
 d._FlagAsMethod('ShowNamedView2','ClearSelection2','ViewZoomTo2','SaveBMP','AddHorizontalDimension2','AddVerticalDimension2','AddDimension2','InsertNote')
 return d
def prep(d,i):
 a=drawdoc(d)
 sheet=prop(a,'GetCurrentSheet')
 nm=prop(sheet,'GetName')
 say('sheet',nm,prop(sheet,'GetProperties2'),prop(sheet,'GetTemplateName'))
 n=min(i-1,2)
 x,y=[(1189,841),(841,594),(594,420)][n]
 ok=a.SetupSheet5(nm,11-n,13,1.,(2. if i in (1,2) else 1.),True,'',x/1000,y/1000,'',True)
 say('set',ok,prop(sheet,'GetProperties2'))
 return a
def place(d,a,m,n,x,y,size=1.,rot=0.):
 q=a.CreateDrawViewFromModelView3(str(m),'*'+n,x/1000,y/1000,0.)
 if not q:raise RuntimeError('view '+n)
 q.ScaleDecimal=float(size)
 if rot:q.Angle=math.radians(rot)
 q.Position=dbl([x/1000,y/1000])
 prop(d,'EditRebuild3')
 say('view',prop(q,'GetName2'),q.Position,prop(q,'GetOutline'),np.round(q.ModelToViewTransform.ArrayData[:13],6).tolist())
 return q
from contextlib import contextmanager
@contextmanager
def own():
 with session() as sw:
  orig=sw.GetUserPreferenceToggle(86)
  try:
   sw.SetUserPreferenceToggle(86,False)
   with prefs(sw):yield sw
  finally:sw.SetUserPreferenceToggle(86,orig)
def section(d,a,v,coords,point,label='B',opt=0):
 d.ClearSelection2(True)
 say('sec act',a.ActivateView(prop(v,'GetName2')))
 sk=prop(v,'GetSketch')
 say('sec xy',sk.ModelToSketchTransform.ArrayData)
 x1,y1,x2,y2=[w/1000 for w in coords]
 seg=d.SketchManager.CreateLine(x1,y1,0.,x2,y2,0.)
 d.ClearSelection2(True)
 say('line',seg.Select4(False,null))
 q=a.CreateSectionViewAt5(point[0]/1000,point[1]/1000,0.,label,opt,None,0.)
 say('section',bool(q))
 if q:say('sv',q.Position,prop(q,'GetOutline'),q.ModelToViewTransform.ArrayData)
 return q
