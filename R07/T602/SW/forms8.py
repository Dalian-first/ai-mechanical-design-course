from common import *
from tool8 import Tools
from layoutW import J,t,case
import drive
from math import *
def machineaxis(q):
 # reference axis parallel to -Z through X0 Y0
 d=q.d
 f=[f for nm,k,f in feats(d) if k=='RefPlane'][2]
 plane(d,1);f.Select2(True,0)
 assert d.InsertAxis2(True);ax=feats(d)[-1][-1];ax.Name='轮心轴线'
 d.ClearSelection2(True);ax.Select2(False,0);prop(d,'BlankRefGeom');d.ClearSelection2(True)
 return ax
def slot(q,b,L,z,cy,roundend,cut,height=0):
 def draw():
  if not roundend:q.rect(-b/2,cy-L/2,b/2,cy+L/2)
  else:
   q.sm._FlagAsMethod('CreateSketchSlot')
   a=cy-(L-b)/2;c=cy+(L-b)/2
   assert q.sm.CreateSketchSlot(0,0,b*.001,0.,a*.001,0.,0.,c*.001,0.,b*.0005,cy*.001,0.,1,False)
 q.op(('键槽'if cut else'平键')+str(b)+('圆头' if roundend else'平头'),1,z+20 if cut else z,z if cut else z+height,draw,cut)
def void(q,w,h,sa,sb,ri):q.box('轮毂通键槽'+str(w),0,sa-2,sb+2,-w/2,ri-8,w/2,h,cut=True)
def revolve(q,n,p):return q.turn(n,1,0,p)
def half(q,d,L,OD,w,rb,pr,bkey,top,brake):
 r=d/2;h=r+17
 p=[(r+1,0),(h-1,0),(h,1),(h,L-w),(OD-1,L-w),(OD,L-w+1),(OD,L-1),(OD-1,L),(r+1,L),(r,L-1),(r,1)]
 if brake:p=[(r+1,0),(h-1,0),(h,1),(h,41),(84,41),(84,-2),(85,-3),(99,-3),(100,-2),(100,L-1),(99,L),(r+1,L),(r,L-1),(r,1)]
 revolve(q,'制动轮与半联轴器旋转'if brake else'半联轴器圆柱轴孔及法兰',p)
 void(q,bkey,top,0,L,r)
 q.op('弹性柱销端面限位盲孔8处',0,L+1,L-w+3,lambda:[q.circ(rb*cos(pi*k/4),rb*sin(pi*k/4),pr+.1)for k in range(8)],True)
 if not brake:q.cyl('对键紧定M8',1,h+2,top-1,0,min(24,(L-w)/2),4,cut=True)
def motorend(q):
 revolve(q,'电机轴伸38长80',[(0,-80),(18,-80),(19,-79),(19,0),(22,0),(22,110),(21,111),(0,111)])
 slot(q,10,63.2 if t=='4'else 70.2,14,-40,True,True)
 if t=='4':
  for r,L,n in [(4.25,26,'底孔8点5'),(5,22,'有效螺纹M10')]:q.cyl(n,0,-81,-80+L,0,0,r,cut=True)
 machineaxis(q)
def motor(q,mw):
 lt=352 if mw==140 else 391
 p=[(22,9),(59,9),(59,17),(87,17),(103,33),(103,45),(119,45),(119,lt-55),(116,lt-55),(116,lt-46),(127,lt-46),(127,lt+12),(123,lt+18),(95,lt+32),(88,lt+34),(0,lt+34),(0,115),(22,115)]
 revolve(q,'B3机座端盖与风罩接口',p)
 ax=machineaxis(q)
 f=q.op('散热肋单元',0,53,lt-63,lambda:q.poly([(113,-2.5),(128,-2.5),(130,-1),(130,1),(128,2.5),(113,2.5)]))
 assert ax.Select2(False,1) and f.Select2(True,4)
 q.post(q.fm.FeatureCircularPattern4(28,tau,False,'',True,True,False),'散热肋圆周28等分')
 for u in [89,89+mw]:
  q.op('地脚凸台'+str(u),0,u-16,u+16,lambda:q.poly([(-137,-132),(137,-132),(140,-129),(140,-119),(137,-116),(77,-116),(61,-95),(-61,-95),(-77,-116),(-137,-116),(-140,-119),(-140,-129)]))
  q.op('电动机安装孔'+str(u),1,-135,-107,lambda:[q.circ(x,u,6)for x in (-108,108)],True)
 q.op('接线盒座',0,85,207,lambda:q.poly([(-48,104),(48,104),(48,142),(59,142),(59,172),(54,177),(-54,177),(-59,172),(-59,142),(-48,142)]))
 q.op('接线盒盖',0,83,209,lambda:q.poly([(-60,177),(60,177),(60,180),(57,183),(-57,183),(-60,180)]))
