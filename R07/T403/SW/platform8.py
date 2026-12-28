from math import *
from pathlib import Path
case=Path(__file__).resolve().parent.name[-3:]
co=case.startswith('4')
T='T'+case
axes=(0,120,0)if co else(0,0,140)
pos=(0,0,0)
Id=[1.,0.,0.,0.,1.,0.,0.,0.,1.]
Hori=[0.,0.,-1.,0.,1.,0.,1.,0.,0.]
invH=[0.,0.,1.,0.,1.,0.,-1.,0.,0.]
Ax=120 if co else 140
L=304 if co else 308
Z= (23,72,23,72) if co else (19,51,22,69)
I1,I2=Z[0]/Z[1],Z[2]/Z[3]
# 每个轴的坐标均沿 -Z 正向，以前端支承中心为原点，正交输入轴的局部 s 从锥顶朝向电机。
if co:
 GEAR={0:(0,60,23,2.5,53,237.5/240,1,0),1:(120,208,23,2.5,91,237.5/240,-1,0),
       3:(120,60,72,2.5,48,237.5/240,-1,27.5),4:(0,208,72,2.5,86,237.5/240,1,35)}
 gs=23*240/95+5
 SHAFTS={0:[(-120,-40,35),(-40,9,40),(9,33.5,48),(33.5,86.5,gs),(86.5,101,48),(101,119,40)],
         1:[(-13.5,37,50),(37,84,55),(84,94,62),(94,162.5,50),(162.5,253.5,gs),(253.5,280.5,50),(280.5,290.5,60),(290.5,317.5,50)],
         2:[(132,154,60),(154,165,80),(165,250,70),(250,484,60)]}
 # 两端轴伸圆头键，轮座方头键。槽长比键长大0.2。
 KEYS={5:(0,-80,10,8,70,12.5,True),6:(120,60.5,16,10,45,21.5,False),
       7:(0,208,20,12,80,27.5,False),8:(0,414,18,11,125,23.,True)}
 HUB={3:(8,31.8),4:(10,39.9)}
 WEB={3:(120.,36.,84.,42.,75.,16.,9.),4:(0.,165.,251.,51.,75.,31.,6.5)}
 RINGS={9:(120,13.5,36,32,25),10:(0,251,293,39,30),11:(0,315,344,35,30),
       12:(0,20.8,23,41.5,24),13:(0,92.5,95,41.5,24),14:(120,20.8,23,56.5,32),15:(120,281,283.2,56.5,30),
       16:(0,159,161.5,56.5,40),17:(0,281,283.2,56.5,39)}
 BEARINGS={19:(0,40,80,18,6208),43:(120,50,110,27,6310),67:(0,60,110,22,6212)}
 centers=((0,110),(0,304),(143,304))
else:
 GEAR={1:(0,73,22,3,75,.975,-1,0),4:(140,73,69,3,70,.975,1,32.5)}
 gs=22*280/91+6
 SHAFTS={1:[(-12.5,12.5,45),(12.5,35.5,54),(35.5,110.5,gs),(110.5,215,50),(215,225,56),(225,272,50),(272,320.5,45)],
         2:[(-15.5,39,60),(39,108,65),(108,118,76),(118,277,65),(277,292.5,72),(292.5,364,60),(364,449,55)]}
 KEYS={5:(0,297,10,8,70,12.5,True),6:(0,248.5,14,9,45,19.5,False),7:(140,73,18,11,63,25.5,False),8:(140,406.5,16,10,70,21.5,True)}
 HUB={3:(7,28.8),4:(9,36.9)}
 WEB={4:(140.,38.,108.,52.,87.,25.,10.)}
 RINGS={9:(0,143.5,208.5,25,20),10:(0,273,295.5,28,22.5),11:(140,15.5,38,36,30),
        12:(0,231.5,257,25,20),
        13:(0,112,115,47.5,25),14:(0,24.8,27.4,51.5,27),15:(0,280.6,283.2,51.5,28),
        16:(140,24.8,27.4,66.5,36),17:(140,280.6,283.2,66.5,36)}
 BEARINGS={19:(0,40,90,23,6308),43:(0,45,100,25,6309),67:(140,60,130,31,6312)}
 centers=((220,132),(0,308),(0,308))
