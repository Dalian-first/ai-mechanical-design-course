from ncore import *
nos=['','T403-01','T403-02','T403-03','T403-04']
sz=[(0,0),(1189,841),(841,594),(594,420),(594,420)]
def clean(d,a):
 d.ClearSelection2(True);a.ActivateView('');d.ClearSelection2(True)
def note(d,x,y,txt,h=4.,font='仿宋'):
 d.ClearSelection2(True)
 z=d.InsertNote(txt)
 if not z:raise RuntimeError(txt)
 an=prop(z,'GetAnnotation');fmt=an.GetTextFormat(0)
 fmt.CharHeight=h/1000;fmt.TypeFaceName=font
 an.SetTextFormat(0,False,fmt)
 an.SetPosition2(x/1000,y/1000,0.)
 d.ClearSelection2(True)
 return z
def sheet(d,a,i):
 clean(d,a);W,H=sz[i]; x=W-10-189;y=10
 sh=prop(a,'GetCurrentSheet');v=prop(sh,'GetProperties2');sf=v[3]/v[2];say('sheet ratio',v)
 sm=d.SketchManager
 def line(x1,y1,x2,y2):
  return sm.CreateLine(x1*.001*sf,y1*.001*sf,0.,x2*.001*sf,y2*.001*sf,0.)
 def rect(x,y,w,h):
  line(x,y,x+w,y);line(x+w,y,x+w,y+h);line(x+w,y+h,x,y+h);line(x,y+h,x,y)
 sm.AddToDB=True
 try:
  rect(25,10,W-35,H-20)
  for X,L in ((0,30),(W-15,15)):line(X,H/2,X+L,H/2)
  for Y in (0,H-15):line(W/2,Y,W/2,Y+15)
  line(x,y,x,y+50);line(x,y+50,x+189,y+50)
  for xx in (61,139):line(x+xx,y,x+xx,y+50)
  line(x,y+24,x+139,y+24);line(x+139,y+25,x+189,y+25)
  line(x,y+12,x+61,y+12);line(x+139,y+12,x+189,y+12)
 finally:sm.AddToDB=False
 clean(d,a)
 if i==1:note(d,143,485,'开盖俯视   3:4',5.2)
 note(d,x+4,y+44,'机械设计课程设计',4.4)
 note(d,x+4,y+33,'题目 4    数据 3',3.55)
 note(d,x+4,y+21,'制图',3.45);note(d,x+4,y+9,'审核',3.45)
 note(d,x+67,y+43,title(i),6.5)
 note(d,x+67,y+19,nos[i]+'   R05',4.6)
 note(d,x+143,y+43,['','组合件','HT200','20CrMnTi','20CrMnTi'][i],4.6)
 note(d,x+143,y+22,'比例  '+('1:2' if i in (1,2) else '1:1'),3.65)
 note(d,x+143,y+9,'A'+str(min(i-1,2))+'   第 1 张',3.5)
 note(d,37,H-22,'减速器    /    '+title(i)+'    /    模型联动核对页',5.5)
 note(d,W-161,H-23,'第一角投影      单位  mm',4.)
 text=[
 [],
 ['传动参数','输入转速  332.958 r/min       箱内传动比  9.79962','高速级  23 / 72 齿          低速级  23 / 72 齿','中间轴转向与输入轴相反，输出轴与输入轴同向。'],
 ['结构数据','材料  HT200      水平剖分      安装中心高  175','底板厚度  25      地脚孔  4×⌀22','座孔合箱加工，销孔合箱配铰。'],
 ['齿轮参数','法向模数  2.5      齿数  23      左旋','法向压力角  20°      螺旋角  8.277129°','齿宽  91      齿面硬度  58～62 HRC'],
 ['齿轮参数','法向模数  2.5      齿数  72      右旋','法向压力角  20°      螺旋角  8.277129°','齿宽  86      齿面硬度  58～62 HRC']][i]
 for j,t in enumerate(text):note(d,38,56-j*11,t,4.6 if j==0 else 3.6)
 clean(d,a)
def verts(v):
 a=prop(v,'GetVisibleComponents')
 comp=next((c for c in a if 'T403_98_下箱座' in c.Name2),a[0])
 p=np.array([*v.Position,0.])
 return [(np.around((np.array(prop(q,'GetPoint'))-p)*1000,4),q)for q in v.GetVisibleEntities2(comp,2)or[]]
def findpt(vv,p):
 dis=lambda r:sum((a-b)**2 for a,b in zip(r[0],p) if b is not None)
 t=min(vv,key=dis)
 if dis(t)>.00001:raise ValueError(('no point',p,t[0]))
 return t[1]
def circles(v):
 comps=prop(v,'GetVisibleComponents')
 comp=next((c for c in comps if 'T403_98_下箱座' in c.Name2),comps[0])
 res=[]
 for e in v.GetVisibleEntities2(comp,1)or[]:
  cv=prop(e,'GetCurve')
  if cv and prop(cv,'IsCircle'):
   par=np.array(cv.CircleParams);res.append((np.around(par[[0,1,2,6]]*1000,5),e))
 return res
def call(d,v,els,x,y,t):
 d.ClearSelection2(True)
 for j,el in enumerate(els):
  if not v.SelectEntity(el,j!=0):raise ValueError('sel dim')
 d._FlagAsMethod('AddDiameterDimension2')
 dd=[d.AddDimension2,d.AddHorizontalDimension2,d.AddVerticalDimension2,d.AddDiameterDimension2][t](x/1000,y/1000,0.)
 d.ClearSelection2(True)
 if not dd:raise RuntimeError(('dim',x,y))
 dm=dd.GetDimension2(0)
 say('dim',dm.FullName,round(dm.SystemValue*1000,7),dm.DrivenState,prop(dd,'GetOverride'))
 return dd
def viewdat(d):
 outv=[]
 a=drawdoc(d);v=prop(a,'GetFirstView')
 while v:
  rec={'name':prop(v,'GetName2'),'type':v.Type,'dimensions':[]}
  if v.Type!=1:
   rd=v.ReferencedDocument
   rec.update(dir=prop(v,'GetOrientationName'),tr=list(v.ModelToViewTransform.ArrayData),scale=v.ScaleDecimal,bounds=list(prop(v,'GetOutline')),cfg=v.ReferencedConfiguration,model=Path(prop(v,'GetReferencedModelName')).name,actual=prop(rd,'GetPathName') if rd else '',display=v.DisplayState)
  dd=prop(v,'GetFirstDisplayDimension5')
  while dd:
   dm=dd.GetDimension2(0);an=prop(dd,'GetAnnotation')
   rec['dimensions'].append(dict(n=dm.FullName,value_mm=dm.SystemValue*1000,driven=dm.DrivenState,over=prop(dd,'GetOverride'),dangling=prop(an,'IsDangling'),pos=list(prop(an,'GetPosition'))))
   dd=prop(dd,'GetNext5')
  outv.append(rec);v=prop(v,'GetNextView')
 return outv
