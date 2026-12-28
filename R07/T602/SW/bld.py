from sheet import *
from drive import GEAR,KEYS,blank_data
ix=dir.name[-3:];A=ix[0]in '38';C=ix[0]in '56';B=ix[0]=='4'
if not A:import platform8 as P
def step(d,a,m,i):
 if i==4:
  x0,cy,z,mn,bb,co,sg,r=GEAR[4];top=39.9 if B else 36.9
  p,rh=(63.,6.5) if B else(69.5,10.);u=10 if B else 9
  v=place(d,a,m,'前视',412,224)
  ee=circles(v);call(d,v,[findpt(ee,[x0,0,None,r])],360,176,3)
  call(d,v,[findpt(ee,[x0+p,0,None,rh])],482,200,3)
  vv=verts(v)
  call(d,v,[findpt(vv,[xx,top,-cy+bb/2]) for xx in (x0-u,x0+u)],412,269,1)
  w0=section(d,a,v,[0,125,0,-125],[160,224],'B')
  vv=verts(w0)
  call(d,w0,[max((p[1],j,t)for j,(p,t) in enumerate(vv)if abs(p[2]-z)<1e-4)[-1] for z in (-cy+bb/2,-cy-bb/2)],160,84,1)
 if i==3:
  v=place(d,a,m,'上视',278,280,1,-90)
  ee=circles(v);say('circs',[p.tolist() for p,e in ee][:10])
  vv=verts(v);xb=GEAR[1][0];y,kw,kl,dh,_=KEYS[1][0]
  seg=blank_data(1);r=(27.5 if B else 25)
  off=y-(seg[0][0]+seg[-1][1])/2
  akey=round((r*r-(kw/2)**2)**.5,4)
  call(d,v,[findpt(vv,[xx,akey,-y+kl/2])for xx in(xb-kw/2,xb+kw/2)],278+off-36,280,2)
  call(d,v,[findpt(ee,[xb,0.,-z,seg[0][2]/2-1])for z in (seg[0][0],seg[-1][1])],278,351,1)
  pos=275+off
  q=section(d,a,v,[45,off,-45,off],[pos,132],'A',33)
  if q:q.ScaleDecimal=2.;q.Position=dbl([pos/1000,.132])
 if i in (1,2):
  if i==1:
   v=place(d,a,m,'前视',537,674,.5)
   u=place(d,a,m,'上视',537,298,.75 if B else 1.)
   u.DisplayState='开盖检查';d.ForceRebuild3(False)
   side=place(d,a,m,'右视',181,674,.5)
  else:
   v=place(d,a,m,'前视',530,436,.5)
   u=place(d,a,m,'上视',530,213,.5)
   side=place(d,a,m,'右视',163,436,.5)
  cs=circles(v)
  say('frontholes',[p.tolist() for p,o in cs if abs(p[1])<1.e-4][:18])
  targets=[(0,55),(120,65),(260,80)]if A else [(x,rs)for x,s,r,rs,*_ in P.CAPS[:2]]
  if A:pad=[-150,483];x1,x2,a1,a2=-119,452,8,-222
  else:pad=[-P.hR-84,P.qplate+84];x1,x2,a1,a2=-P.hR-55,P.qplate+55,-14,14-P.L
  vv=verts(v);say('bottom',[(x.tolist())for x,e in vv if x[1]==-175][:11])
  def attempt(desc,func):
   try:func()
   except Exception as e:say('尺寸未建',desc,repr(e))
  aim=[findpt(cs,[xx,0,24 if A else 26,rad])for xx,rad in targets] if A else []
  if not A:
   for xx,rad in targets:
    ok=sorted([(abs(p[3]-rad),-p[2],j,t) for j,(p,t)in enumerate(cs) if abs(p[0]-xx)<.0001 and abs(p[1])<.0001])
    if ok:aim.append(ok[0][-1])
  if len(aim)>=2:attempt('轴心',lambda:call(d,v,aim[:2],467 if i==1 else 477,787 if i==1 else 518,1))
  if A:attempt('二轴心',lambda:call(d,v,aim[1:],549 if i==1 else 542,787 if i==1 else 518,1))
  xs0=[findpt(vv,[x,-175,14 if A else None])for x in pad]
  attempt('底宽',lambda:call(d,v,xs0,v.Position[0]*1000,557 if i==1 else 356,1))
  if i==2:
   th=-150. if A else -P.floorD
   say('base candidates', [t.tolist()for t,e in vv if t[1]==th and t[0]<-80][:9])
   def baseh():
    q1=min((t[0],ii,e)for ii,(t,e)in enumerate(vv)if t[1]==th)[-1]
    call(d,v,[q1,xs0[0]],343,367,2)
   attempt('板厚',baseh)
  ee=circles(u)
  say('baseholes',[p.tolist()for p,e in ee if abs(p[3]-11)<1e-5])
  def anch():
   p1,p2,p3=[findpt(ee,[x,None,z,11])for x,z in [(x1,a1),(x2,a1),(x2,a2)]]
   call(d,u,[p1,p2],537 if i==1 else 530,(541 if A else 548) if i==1 else 321,1)
   call(d,u,[p2,p3],883 if i==1 else 717,286 if i==1 else 212,2)
  attempt('地脚距',anch)
  vv=verts(side)
  say('bottom side', [q.tolist()for q,t in vv if q[1]==-175.][:14])
  def length():
   call(d,side,[findpt(vv,[457 if A else None,-175,z])for z in ((40,-254)if A else(36,-P.L-36))],181 if i==1 else 163,557 if i==1 else 356,1)
  attempt('底长',length)


