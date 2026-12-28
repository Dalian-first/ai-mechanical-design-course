from sheet import *
def step(d,a,m,i):
 if i==4:
  v=place(d,a,m,'前视',412,224)
  ee=circles(v);call(d,v,[findpt(ee,[260,0,None,32.5])],360,176,3)
  say('holes',[p.tolist()for p,e in ee if abs(p[3]-10)<1e-4])
  call(d,v,[findpt(ee,[329.5,0,None,10])],482,200,3)
  vv=verts(v)
  call(d,v,[findpt(vv,[xx,36.9,-105.]) for xx in (251.,269.)],412,269,1)
  u=section(d,a,v,[0,125,0,-125],[160,224],'B')
  vv=verts(u);say('sec',[(p.tolist())for p,t in vv if abs(p[2]+140)>34.9][:8])
  call(d,u,[max((p[1],j,t)for j,(p,t) in enumerate(vv)if abs(p[2]-z)<1e-4)[-1]for z in(-105,-175)],160,84,1)
 if i==3:
  v=place(d,a,m,'上视',278,280,1,-90)
  ee=circles(v);say('circs',[p.tolist() for p,e in ee][:12])
  vv=verts(v)
  call(d,v,[findpt(vv,[x,24,-39.4])for x in(113,127)],129,280,2)
  call(d,v,[findpt(ee,[120.,0.,z,21.5])for z in (12.5,-226.5)],278,351,1)
  q=section(d,a,v,[45,-45,-45,-45],[181,135],'A',33)
  if q:q.ScaleDecimal=2.;q.Position=dbl([.181,.135])
 if i in (1,2):
  if i==1:
   v=place(d,a,m,'前视',537,674,.5)
   u=place(d,a,m,'上视',537,298,1)
   u.DisplayState='开盖检查';d.ForceRebuild3(False)
   side=place(d,a,m,'右视',189,674,.5)
  else:
   v=place(d,a,m,'前视',530,436,.5)
   u=place(d,a,m,'上视',530,213,.5)
   side=place(d,a,m,'右视',172,436,.5)
  cs=circles(v)
  say('frontholes',[p.tolist()for p,o in cs if p[0]in(0,120,260) and p[1]==0][:18])
  axyz=[findpt(cs,[xx,0,24,rad])for xx,rad in [(0,55),(120,65),(260,80)]]
  call(d,v,axyz[:2],467 if i==1 else 477,787 if i==1 else 518,1)
  call(d,v,axyz[1:],549 if i==1 else 542,787 if i==1 else 518,1)
  vv=verts(v)
  call(d,v,[findpt(vv,[x,-175,14])for x in (-150,483)],v.Position[0]*1000,557 if i==1 else 360,1)
  if i==2:
   say('base candidates', [t.tolist()for t,e in vv if t[1]==-150. and t[0]<-80][:9])
   q1=min((t[0],ii,e)for ii,(t,e)in enumerate(vv)if t[1]==-150.)[-1]
   call(d,v,[q1,findpt(vv,[-150.,-175.,14])],343,392,2)
  ee=circles(u)
  say('baseholes',[p.tolist()for p,e in ee if abs(p[3]-11)<1e-5])
  hh=[findpt(ee,[x,None,z,11])for x,z in [(-119,8),(452,8),(452,-222)]]
  call(d,u,hh[:2],537 if i==1 else 530,546 if i==1 else 315,1)
  call(d,u,hh[1:],879 if i==1 else 717,286 if i==1 else 212,2)
  vv=verts(side)
  call(d,side,[findpt(vv,[457,-175,z])for z in (40,-254)],189 if i==1 else 172,557 if i==1 else 360,1)
def bld(s,i,k):
 m=model(i);doc=load(s,m,2 if i==1 else 1,True)
 d=drawing(s,i)
 try:
  a=prep(d,i)
  try:step(d,a,m,i)
  except:traceback.print_exc()
  sheet(d,a,i)
  d.ForceRebuild3(False);prop(d,'ViewZoomtofit2');prop(d,'GraphicsRedraw2')
  path=work/(f'B_{k}_{i}')
  save(d,model(i).with_suffix('.SLDDRW'))
  save(d,path.with_suffix('.pdf'))
  data=viewdat(d)
  say('data',[(r['name'],r['type'],len(r['dimensions']))for r in data])
  path.with_suffix('.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
 finally:
  close(s,d)
  if prop(s,'GetDocumentCount'):close(s,doc)