PHASE= {3:pi/72.} if co else {}
SLOTS={j:[(y,w,L+.2,z,rr) for k in ids for x,y,w,h,L,z,rr in [KEYS[k]]]for j,ids in enumerate(([5],[6],[7,8]))}
SHAFT_X=axes+(axes[1],axes[2])
ROOTS={k:tuple(range(1,len(ls)))for k,ls in SHAFTS.items()}
def blank_data(i):
 if i<3:return SHAFTS[i]
 x,y,n,m,b,c,h,r=GEAR[i]
 return [(y-b/2,y+b/2,n*m/c+2*m)]
def tooth_cham(i,j):
 return i==1 and j==(4 if co else 2)
# 基础件。
glist=['输入齿轮轴23','中间齿轮轴23','输出轴','高速斜齿轮72','低速斜齿轮72'] if co else ['输入直齿锥齿轮轴19','中间齿轮轴22','输出轴','直齿锥齿轮51','低速斜齿轮69']
glist+=['输入轴平键','高速轮平键','低速轮平键','输出平键']
glist+=['中间轴隔套','低速轮压套','密封隔套'] if co else ['输入轴定距套','锥齿轮压套','低速轮压套','密封隔套']
glist+=[nm+'封油盘' for nm in (['高速前','高速后','中间前','中间后','低速前','低速后'] if co else ['输入','中间前','中间后','低速前','低速后'])]
Rig={0:[5,12,13,19,31],1:[3,6,9,14,15,43,55],2:[4,7,8,10,11,16,17,67,79]} if co else {0:[5,9,12,13,19,31],1:[3,6,10,14,15,43,55],2:[4,7,8,11,16,17,67,79]}
def mm(p):return [p[0]/1000,p[1]/1000,-p[2]/1000]
def cmark(j):return not co and (j in [0]+Rig[0] or 19<=j<43)
meta=[];mats={};rots={};groups8={};commands={}
def rot(j):return rots[j]
def add(j,n,m='45钢',color='9FAFBA',p=(0.,0.,0.),R=None,g='',cmd=None):
 assert len(meta)==j,(j,len(meta))
 if R is None:R=Id
 x,h,s=p
 if cmark(j):R=Hori;p=(-s,h,227+x)
 rots[j]=R;meta.append([n,color,0,mm(p)]);mats[j]=m
 if g:groups8.setdefault(g,[]).append(j)
 if cmd:commands[j]=cmd
for i,n in enumerate(glist):
 add(i,n,('20CrMnTi'if i!=2 else '40Cr') if i<5 else ('Q235' if i>=(12 if co else 13) else '45钢'),
 '8799AA' if i<3 else 'C09A61' if i<5 else 'A6603A' if i<9 else 'BEC8D1' if i<12 else '465968')
add(18,'箱体呼吸座','黄铜','BA8A4B',g='上箱')
for j,(k,(x,di,do,width,code))in enumerate(BEARINGS.items()):
 r=(di+do)/4
 for q,center in enumerate(centers[j]):
  a=k+12*q
  for t in range(12):
   al=2*pi*(t-2)/10
   p=(r*(cos(al)-1) if t>=2 else 0,r*sin(al)if t>=2 else 0,center)
   add(a+t,str(code)+('内圈'if t==0 else '外圈' if t==1 else '滚珠'),'GCr15','BFCBD1',p,g=(str(code)+('前'if q==0 else'后')+'支承')if t else '')
def material(i):return mats[i]
def fn(i):
 k=meta[i][0];j=next(n for n,r in enumerate(meta)if r[0]==k)
 return T+'_%02d_'%(j+1)+k


# 接口与分组。目前第91号以后为箱体与附件。
hR=128 if co else 136
hs=20 if co else 24
oil=87.82236842105263 if co else 94.39643609269179
floorD=150 if co else 155
qplate=Ax+hR;front=-26;back=L+26
cx=Ax/2;cs=L/2
win=(cx,cs)
vent=(cx,cs+102)
yL,yR=-hR-15,qplate+15
screwS=[(cx+a,cs+b) for a in [-40,0,40]for b in [-61,61]]
for j in range(6):
 x,y=screwS[j]
 add(91+j,'检查盖螺钉M6x16',p=(x,hR+15,y),g='上箱',cmd=['bolt',6,16])
add(97,'下箱座','HT200','276A74',g='下箱')
add(98,'上箱盖','HT200','377E86',g='上箱')
add(99,'检查盖','Q235','98B9B8',g='上箱',cmd=['hatch'])
add(100,'通气塞','黄铜','C29550',g='上箱',cmd=['breath'])
add(101,'磁性放油塞','45钢','969EA8',g='下箱',cmd=['drain'])
add(102,'油标座','黄铜','C29550',g='下箱',cmd=['eye'])
add(103,'油窗','玻璃','89AAB5',g='下箱',cmd=['glass'])
def newentry(*a,**kw):
 j=len(meta);add(j,*a,**kw);return j