def bld(s,i,k):
 m=model(i);doc=load(s,m,2 if i==1 else 1,True)
 d=drawing(s,i)
 try:
  a=prep(d,i)
  try:step(d,a,m,i)
  except:traceback.print_exc();raise
  sheet(d,a,i)
  d.ForceRebuild3(False);prop(d,'ViewZoomtofit2');prop(d,'GraphicsRedraw2')
  path=work/(f'B_{k}_{i}')
  save(d,model(i).with_suffix('.SLDDRW'))
  save(d,path.with_suffix('.pdf'))
  data=viewdat(d)
  say('data',[(r['name'],r['type'],len(r['dimensions']))for r in data])
  path.with_suffix('.json').write_text(json.dumps(data,ensure_ascii=False,indent=1))
 finally:
  close(s,d)
  if prop(s,'GetDocumentCount'):close(s,doc)
if __name__=='__main__':
 # 本题曳引端的装拆复验要求变更四件和一套压紧件。出图前先重建整机。
 import subprocess
 if not list((dir/'build').glob('T602*传动总成.SLDASM')):
  for attempt in range(2):
   with (dir.parent/'series8'/('chainRepair602-'+str(attempt)+'.log')).open('w',encoding='utf-8')as log:
    ret=subprocess.run([sys.executable,'-B','-X','utf8','-u',str(dir/'outside.py'),'asm'],stdout=log,stderr=log)
   if list((dir/'build').glob('T602*传动总成.SLDASM')):break
  if not list((dir/'build').glob('T602*传动总成.SLDASM')):raise RuntimeError('曳引轴安装结构需复验')
 k=sys.argv[1]
 with (work/(k+'.txt')).open('w',encoding='utf-8')as fp:
  sys.stdout=fp;sys.stderr=fp
  with own()as s:
   for i in ([int(z) for z in sys.argv[2:]]or [4,3,2,1]):
    try:
     if model(i).with_suffix('.SLDDRW').exists():say('已有',i);continue
     bld(s,i,k)
    except Exception:traceback.print_exc()
    fp.flush()
   fn=work/('B_'+k+'.err')
   if not all(model(i).with_suffix('.SLDDRW').exists() for i in (4,3,2,1)):fn.write_text('missing');raise RuntimeError('缺少图纸');raise
