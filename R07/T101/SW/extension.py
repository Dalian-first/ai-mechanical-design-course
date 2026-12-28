from modules import *
from pathlib import Path
from rebuild import prefs
import shutil
from rebuild import complete,originpt
import calc as des
des.a=des.ac;des.mh=360;des.mx=sqrt0=(des.a**2-des.mh**2)**.5;des.theta=math.atan2(des.mh,des.mx)
from math import *
EXT=dir/'ext'
DRW=dir/'pack/审查'
PATH=['T101_W01_主动带轮125','T101_W02_从动带轮315','T101_W03_电机平键10x8x63','T101_W04_带轮轴端压板','T101_W05_带轮沉头螺钉M10x25','T101_W06_A1640带安装包络','T101_W07_Y132S4安装界面']
PATH+=['T101_W08_焊接张紧滑座','T101_W09_电机螺栓M10x50','T101_W10_压垫11x24x2','T101_W11_电机螺母M10']
PATH+=['T101_W12_LX4半联轴器接口','T101_W13_平端紧定M8x20','T101_W14_弹性柱销占位','T101_W15_联轴器挡板','T101_W16_挡板螺钉M6x14','T101_W17_滚筒及轴接口300','T101_W18_滚筒平键16x10x100']
PATH+=['T101_W19_电动机轴伸']
fil=lambda i:EXT/(PATH[i]+'.SLDPRT')
assy=EXT/'T101_带传动安装总成.SLDASM'
class Builder:
 def __init__(s,d):
  s.doc=d;s.sm=d.SketchManager;s.fm=d.FeatureManager
  s.sm._FlagAsMethod('CreateLine','CreateArc','CreateCircleByRadius','CreateCenterLine','CreateCornerRectangle','CreateSketchSlot')
 def start(s,p):
  assert plane(s.doc,p)
  s.sm.InsertSketch(True);s.sm.AddToDB=True
 def end(s,n):
  s.sm.AddToDB=False;s.doc.ClearSelection2(True)
  f=feats(s.doc)[-1];assert f[1]=='ProfileFeature';f[2].Name=n+'轮廓'
 def v(s,p):return(p[0]/1000,p[1]/1000,0.)
 def edge(s,a,b):assert s.sm.CreateLine(*s.v(a),*s.v(b))
 def arc(s,o,a,b):assert s.sm.CreateArc(*s.v(o),*s.v(a),*s.v(b),1)
 def poly(s,P):
  for a,b in zip(P,P[1:]+P[:1]):s.edge(a,b)
 def circle(s,x,y,r):assert s.sm.CreateCircleByRadius(*s.v((x,y)),r/1000.)
 def rect(s,x1,y1,x2,y2):assert s.sm.CreateCornerRectangle(*s.v((x1,y1)),*s.v((x2,y2)))
 def turn(s,P,n):
  s.start(1)
  v=[e[1]for e in P];assert s.sm.CreateCenterLine(0.,(min(v)-3)*.001,0.,0.,(max(v)+3)*.001,0.)
  s.poly(P);s.end(n)
  f=s.fm.FeatureRevolve2(True,True,False,False,False,False,0,0,2*pi,0.,False,False,0.,0.,0,0.,0.,True,True,True)
  if not f:raise RuntimeError(n)
  f.Name=n;s.doc.ClearSelection2(True)
 def extrude(s,n,st,en,cut=False,draft=0.):
  s.end(n)
  dep=abs(en-st)*.001;mode=3 if st else 0;off=abs(st)*.001
  if cut:f=s.fm.FeatureCut3(True,False,en>st,0,0,dep,0.,bool(draft),False,draft<0,False,abs(draft),0.,False,False,False,False,False,True,True,True,True,False,mode,off,st<0)
  else:f=s.fm.FeatureExtrusion2(True,False,en<st,0,0,dep,0.,bool(draft),False,draft<0,False,abs(draft),0.,False,False,False,False,True,True,True,mode,off,st<0)
  if not f:raise RuntimeError(n)
  f.Name=n;s.doc.ClearSelection2(True)
 def pulley(s,i):
  R,angle,r,hub,ri,E,F,W=[(62.5,38,19,32,46,-117,-35,24),(157.5,38,15,30,136,-112,-40,16)][i]
  H=R+3;K=R-9;t=tan(radians(angle/2));b1=5.5+3*t;b0=5.5-9*t
  P=[(r+1,E),(hub-1,E),(hub,E+1),(hub,-75-W/2),(ri,-75-W/2),(ri,-100),(H-1,-100),(H,-99)]
  for y in (-90,-75,-60):P+=[(H,y-b1),(K,y-b0),(K,y+b0),(H,y+b1)]
  P+=[(H,-51),(H-1,-50),(ri,-50),(ri,-75+W/2),(hub,-75+W/2),(hub,F-1),(hub-1,F),(r+1,F),(r,F-1),(r,E+1)]
  s.turn(P,'三槽A型带轮旋转截面'+str(angle)+'度')
  s.start(0);g=(4 if i else 5);s.rect(-g,8,g,r+3.3)
  s.extrude('轮毂贯通键槽'+str(2*g),118,32,True)
  if i==1:
   s.start(0)
   for j in range(6):s.circle(83*cos(j*pi/3),83*sin(j*pi/3),27.)
   s.extrude('腹板减重及拉拔孔6处',103,46,True)
 def key(s,cut=False):
  s.start(1)
  k=26.6 if cut else 26.5
  assert s.sm.CreateSketchSlot(0,0,.010,0.,(-75-k)*.001,0.,0.,(-75+k)*.001,0.,.005,-.075,0.,1,False)
  if cut:s.extrude('电机轴10宽圆头键槽',25,14,True)
  else:s.extrude('A型平键10x8x63',14,22,False)
 def plate(s):
  s.turn([(10,-6),(23.5,-6),(24,-5.5),(24,-.5),(23.5,0),(5.5,0),(5.5,-1.5)],'压板及沉孔')
 def screw(s):
  s.turn([(0,-6),(10,-6),(5,-1),(5,18.5),(4.5,19),(0,19)],'M10公称螺杆及90度沉头')
  s.start(0);s.poly([(6/sqrt(3)*cos(j*pi/3),6/sqrt(3)*sin(j*pi/3)) for j in range(6)])
  s.extrude('内六角6',6.5,2.2,True)
 def belt(s):
  a=des.a;ph=des.phi
  def loop(u):
   R=157.5+u;r=62.5+u;D=sin(ph);E=cos(ph)
   p=(R*D,R*E);q=(p[0],-p[1]);v=(a+r*D,r*E);w=(v[0],-v[1])
   s.start(0);s.arc((0.,0.),p,q);s.edge(q,w);s.arc((a,0.),w,v);s.edge(v,p)
  loop(2.75);s.extrude('环带外包络',-6.26,6.26)
  loop(-5.25);s.extrude('环带内轮廓',8,-8,True)
  for f in (1,-1):
   loop(2.65);s.extrude('侧壁斜度'+('外'if f==1 else '内'),6.26*f,3.62*f,True,atan(7.90/2.64))
 def shaft(s):
  import drive
  s.turn([(0,-115),(18,-115),(19,-114),(19,-35),(22,-35),(22,75),(21,76),(0,76)],'Y132S轴伸38长80')
  s.key(True)
  for r,L,n in [(4.25,26,'协议底孔8.5'),(5,22,'协议轴端M10深22')]:
   s.start(0);s.circle(0,0,r);s.extrude(n,115.5,115-L,True)
  drive._axis(s.doc,0)
 def motor(s):
  import drive
  P=[(22,-26),(56,-26),(59,-23),(59,-18),(87,-18),(103,-2),(103,10),(119,10),(119,265),(116,265),(116,274),(127,274),(127,338),(123,344),(95,358),(88,360),(0,360),(0,80),(22,80)]
  s.turn(P,'B3机座与风罩安装包络')
  ax=drive._axis(s.doc,0)
  s.start(0);s.poly([(113,-2.5),(128,-2.5),(130,-1),(130,1),(128,2.5),(113,2.5)])
  s.extrude('散热肋单元',-18,-258)
  f=feats(s.doc)[-1][-1]
  assert ax.Select2(False,1) and f.Select2(True,4)
  pat=s.fm.FeatureCircularPattern4(28,tau,False,'',True,True,False)
  assert pat;pat.Name='散热肋圆周二十八等分'
  s.doc.ClearSelection2(True)
  for y in (54,194):
   s.start(0);s.poly([(-137,-132),(137,-132),(140,-129),(140,-119),(137,-116),(77,-116),(61,-95),(-61,-95),(-77,-116),(-137,-116),(-140,-119),(-140,-129)])
   s.extrude('B3机脚厚16轴向'+str(y),-y+16,-y-16)
   s.start(1);s.circle(-108,y,6);s.circle(108,y,6);s.extrude('两地脚通孔'+str(y),-135,-107,True)
  s.start(0);s.poly([(-48,104),(48,104),(48,142),(59,142),(59,172),(54,177),(-54,177),(-59,172),(-59,142),(-48,142)])
  s.extrude('顶部接线盒基座',-50,-172)
  s.start(0);s.poly([(-60,177),(60,177),(60,180),(57,183),(-57,183),(-60,180)])
  s.extrude('接线盒盖',-48,-174)
 def stand(s):
  s.start(1);s.rect(100,14,645,236);s.extrude('滑座上板厚16',212,228)
  s.start(1)
  for x in (134,350):
   for y in (54,194):
    assert s.sm.CreateSketchSlot(0,0,.012,x*.001,y*.001,0.,(x+105)*.001,y*.001,0.,x*.001,y*.001+.006,0.,1,False)
  s.extrude('水平张紧槽4处宽12总长117',231,210,True)
  for nm,k in [('前',18),('后',220)]:
   s.start(0);s.poly([(104,212),(104,194),(486,150),(505,105),(525,70),(525,-155),(632,-155),(632,212)])
   s.extrude(nm+'支撑立板厚12',-k,-k-12)
  s.start(0);s.rect(594,-75,606,212);s.extrude('两立板间连接腹板厚12',-30,-220)
  for nm,k in [('前',-14),('后',169)]:
   s.start(1);s.rect(493,k,676,k+83);s.extrude(nm+'支脚厚20',-155,-175)
  s.start(1)
  for u in [509,658]:
   for v in [42,192]:s.circle(u,v,9)
  s.extrude('支架地脚通孔4处直径18',-180,-151,True)
 def fast(s,i):
  def hex(s):s.poly([(16/sqrt(3)*cos(j*pi/3),16/sqrt(3)*sin(j*pi/3)) for j in range(6)])
  if i==8:
   s.start(1);hex(s);s.extrude('六角头对边16',0,6.4)
   s.start(1);s.circle(0,0,5);s.extrude('M10公称螺杆长50',0,-50)
  elif i==9:
   s.start(1);s.circle(0,0,12);s.circle(0,0,5.5);s.extrude('滑槽用宽压垫24',0,2)
  else:
   s.start(1);hex(s);s.circle(0,0,5);s.extrude('六角螺母M10厚8',0,8)


 def half(s):
  s.turn([(29,0),(49,0),(50,1),(50,67),(96.5,67),(97.5,68),(97.5,111),(96.5,112),(28.5,112),(27.5,111),(27.5,1.5)],'联轴器钢毂Y55长112法兰厚45')
  s.start(0);s.rect(-8,16,8,31.8);s.extrude('通键槽16',2,-116,True)
  s.start(0)
  for j in range(8):s.circle(76*cos(j*pi/4),76*sin(j*pi/4),12.5)
  s.extrude('弹性销说明性孔系',-64,-114,True)
  for k,d,p,r in [('攻丝底孔',16,67,2.5),('螺纹公称包络',13,67,3.)]:
   s.start(0)
   for j in range(4):s.circle(76*cos(j*pi/2+pi/8),76*sin(j*pi/2+pi/8),r)
   s.extrude('挡板四处M6'+k,-65,-p-d,True)
  s.start(1);s.circle(0,32,4.);s.extrude('压键螺孔M8',53,29,True)
 def lock(s):
  s.start(1);s.circle(0,0,4.);s.extrude('平端紧定螺钉M8长20',0,20)
  s.start(1);s.poly([(4/sqrt(3)*cos(j*pi/3),4/sqrt(3)*sin(j*pi/3))for j in range(6)])
  s.extrude('内六角4',21,15,True)
 def nylon(s):
  s.turn([(0,0),(11.9,0),(12.4,.5),(12.4,91.5),(11.9,92),(0,92)],'弹性柱销占位24_8')
 def stopplate(s):
  s.start(0);s.circle(0,0,97.5);s.circle(0,0,56)
  for j in range(4):s.circle(76*cos(j*pi/2+pi/8),76*sin(j*pi/2+pi/8),3.4)
  s.extrude('柱销挡板及4处光孔',0,-4)
 def stopbolt(s):
  s.turn([(0,-6),(4.7,-6),(5,-5.7),(5,0),(3,0),(3,13.5),(2.5,14),(0,14)],'挡板螺钉M6长14')
  s.start(0);s.poly([(5/sqrt(3)*cos(j*pi/3),5/sqrt(3)*sin(j*pi/3))for j in range(6)])
  s.extrude('内六角5',7,2.4,True)
 def drum(s):
  s.turn([(0,371),(26.5,371),(27.5,372),(27.5,481),(32.5,481),(32.5,603),(45,603),(45,1037),(32.5,1037),(32.5,1149),(31.5,1150),(0,1150)],'滚筒轴及两外部支承接口')
  s.start(1);assert s.sm.CreateSketchSlot(0,0,.016,0.,.3839,0.,0.,.4681,0.,.008,.426,0.,1,False)
  s.extrude('滚筒轴键槽16',36,21.5,True)
  for m in (620,1005):
   s.start(0);s.circle(0,0,146);s.circle(0,0,45)
   s.extrude('焊接端板'+str(m),-m,-m-15)
  s.start(0);s.circle(0,0,150);s.circle(0,0,146)
  s.extrude('外径300筒长400示意',-620,-1020)
 def drumkey(s):
  s.start(1);assert s.sm.CreateSketchSlot(0,0,.016,0.,.384,0.,0.,.468,0.,.008,.426,0.,1,False)
  s.extrude('滚筒轴平键16x10x100',21.5,31.5)