def drum(q,D,L,d,kl,ele):
 r=d/2
 p=[(0,-L),(r-1,-L),(r,-L+1),(r,0),(35,0),(35,116),(45,116),(45,599),(35,599),(35,710),(34,711),(0,711)]
 revolve(q,'滚筒轴及外支承接口',p)
 slot(q,18 if d==60 else 16,kl+.2,ele,-L/2,True,True)
 z=D/2
 for u in [143,557]:q.cyl('焊接端盘'+str(u),0,u,u+12,0,0,z-7,42)
 revolve(q,'钢制滚筒工作面直径'+str(D),[(z-8,132),(z-2,132),(z,134),(z,578),(z-2,580),(z-8,580)])
def support(q,r,R,off=0):
 # 包络件，孔径及轴向宽度表示外置支承接口，深度依据总图留位
 q.turn('支承孔及径向包络',1,0,[(r,off-23),(R-2,off-23),(R,off-21),(R,off+21),(R-2,off+23),(r,off+23)])
 q.op('外置支承脚界面',0,off-17,off+17,lambda:q.poly([(-.7*R,-r-5),(.7*R,-r-5),(.85*R,-143),(1.4*R,-143),(1.4*R,-160),(-1.4*R,-160),(-1.4*R,-143),(-.85*R,-143)]))
 q.op('支承脚孔',1,-165,-138,lambda:[q.circ(sg*1.14*R,off,8)for sg in (-1,1)],True)
 if off:machineaxis(q)
def auxshaft(q,Y):
 # Ⅳ轴，齿轮的中面在局部 s=Y
 p=[(0,-110),(26.5,-110),(27.5,-109),(27.5,0),(30,0),(30,Y-48),(36,Y-48),(36,Y-40),(30,Y-40),(30,Y+126),(29,Y+127),(0,Y+127)]
 revolve(q,'开式小轮轴双支承',p)
 slot(q,16,100.2,21.5,-55,True,True)
 slot(q,18,70.2,23,Y,False,True)
def wdrum(q,D,hub):
 r=D/2
 p=[(0,-hub/2-86),(41,-hub/2-86),(42.5,-hub/2-84.5),(42.5,hub/2),(48,hub/2),(48,97),(50,97),(50,536),(37.5,536),(37.5,665),(36.5,666),(0,666)]
 revolve(q,'卷扬轴及传扭轮座',p)
 slot(q,22,hub-9.8,33.5,0,False,True)
 for n in (104,514):q.cyl('绳鼓轮缘挡板'+str(n),0,n,n+14,0,0,r+28,48)
 revolve(q,'绳中心工作直径'+str(D)+'导绳筒接口',[(r-19,117),(r-8,117),(r-8,515),(r-19,515)])
 machineaxis(q)
def traction(q):
 revolve(q,'曳引轴阶梯支承与正向装入',[(0,-344),(39,-344),(40,-343),(40,-242),(45,-242),(45,-60),(40,-60),(40,193),(39,194),(0,194)])
 slot(q,22,110.2,31,0,False,True)
 # 工作链仅给齿数与节距。在缺少滚子规格时保留工作节圆与8个啮合位置
 r=80/(2*sin(pi/8))
 revolve(q,'曳引链轮节距80工作节圆包络',[(37,-288),(66,-288),(66,-272),(r,-272),(r,-239),(66,-239),(66,-223),(37,-223)])
 q.op('牵引齿位八等分示意',0,-274,-237,lambda:[q.circ(r*cos(pi*k/4),r*sin(pi*k/4),14)for k in range(8)],True)
 machineaxis(q)
def brake(q,sg):
 def draw():
  r=101.5;R=119;a=radians(48);b=pi-a
  if sg<0:a+=pi;b+=pi
  u=lambda r,a:(r*cos(a),r*sin(a))
  q.arc(u(r,a),(0,0),u(r,b),1);q.line(u(r,b),u(R,b));q.arc(u(R,b),(0,0),u(R,a),-1);q.line(u(R,a),u(r,a))
 q.op('开闸位置制动瓦示意',0,3,76,draw)

