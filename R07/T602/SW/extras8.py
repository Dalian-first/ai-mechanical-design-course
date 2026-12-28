from tool8 import *
from platform8 import *
def build(d,i):
 q=Tools(d)
 method,*z=commands.get(i,['breathbase'] if i==18 else ['err'])
 if method=='bolt':
  dia,length=z
  width,h=[(10,4),(18,7.5)][int(dia==12)]
  q.op('六角对边'+str(width),1,0,h,lambda:q.regular(0,0,width/sqrt(3)))
  q.cyl('M%d公称螺杆长%d'%(dia,length),1,0,-length,0,0,dia/2)
 elif method=='washer':q.cyl('平垫外径24内孔13',1,0,2.5,0,0,12,6.5)
 elif method=='nut':q.op('六角螺母M12对边18',1,0,10,lambda:(q.regular(0,0,18/sqrt(3)),q.circ(0,0,6)))
 elif method=='pin':q.turn('锥销1比50小端8',0,0,[(0,-18),(4,-18),(4.36,18),(0,18)])
 elif method=='hatch':
  q.box('检查盖厚6圆角7',1,hR+9,hR+15,cx-49,cs-70,cx+49,cs+70,7)
  q.op('检查盖通孔6点8',1,hR+16,hR+8,lambda:[q.circ(x,s,3.4) for x,s in screwS],True)
 elif method=='breathbase':
  x,s=vent
  q.cyl('通气座螺纹M36x2',1,hR-6,hR+8,x,s,18,9)
  q.cyl('通气座凸缘',1,hR+8,hR+12,x,s,23,9)
  q.cyl('通气座内孔M22',1,hR+13,hR+1,x,s,11,cut=True)
 elif method=='breath':
  x,s=vent
  q.cyl('通气帽螺杆M22',1,hR+2,hR+12,x,s,11)
  q.op('扳口对边30',1,hR+12,hR+19,lambda:q.regular(x,s,30/sqrt(3)))
  q.cyl('通气管',1,hR+19,hR+34,x,s,8)
  q.cyl('防尘顶盖',1,hR+34,hR+38,x,s,17)
  q.cyl('呼吸直孔',1,hR+1,hR+32,x,s,3,cut=True)
  q.cyl('径向通气',2,x-9,x+9,s,hR+28,2,cut=True)
 elif method in ['drain','eye','glass','oilwasher','eyewasher']:
  x=qplate+12
  if method=='drain':
   y=7-floorD
   q.cyl('放油螺塞M16x1点5',2,x-14,x+1,cs,y,8)
   q.op('放油扳口22',2,x+1,x+9,lambda:q.regular(cs,y,22/sqrt(3)))
  if method=='eye':
   q.cyl('油标座M24x1点5',2,x-12,x+1,cs,-oil,12,9)
   q.op('油标扳口30',2,x+1,x+7,lambda:(q.regular(cs,-oil,30/sqrt(3)),q.circ(cs,-oil,9)))
  if method=='glass':q.cyl('透明油窗18',2,x-4,x+6,cs,-oil,9)
  if method=='oilwasher':q.cyl('放油垫圈',2,x,x+1,cs,7-floorD,11,8.25)
  if method=='eyewasher':q.cyl('油标垫圈',2,x,x+1,cs,-oil,15,12.25)
 elif method=='cap' or method=='seal':
  j,=z
  x,s,r,rs,pc,end,se,sg,rim=CAPS[j]
  ef=end+(0.4*sg if j in (2,3)else 0)
  ri=se+5 if co else {25:36,30:40,0:0}[se]
  wd=8 if co else 10
  if co:
   h=s-sg*8
   if method=='cap':
    q.cyl('嵌入盖端面',0,s,h,0,0,r-.1,ri)
    q.cyl('定位凸环',0,s-sg*3,h,0,0,rim-.1,r-.5)
    q.cyl('外圈止口',0,h,ef,0,0,r-.1,r-4.5)
   else:q.turn('弹性双唇与骨架',1,0,[(se,min(s,h)+.1),(ri,min(s,h)+.1),(ri,max(s,h)-.1),(se,max(s,h)-.1),(se,max(s,h)-.8),(se+1.6,max(s,h)-2),(se+1.6,min(s,h)+2),(se,min(s,h)+.8)])
  else:
   if method=='cap':
    q.cyl('端盖法兰厚10',0,s,s+10*sg,0,0,rim,ri)
    q.cyl('端盖压紧止口',0,s,ef,0,0,r-.1,r-6)
    q.op('圆周均布6孔',0,s-sg,s+11*sg,lambda:[q.circ(pc*cos(pi/6+t*pi/3),pc*sin(pi/6+t*pi/3),3.3)for t in range(6)],True)
   else:
    q.turn('弹性双唇与骨架',1,0,[(se,s+1),(se+2,s+2),(se+2,s+8),(se,s+9),(se,s+9.85),(ri,s+9.85),(ri,s+.15),(se,s+.15)])
 elif method=='carrier':
  sg=z[0]
  q.box('中间支座分体',1,0,66*sg,-81,96,81,158,6)
  q.cyl('中间通孔',0,95,159,0,0,34,cut=True)
  q.cyl('游动外圈槽宽19',0,100.5,119.5,0,0,40,cut=True)
  q.cyl('低速肩环避空',0,125,159,0,0,49,cut=True)
  q.cyl('低速定位外圈槽',0,132,154,0,0,55,cut=True)
  q.op('四处通孔13点5',1,-sg,67*sg,lambda:[q.circ(x,s,6.75)for x,s in midbolts],True)
 elif method=='keeper':
  if z[0]==0:
   q.turn('压内圈挡板及锥窝',1,140,[(10,-21.5),(36.5,-21.5),(37,-21),(37,-16),(36.5,-15.5),(5.5,-15.5),(5.5,-17.)])
  else:
   q.turn('沉头M10螺杆',1,140,[(0,-21.5),(10,-21.5),(5,-16.5),(5,3),(4.5,3.5),(0,3.5)])
   q.op('六角孔6',0,-22,-17.5,lambda:q.regular(140,0,6/sqrt(3)),True)
 else:raise ValueError(i)
