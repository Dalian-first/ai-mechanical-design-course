"""按实际两齿轮外包络和轴承布置确定的上下铸铁半箱。尺寸mm。"""
from platform8 import *
from tool8 import Tools
from common import *
from roof import fillet,body
from math import *
def axes8(d):
 for j,x in enumerate(axes):
  if co and j==2:continue
  cross=not co and j==0
  pn,k,v=(0,264,.227)if cross else(2,8,x*.001)
  if v:
   plane(d,pn)
   assert d.FeatureManager.InsertRefPlane(k,v,0,0.,0,0.)
   ap=feats(d)[-1][-1];ap.Name='支承纵向基准面'+str(j+1)
   d.ClearSelection2(True);ap.Select2(False,0);prop(d,'BlankRefGeom')
  else:ap=[f for _,k,f in feats(d)if k=='RefPlane'][pn]
  plane(d,1);ap.Select2(True,0)
  assert d.InsertAxis2(True)
  ax=feats(d)[-1][-1];ax.Name='支承轴'+str(j+1)
  d.ClearSelection2(True);ax.Select2(False,0);prop(d,'BlankRefGeom');d.ClearSelection2(True)
def build(sw,d,up):
 q=Tools(d);g=1 if up else -1;draft=radians(1);tg=tan(draft);wall=hs-13
 def fil(n,r,*ps,req=False):return fillet(d,n,r,list(ps),.2,req)
 def arch(r,subtract):
  # B同高两轮以等半径拱顶衔接。C锥轮外包络与圆柱轮高度差不足6，顶部留平面加工检查孔。
  l=(-r,0);t=(0,r);u=(Ax,r);v=(Ax+r,0)
  q.arc(l,(0,0),t,-1);q.line(t,u);q.arc(u,(Ax,0),v,-1)
  pts=[v,(Ax+r+15,0),(Ax+r+15,r+30),(-r-15,r+30),(-r-15,0),l] if subtract else [v,(Ax+r,-5),(-r,-5),l]
  for a,b in zip(pts,pts[1:]):q.line(a,b)
 if up:
  q.box('分型面至顶部拔模1度',1,0,hR+12,-hR-8,wall,qplate+8,L-wall,draft=draft)
  q.op('双轮包络相切圆弧顶R'+str(hR),0,-36,L+36,lambda:arch(hR,True),True)
  fil('拱肩铸造圆角',15,(cx,hR,wall+hR*tg),(cx,hR,L-wall-hR*tg),req=True)
  q.box('检查孔上凸缘_铸角10',1,hR-2,hR+9,cx-51,cs-72,cx+51,cs+72,10,draft=draft)
  fil('检查凸缘过渡',3,(cx,hR,cs-72+2*tg))
  fil('检查凸缘倒圆',1.2,(cx,hR+9,cs-72+11*tg))
  q.cyl('通气口凸台',1,hR-2,hR+8,*vent,25.5,draft=draft)
  fil('通气座根部',2.4,(cx+25.5-2*tg,hR,cs+102))
  fil('通气座外棱',1.2,(cx+25.5-10*tg,hR+8,cs+102))
 else:
  q.box('下箱壁_起模1度_铸角18',1,0,-164,-hR,wall,qplate,L-wall,18,draft=draft)
  q.box('安装足中心高175',1,-floorD,-175,-hR-84,-36,qplate+84,L+36,25)
  fil('底板外缘铸造圆角',4,(cx,-floorD,-36),req=True)
  fil('底板与箱壁根部',6,(cx,-floorD,wall+floorD*tg))
  q.box('地脚中段减小加工面3',1,-180,-172,-hR-17,-42,qplate+17,L+42,12,True)
  q.op('底板腰形侧凹R24',1,-178,-144,lambda:[q.rect(-hR-16,a,qplate+16,a+57,24)for a in (-73,L+16)],True)
  fil('收腰处倒圆',3,(cx,-floorD,-16),(cx,-floorD,L+16))
 q.box('合箱凸缘厚16圆角14',1,0,16*g,yL-15,front,yR+15,back,14)
 fil('合箱外棱',2,(cx,16*g,front))
 # 圆锥级箱体的上盖采用 R4，下座按轴承座空间采用 R2.6。
 fil('法兰接箱壁铸角',4 if up else 2.6,(cx,16*g,wall+16*tg),req=True)
 if up:
  def ears2():
   for x,s in ears:
    h=hR+7;r=19;d0=hR-52
    q.line((x-r-1,d0),(x+r+1,d0));q.line((x+r+1,d0),(x+r,h))
    q.arc((x+r,h),(x,h),(x-r,h),1);q.line((x-r,h),(x-r-1,d0))
  q.op('仅吊上盖_双吊耳',0,cs-9,cs+9,ears2)
  fil('吊耳外弧倒圆',2,*[(x,hR+26,cs-9) for x,s in ears])
  hh=sqrt(hR*hR-68**2)
  fil('吊耳根部过渡',3,*[(x,hh,cs-9)for x,s in ears])
  q.op('上盖吊孔20',0,cs-10,cs+10,lambda:[q.circ(x,hR+7,10)for x,s in ears],True)
 else:
  for a in (54,L-54):
   def lugs():
    for x,sgn in ((-hR-12,-1),(qplate+12,1)):
     t=x-sgn*23
     q.arc((x,-47+14),(x,-47),(x,-47-14),-sgn)
     q.line((x,-61),(t,-61));q.line((t,-61),(t,-33));q.line((t,-33),(x,-33))
   q.op('箱座支耳'+str(a),0,a-7,a+7,lugs)
   fil('支耳轮缘'+str(a),2,*[(x,-47,ss) for x in (-hR-26,qplate+26) for ss in (a-7,a+7)])
   fil('支耳根部'+str(a),2.5,*[(x,-33,a)for x in (-hR+33*tg,qplate-33*tg)])
   q.op('支耳孔16位置'+str(a),0,a-8,a+8,lambda:[q.circ(x,-47,8) for x in (-hR-12,qplate+12)],True)
 # 轴座与箱壳为同一铸件。近轴承紧固台与肋在取芯前加入。
 for j,(x,s,r,rs,pc,end,se,sg,rim)in enumerate(CAPS[:4]):
  q.op('轴承座凸台'+str(j+1),0,s,s-sg*56,lambda:q.semi(x,rs,g))
  if up:
   hh=hR-17
   def web():
    a,b=s-6*sg,s-43*sg
    q.poly([(a,rs-10),(a,rs+5),(b,hh),(b-4*sg,hh),(b-4*sg,rs-10)])
   q.op('三角形加强筋'+str(j+1),2,x-5.5,x+5.5,web)
   fil('上座筋根'+str(j+1),3.,*[(x+dx,sqrt(rs**2-5.5**2),s-22*sg)for dx in (-5.5,5.5)])
   xt=wall+(rs+10)*tg
   fil('上座筋接壁'+str(j+1),2.5,*[(x+dx,rs+10,xt if sg<0 else L-xt)for dx in(-5.5,5.5)])
  else:
   q.box('下座支承肋'+str(j+1),1,0,-floorD-2,x-5,min(s-13*sg,s-54*sg),x+5,max(s-13*sg,s-54*sg),3,draft=.5*draft)
   fil('下座筋根'+str(j+1),3.,(x,-floorD,s-sg*(13+floorD*tan(.5*draft))))
 q.op('六处轴旁承压台' if up else '轴旁承压台',1,0,g*HH,lambda:[q.rect(x-15,s-16,x+15,s+16,14)for x,s,h in JOINT if h==HH],draft=.5*draft)
 fil('承压台外缘',1.5,*[(x,g*HH,s+(-1 if s<0 else 1)*(16-HH*tan(draft*.5))) for x,s,h in JOINT if h==HH])
 if not co:
  q.box('锥齿轮输入座剖分凸缘',1,0,16*g,-242,129,-115,325,13)
  q.op('横向轴座毛坯',2,-242,-107,lambda:q.semi(227,62,g))
  q.op('锥轮支座两侧螺栓台',1,0,70*g,lambda:[q.rect(x-30,s-20,x+30,s+20,14) for x,s,h in JOINT if h==70],draft=.5*draft)
  fil('锥轮承压台圆角',1.5,*[(x-30+70*tan(draft*.5),g*70,s)for x,s,h in JOINT if h==70])
 if up:
  for s in [hs,L-hs]:
   q.op('分芯拱顶内腔'+str(s),0,cs,s,lambda:arch(hR-13,False),True,.75*draft)
  h1=hR-13-(cs-hs)*tan(draft*.75)
  fil('内腔顶角',6,(cx,h1,hs),(cx,h1,L-hs))
 else:
  q.box('砂芯内腔_铸角8',1,1,-floorD,-hR+13,hs,qplate-13,L-hs,8,True)
  fil('油池底圆角',6,(cx,-floorD,hs))
 if not co:
  # 输入端B支承内肩在 x=-116，向内止肩厚4.5，不能被砂芯截短
  q.op('横向轴座内肩',2,-169,-116,lambda:q.semi(227,62,g))
 if not up and co:
  q.box('可拆中座承台顶面',1,-66,-152,-81,96,81,158,6,draft=-draft)
  fil('中座承台根部',4,(0,-150,96-84*tg))
  for r,h,n in [(5.1,100,'底孔34'),(6,96,'M12深30')]:
   q.op('支座固定'+n,1,-65,-h,lambda:[q.circ(x,s,r)for x,s in midbolts],True)

 # 剖分轴承座。B采用嵌入盖，C采用凸缘螺钉盖。
 for j,(x,s,r,rs,pc,end,se,sg,rim)in enumerate(CAPS):
  direction=2 if j==4 else 0
  loc=227 if j==4 else x
  def hole(n,a,b,r0):
   aa,bb=(-a,-b)if j==4 else (a,b)
   q.cyl(n+'_'+str(j),direction,aa,bb,loc,0,r0,cut=True)
  if j==4:
   hole('输入止肩通孔',243,109,39)
   hole('输入外端固定座孔',243,208.5,45)
   hole('输入内端游动孔',120,144,45)
  elif j in [0,1]:
   hole('前肩贯通',front-1,hs+4,r-(5 if co or j==0 else 7))
   hole('前端定位孔',front-1,-end,r)
  else:hole('后端游动孔',back+1,L-hs-4,r)
  if co:hole('嵌盖环槽宽5点2',s-2.9*sg,s-8.1*sg,rim)
  else:
   for r0,v,n in [(2.5,16,'端盖底孔深16'),(3.,14,'端盖螺纹M6深14')]:
    aa,bb=s+sg,s-sg*v
    if j==4:aa,bb=-aa,-bb
    q.op(n+'_'+str(j),direction,aa,bb,lambda:[q.circ(loc+pc*cos(pi/6+k*pi/3),g*pc*sin(pi/6+k*pi/3),r0)for k in range(3)],True)
 q.op('剖分法兰合箱孔13点5',1,-g,100*g,lambda:[q.circ(x,s,6.75)for x,s,h in JOINT],True)
 q.op('锥销合铰1比50',1,17,-17,lambda:[q.circ(x,s,4.35) for x,s in PINS],True,atan(.01))
 if up:
  q.op('顶盖启盖螺纹M10',1,-1,20,lambda:[q.circ(x,s,5)for x,s in JACK],True)
  q.cyl('呼吸口底孔33',1,hR+9,hR-24,*vent,16.5,cut=True)
  q.cyl('通气螺孔M36深15',1,hR+9,hR-7,*vent,18,cut=True)
  q.box('顶部视孔68乘100圆角7',1,hR+10,hR-30,cx-34,cs-50,cx+34,cs+50,7,True)
  q.op('视孔盖底孔5深14',1,hR+10,hR-5,lambda:[q.circ(x,s,2.5)for x,s in screwS],True)
  q.op('视孔盖螺纹M6深12',1,hR+10,hR-3,lambda:[q.circ(x,s,3)for x,s in screwS],True)
 else:
  q.op('四处地脚通孔22',1,-180,-140,lambda:[q.circ(x,s,11)for x,s in FEET],True)
  q.box('放油套筒空间',1,-floorD+7,-floorD-15,qplate+4,cs-23,qplate+95,cs+23,4,True)
  q.cyl('放油螺塞座',2,qplate-6,qplate+12,cs,7-floorD,16)
  q.cyl('油窗座',2,qplate-6,qplate+12,cs,-oil,20)
  q.cyl('放油通孔',2,qplate+13,qplate-21,cs,7-floorD,7.25,cut=True)
  q.cyl('放油M16螺纹深16',2,qplate+13,qplate-4,cs,7-floorD,8,cut=True)
  q.cyl('油窗通孔',2,qplate+13,qplate-21,cs,-oil,11.25,cut=True)
  q.cyl('油窗M24螺纹深14',2,qplate+13,qplate-2,cs,-oil,12,cut=True)
  axes8(d)
 body(d)