def pulley(q,j):
 R=(177.5,62.5)[j];r=(17.5,19)[j];hub=(34,32)[j];ri=(156,46)[j];web=(16,24)[j]
 a=38;H=R+3;K=R-9
 tz=tan(radians(a/2));b1=5.5+3*tz;b0=5.5-9*tz
 arr=[(r+1,-42),(hub-1,-42),(hub,-41),(hub,-web/2),(ri,-web/2),(ri,-32.5),(H-1,-32.5),(H,-31.5)]
 for y in (-22.5,-7.5,7.5,22.5):arr.extend([(H,y-b1),(K,y-b0),(K,y+b0),(H,y+b1)])
 arr.extend([(H,31.5),(H-1,32.5),(ri,32.5),(ri,web/2),(hub,web/2),(hub,39),(hub-1,40),(r+1,40),(r,39),(r,-41)])
 revolve(q,'四槽A型带轮槽角38度',arr)
 void(q,10,r+3.3,-42,40,r)
 if j==0:q.op('腹板减重孔6处',0,-20,20,lambda:[q.circ(96*cos(k*pi/3),96*sin(k*pi/3),34)for k in range(6)],True)
def loop(q,a,r0,r1,off):
 sn=(r0-r1)/a;cs=sqrt(1-sn**2)
 R=r0+off;r=r1+off
 p=(R*sn,R*cs);f=(R*sn,-R*cs)
 v=(a+r*sn,r*cs);w=(a+r*sn,-r*cs)
 q.arc(p,(0.,0.),f,1);q.line(f,w);q.arc(w,(a,0.),v,1);q.line(v,p)
def belt(q,a):
 top=2.75;bt=-5.25
 q.op('V带外包络',0,-6.26,6.26,lambda:loop(q,a,177.5,62.5,top))
 q.op('V带内包络',0,-8,8,lambda:loop(q,a,177.5,62.5,bt),True)
 for s in (1,-1):
  q.op('带侧斜面'+('内'if s==1 else'外'),0,s*6.26,s*3.62,lambda:loop(q,a,177.5,62.5,2.65),True,atan(7.90/2.64))
def straight(q,j):
 d=J['outer'];m=d['m'];n=d['z'][j];L=d['b'][j];r=m*n/2;ra=r+m;rf=r-1.25*m;alpha=pi/9;rb=r*cos(alpha)
 hub=(135 if case=='802'else 150)if j else 80;ri=42.5 if j else 30;rh=66 if j else 42
 def half(a):
  v=acos(min(1.,rb/a))
  return pi/(2*n)+tan(alpha)-alpha-tan(v)+v-.13/r
 x0=-hub/2;x1=hub/2
 p=[(ri+1,x0),(rh-1,x0),(rh,x0+1),(rh,-L/2)]
 if j:p=[(ri+1,x0),(rh-1,x0),(rh,x0+1),(rh,-13),(rf-25,-13),(rf-25,-L/2)]
 p+=[(ra-1.5,-L/2),(ra,-L/2+1.5),(ra,L/2-1.5),(ra-1.5,L/2)]
 if j:p+=[(rf-25,L/2),(rf-25,13),(rh,13),(rh,x1-1)]
 else:p+=[(rh,L/2),(rh,x1-1)]
 p+=[(rh-1,x1),(ri+1,x1),(ri,x1-1),(ri,x0+1)]
 revolve(q,'直齿轮旋转毛坯与孔口倒角',p)
 void(q,22 if j else 18,47.9 if j else 34.4,x0,x1,ri)
 if j:q.op('腹板减重孔6处',0,-31,31,lambda:[q.circ(119*cos(pi*k/3),119*sin(pi*k/3),29)for k in range(6)],True)
 ax=machineaxis(q)
 def path():
  def pt(r,a):return(r*cos(a),r*sin(a))
  k0=sqrt(max(0,(rf/rb)**2-1));k1=sqrt(((ra+2.)/rb)**2-1)
  rr=[rb*sqrt(1+(k0+(k1-k0)*i/18)**2)for i in range(19)]
  st=2*pi*int(n/7)/n+(pi/n if j and n%2==0 else 0.)
  lo=[pt(v,st+half(v))for v in rr];hi=[pt(v,st+tau/n-half(v))for v in rr]
  for seq in (lo,hi[::-1]):
   assert q.sm.CreateSpline2(dbl([t for p in seq for t in q.pt(p)]),True)
  q.line(lo[-1],hi[-1]);p=pt(rf,st+half(rf));a=pt(rf,st+tau/n-half(rf))
  if rf<rb:q.line(p,lo[0]);q.line(hi[0],a)
  q.arc(p,(0.,0.),a,1)
 cut=q.op('渐开线端面齿槽模数5',0,-L/2-1,L/2+1,path,True)
 assert ax.Select2(False,1)and cut.Select2(True,4)
 q.post(q.fm.FeatureCircularPattern4(n,tau,False,'',True,True,False),'开式直齿圆周阵列'+str(n))