def create_ext(sw,i,kind=518):
 say('*********',i,PATH[i])
 file=fil(i)
 if file.exists():return
 d=new(sw,1)
 try:
  b=Builder(d)
  if i>=11:[b.half,b.lock,b.nylon,b.stopplate,b.stopbolt,b.drum,b.drumkey,b.shaft][i-11]()
  elif i==7:b.stand()
  elif i>7:b.fast(i)
  elif i<2:b.pulley(i)
  else:[b.key,b.plate,b.screw,b.belt,b.motor][i-2]()
  vol=measure(d)
  org=originpt(d);rec=[]
  for nm,k,f in feats(d):
   if k!='ProfileFeature':continue
   r=complete(d,f,org,kind);rec.append(r)
  assert d.ForceRebuild3(False)
  end=measure(d)
  if abs(end-vol)>.01 or any(x['final'][0]!=3 or x['shift_mm']>1e-5 or any(x['issues']) for x in rec):raise ValueError('约束状态或尺寸偏移')
  pa=partdoc(d)
  mat=['45钢']*5+['NBR','HT200','Q235','45钢','45钢','45钢','45钢','45钢','PA66','Q235','45钢','Q235','45钢','45钢']
  c=['8197AF','466B85','F3BC4E','BFC7D2','76879A','212B36','547785','607181','B9C2CE','E7CD87','96ACBD','718696','445466','E5DBC8','B6CAD1','465A73','8196A6','EDD285','A0AAB7'][i]
  pa._FlagAsMethod('SetMaterialPropertyName2');pa.SetMaterialPropertyName2('',str(db),mat[i])
  d.MaterialPropertyValues=dbl([j/255 for j in bytes.fromhex(c)]+[.5,.73,.48,.28,0.,0.])
  pm=d.Extension.CustomPropertyManager('')
  for k,v in [('材料牌号',mat[i]),('图号',PATH[i]),('来源','题目1 数据1 带式运输机 T101-R02'),('说明',['A型三槽 38°  正火','A型三槽 38°  正火','A型普通平键','调质','8.8级，外螺纹公称包络','安装包络，截面留隙，采购三根配组带，密度按胶料近似','仅安装接口与外形示意，不用于电机质量核算','一体焊接件，支撑板与连接腹板连续焊接，焊后加工安装面','8.8级','200 HV','8级','LX4 采购外廓与键槽，内部销孔表示装配原理','8级，压紧平键','示意材料及孔系，供方配套','销孔及挡板按供方成套采购','8.8级','直径300，工作机安装界面，筒长400为示意，支承由工作机配套','A型普通平键','轴端M10由电机供方按协议加工，接口模型不含内部转子'][i])]:pm.Add3(k,30,v,2)
  assert d.ForceRebuild3(False)
  mp=prop(d.Extension,'CreateMassProperty');say('material',mat[i],mp.Density,mp.Mass)
  assert abs(mp.Density-dens[mat[i]])<.01
  d.ClearSelection2(True);view(d,7)
  save(d,file)
  save(d,dir/'gearcheck'/f'g{200+i}.step')
  (EXT/(str(i)+'.json')).write_text(json.dumps(dict(name=file.name,volume=end,mass=mp.Mass,sketch=rec),ensure_ascii=False,indent=1),encoding='utf8')
 finally:close(sw,d)