JX=[-79.,52.5,201.]if co else [-86.,62.5,232.]
HH=80 if co else 90
JOINT=[(x,s,HH) for s in (-8,L+8) for x in JX]+[(x,s,16)for x in (yL,yR)for s in (82,L-82) if co or x>0 or s==82]
if co:
 JOINT.remove((52.5,L+8,HH))
 JOINT.insert(5,(yL,168,16))
if not co:JOINT.extend([(-195,147,70),(-195,307,70)])
PINS=[(yL,120),(yR,L-120)]
JACK=[(yL,47),(yR,L-47)]
FEET=[(x,s) for x in (-hR-55,qplate+55)for s in (14,L-14)]
ears=[(-68,cs),(Ax+68,cs)]
for x,s,h in JOINT:
 length=h*2+20 if h!=16 else 55
 newentry('合箱螺栓M12x'+str(length),p=(x,h+2.5,s),g='紧固',cmd=['bolt',12,length])
 for side in [1,-1]:
  newentry('平垫圈12',p=(x,h if side>0 else -h-2.5,s),g='紧固',cmd=['washer'])
 newentry('六角螺母M12',p=(x,-h-12.5,s),g='紧固',cmd=['nut'])
for x,s in PINS:newentry('定位销8x36',p=(x,0,s),g='下箱',cmd=['pin'])
newentry('放油口铜垫16','T2','BD885E',g='下箱',cmd=['oilwasher'])
newentry('油标铜垫24','T2','BD885E',g='下箱',cmd=['eyewasher'])
# 每项为中心、端面、止口半径、座凸台半径、螺钉分布半径、轴承外端面、透盖半径、朝外方向和法兰半径
CAPS=[(0,front,40,55,0,-9,20,-1,42),(120,front,55,68,0,-13.5,0,-1,57),(120,back,55,68,0,317.5,0,1,57),(0,back,55,68,0,315,35,1,57)] if co else [
 (0,front,50,65,56,-12.5,0,-1,61),(140,front,65,80,71,-15.5,0,-1,76),
 (0,back,50,65,56,320.5,0,1,61),(140,back,65,80,71,323.5,30,1,76),(0,242,45,62,51,231.5,25,1,56)]
for j,(x,s,r,rs,pc,end,seal,sg,rim)in enumerate(CAPS):
 dr='透盖'if seal else '闷盖'
 tag=(['输入','中间前','中间后','输出'] if co else ['中间前','低速前','中间后','输出','输入'])[j]
 Xc=j==4
 anchor=(0,0,227)if Xc else(x,0,0)
 rotC=Hori if Xc else Id
 newentry(tag+dr,p=anchor,R=rotC,g='端盖',cmd=['cap',j])
 if seal:newentry(tag+'双唇油封','NBR','384958',p=anchor,R=rotC,g='端盖',cmd=['seal',j])
 if not co:
  for k in range(6):
   al=pi/6+k*pi/3
   u=pc*cos(al);v=pc*sin(al)
   p=(x+u,v,s+10*sg)if not Xc else (-s-10,v,227+u)
   # 局部+Y为头部外法线，平行轴两面映射到正负Z，输入盖映射到负X。
   rot1=[1.,0.,0.,0.,0.,float(-sg),0.,float(sg),0.] if not Xc else[0.,1.,0.,-1.,0.,0.,0.,0.,1.]
   newentry('端盖螺钉M6x22',p=p,R=rot1,g='端盖上排'if v>0 else'端盖',cmd=['bolt',6,22])
midbolts=[(x,s)for x in (-68,68) for s in (108,145)]
if co:
 newentry('中支座下体','45钢','648892',g='下箱',cmd=['carrier',-1])
 newentry('中支座压盖','45钢','648892',g='压盖',cmd=['carrier',1])
 for x,s in midbolts:newentry('中支座螺栓M12x160',p=(x,66,s),g='压盖',cmd=['bolt',12,160])
else:
 # 输出轴左端固定内圈的止推板藏在闷盖内，A端尺寸留量0.5。
 for k,typ in enumerate(['轴端挡板','挡板沉头螺钉M10']):
  idx=newentry(typ,g='',cmd=['keeper',k])
  Rig[2].append(idx)