def sprocket(q,j):
 c=J['chain'];n=c['z'][j];r=c['d'][j]/2;rt=c['da'][j]/2;rf=c['df'][j]/2;b=c['pt']/2
 ri=40 if j else 27.5;rh=65 if j else 47;web=rf-22 if j else rf-17
 u=-60 if j else -42.5;v=60 if j else 44.5;tw=6.8
 P=[(ri+1,u),(rh-1,u),(rh,u+1),(rh,-7),(web,-7),(web,-b-tw),(rt-1,-b-tw),(rt,-b-tw+1),(rt,-b+tw-1),(rt-1,-b+tw),(rf-7,-b+tw),(rf-7,b-tw),(rt-1,b-tw),(rt,b-tw+1),(rt,b+tw-1),(rt-1,b+tw),(web,b+tw),(web,7),(rh,7),(rh,v-1),(rh-1,v),(ri+1,v),(ri,v-1),(ri,u+1)]
 revolve(q,'16A双排链轮毛坯排距29点29',P)
 void(q,22 if j else 16,45.4 if j else 31.8,u,v,ri)
 q.cyl('轮毂径向压键孔M8',1,rh+2,(45.4 if j else 31.8)-1,0,43 if j else 31,4,cut=True)
 if j:q.op('轮辐间八孔减重',0,-21,21,lambda:[q.circ(177*cos(pi*k/4),177*sin(pi*k/4),64)for k in range(8)],True)
 else:q.op('小链轮四处工艺孔',0,-10,10,lambda:[q.circ(66*cos(pi*k/2),66*sin(pi*k/2),10)for k in range(4)],True)
 ax=machineaxis(q)
 def path():
  # 以滚子节距作装配齿槽，名义滚子半径7.94。两排同切。非滚刀制造齿形。
  rad=r-rf
  e=rad*cos(.24);s=r-rad*sin(.24);v=rt+2;w=e+(v-s)*tan(.24)
  q.arc((s,e),(r,0),(s,-e),1);q.line((s,-e),(v,-w));q.line((v,-w),(v,w));q.line((v,w),(s,e))
 f=q.op('两排滚子座截面',0,-25,25,path,True)
 assert ax.Select2(False,1)and f.Select2(True,4)
 q.post(q.fm.FeatureCircularPattern4(n,tau,False,'',True,True,False),'滚子座圆周阵列'+str(n))
def chain(q,a):
 # 两外侧链板静态安装包络。两条带之间由位于上跨中心的一个双排销轴截面连接为单实体。
 c=J['chain'];r,R=[v/2 for v in c['d']]
 sn=(r-R)/a;cs=sqrt(1-sn**2);v=(r+R)/2
 for sg in [1,-1]:
  q.op('外链板等效环'+str(sg),0,sg*23,sg*27,lambda:(loop(q,a,r,R,10.),loop(q,a,r,R,-10.)))
  if sg==1:q.cyl('上跨销轴连接示意',0,-26,26,a/2+sn*v,cs*v,4)
def maker(d,cmd):
 q=Tools(d)
 op,*args=cmd
 if op=='lock':
  h,=args
  q.cyl('M8公称螺纹平端',1,0,h,0,0,4)
  q.op('内六角4',1,h+1,h-4,lambda:q.regular(0,0,4/sqrt(3)),True)
 elif op=='key':
  w,h,L,b,cy,roundend=args
  slot(q,w,L,b,cy,roundend,False,h)
 elif op=='pin':
  r,L=args
  revolve(q,'尼龙销接口',[(0,0),(r-.5,0),(r,.5),(r,L-.5),(r-.5,L),(0,L)])
 elif op=='vplate':revolve(q,'带轮挡板',[(5.5,0),(24,0),(24,5),(23,6),(10,6),(5.5,1.5)])
 elif op=='vbolt':
  revolve(q,'带轮M10沉头紧固',[(0,-6),(10,-6),(5,-1),(5,19),(0,19)])
  q.op('六角6',0,-7,-2,lambda:q.regular(0,0,6/sqrt(3)),True)
 elif op=='ring':
  r,R,L=args
  revolve(q,'隔套及孔口倒角',[(r+.8,0),(R,0),(R,L),(r+.8,L),(r,L-.8),(r,.8)])
 elif op=='datum':
  r,off=args;support(q,r,80 if r>40 else 71,off)
 else:globals()[op](q,*args)
