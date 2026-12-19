"""LS63-02 箱座。模型消隐投影、真实剖面与加工尺寸；本图采用第一角法。"""
from draw import *
from collections import defaultdict
import json

geo=json.loads(Path(__file__).with_name("housing_views.json").read_text(encoding="utf8"))
s=Sheet('02-下箱体','下箱体（链式运输机减速器）','LS63-02','A1','1:1.5','HT200')
def visible_lines(paths):
    """合并内核产生的投影共线段。虚线遇到实线同位时按实线显示。"""
    groups=defaultdict(lambda:{'H':[],'V':[]})
    for l,k,*u in paths:
        if k=='line':
            x,y,X,Y=u
            if x==X:groups[('vert',x)][l].append((min(y,Y),max(y,Y)))
            elif y==Y:groups[('hor',y)][l].append((min(x,X),max(x,X)))
            elif l=='V':yield (l,k,*u)
        elif k=='arc':
            x,y,r,a,b=u
            if b<=a:b+=360
            groups[('arc',x,y,r)][l].append((a,b))
        elif k=='circle':
            groups[('arc',*u)][l].append((0,360))
    for sig,bytype in groups.items():
        loc=sorted(set(z for l in bytype.values() for interval in l for z in interval))
        out=[]
        for a,b in zip(loc,loc[1:]):
            mid=(a+b)*.5
            layer=next((l for l in ['V','H'] if any(i<=mid<=j for i,j in bytype[l])),None)
            if not layer:continue
            if out and out[-1][0]==layer and a-out[-1][2]<.02:out[-1][2]=b
            else:out.append([layer,a,b])
        for l,a,b in out:
            if b-a<.04:continue
            if sig[0]=='vert':yield(l,'line',sig[1],a,sig[1],b)
            elif sig[0]=='hor':yield(l,'line',a,sig[1],b,sig[1])
            elif b-a>=359.999:yield(l,'circle',*sig[1:])
            else:yield(l,'arc',*sig[1:],a,b)


def projection(p,view):
    for l,k,x,y,*tail in sorted(visible_lines(geo[view])):
        if view in ('left','plan') and l=='H':continue
        if k=='line':
            x1,y1=tail
            if l=='H' and hypot(x1-x,y1-y)<2:continue
            p.line(x,y,x1,y1,l)
        elif k=='circle':
            r=tail[0]
            if l=='V' and ((view=='front' and r in (2.5,3)) or (view=='left' and r in (3.4,4))):
                r=3 if view=='front' else 4
                p.circle(x,y,r-.55)
                p.arc(x,y,r,20,290,'D')
            else:p.circle(x,y,r,l)
        elif k=='arc':
            r,a,b=tail
            if l=='H' and view=='front':continue
            p.arc(x,y,r,a,b,l)
def finish(x,y,label,rot=0):
    a=radians(rot)
    def point(dx,dy):
        return x+dx*cos(a)-dy*sin(a),y+dx*sin(a)+dy*cos(a)
    s.poly([point(-2.4,4),point(0,0),point(5,8.66),point(20,8.66)],'D')
    s.line(*point(-2.4,4),*point(2.31,4),'D')
    s.text(*point(12,11.5),label,3.6,rot=0 if rot==180 else rot)

def datum(x,y,side,tag):
    s.poly([(x-2,y),(x+2,y),(x,y+side*3)],'D',True)
    s.line(x,y+side*3,x,y+side*8,'D')
    s.rect(x-3.5,y+side*11.5-3.5,7,7,'D')
    s.text(x,y+side*11.5,tag,4.3)


# 孔距以Ⅱ轴为 X 原点，Ⅰ轴为 Y 原点，剖分面为 Z 原点。
f=View(s,212,515)
p=View(s,212,192)
v=View(s,607,515)
b=View(s,607,339)
projection(f,'front')
projection(v,'left')
projection(p,'plan')
f.line(-222,0,322,0,'C')
for x,D,pcd,x0 in ((0,100,112,-22),(140,130,142,118)):
    f.line(x,19,x,-105,'C')
    f.arc(x,0,pcd/2,180,360,'C')
    for a in (210,270,330):
        f.xmark(x+pcd/2*cos(radians(a)),pcd/2*sin(radians(a)),7)
    f.note(x-D*.31,-D*.392,x0-44,-125,56,f'Φ{D} H7')
    f.text(x+11,28,'Ⅱ' if x==0 else 'Ⅲ',5)
f.dim(0,140,0,0,58,'140 ±0.030')
f.dim(-157,301,0,0,82)
f.dim(-213,-157,0,0,82)
f.vdim(-175,0,-166,-213,-242,'175 ±0.10')
f.vdim(-175,-155,-166,-166,-188)
f.vdim(-16,0,301,301,335)
f.vdim(-80,0,246,301,357)
f.dim(-166,310,-175,-175,-222)
f.dim(-133,277,-147,-147,-205)
f.note(201,-35.5,214,-122,63,'6-M6 深 14')
f.note(-48.50,-28,-152,-125,-72,'6-M6 深 14')
for x in [-144,288]:
    f.line(x,-188,x,-145,'C')
finish(f.x(-70),f.y(0),'Ra1.6')
finish(f.x(249),f.y(-175),'Ra3.2',180)
datum(f.x(258),f.y(0),1,'A')
datum(f.x(-61),f.y(-175),-1,'B')
# 俯视。剖分螺栓及销、底脚孔和轮廓均由实体投影取得。
p.line(-229,64,326,64,'C')
for x in (0,140):p.line(x,-218,x,201,'C')
for x in (-144,288):
    for y in (-181,163):p.xmark(x,y,18)
for x in (-95,62,235):
    for y in (-174,156):p.xmark(x,y,12)
for x,y in [(-144,-91),(-143,150),(-144,-37),(287,-100)]:p.xmark(x,y,10)
p.dim(-144,288,163,163,211,'432 ±0.5')
p.dim(-123,267,-139,-139,-228)
p.dim(-166,310,-203,-203,-249)
p.vdim(-181,163,-144,-144,-246,'344 ±0.5')
p.vdim(-203,185,-166,-166,-269)
p.vdim(-139,121,267,267,339)
p.vdim(-197,179,301,301,360)
p.note(-144,-192,-174,-250,-54,'4-Φ22')
p.note(283,-100,247,-61,-76,'2-Φ8   1:50')
p.note(235,156,212,88,-65,'8-Φ13.5')
p.note(-123,-34,-98,-60,61,'壁厚 10')
p.note(309,179,332,208,37,'R12')
p.note(-154,176,-180,206,-42,'R9')
for y in (196,-214):
    p.line(140,y-7,140,y+7)
    p.arrow(122,y,140,y)
    p.text(115,y,'C',4.6)
p.xmark(0,0,12)
p.text(-14,13,'O',4.6)
p.dim(-123,0,-139,-139,-155)
p.vdim(0,64,0,-54,-83,'64 ±0.05')
p.text(-63,77,'Ⅰ',5)
p.text(11,43,'Ⅱ',5)
p.text(152,43,'Ⅲ',5)
# 左视。第一角法，从输入方向看，水平向右为 -Y。
v.line(-198,0,221,0,'C')
v.line(-64,19,-64,-103,'C')
v.arc(-64,0,63,180,360,'C')
for a in (210,270,330):v.xmark(-64+63*cos(radians(a)),63*sin(radians(a)),9)
v.note(-94,-46,-99,-127,75,'Φ110 H7')
v.note(-9.44,-31.5,20,-103,78,'6-M8 深 20')
v.note(-131,-29,-151,-109,-47,'Φ146')
v.dim(-179,-64,0,0,46,'115 ±0.05')
v.dim(-64,197,0,0,46,'261 ±0.05')
v.dim(-185,203,-175,-175,-199)
v.dim(-131,149,-148,-148,-222,'(280)')
v.vdim(-84,0,105,197,237)
v.note(105,-92,191,-126,49,'4-Φ16')
s.text(v.x(-53),v.y(26),'Ⅰ',5)
# 过Ⅲ轴作移出断面，轮廓按模型用正交平面截取。
for face in geo['section']:
    segments=[]
    for wire in face:
        b.poly(wire)
        segments.extend([(*a,*v1) for a,v1 in zip(wire,wire[1:])])
    b.paint(segments,3)
b.line(-198,0,221,0,'C')
b.dim(-179,-121,0,-65,26)
b.dim(139,197,-65,0,26)
b.dim(-121,139,-155,-155,-197)
b.vdim(-155,0,0,0,239)
b.vdim(-65,0,-179,-179,-208,'65')
b.vdim(-175,-155,-185,-175,-208)
b.note(151,-65,103,-96,-66,'Φ130 H7')
b.note(-163,-127,-186,-94,-42,'肋厚 8')
b.text(9,25,'C－C',5.6)
v.text(49,75,'输入凸台  Φ146×90    配合孔  Φ110 H7',4.0)
f.text(69,-143,'外座径    Ⅱ  Φ130       Ⅲ  Φ160',3.8)
# 加工坐标表，避免分箱面上重复的尺寸链。
s.text(475,192,'孔位坐标表    mm',5.1,'l')
table(s,475,184,[45,45,64,54],[
 ['部位','孔数与规格','X 坐标','Y 坐标'],
 ['地脚','4-Φ22','-144，288','-181，163'],
 ['座旁螺栓','6-Φ13.5','-95，62，235','-174，156'],
 ['侧孔（成对）','2-Φ13.5','-144 / -143','-91 / 150'],
 ['锥销孔 1','Φ8   1:50','-144','-37'],
 ['锥销孔 2','Φ8   1:50','287','-100'],
 ['吊耳孔','4-Φ16','-145，289','-105，102']
 ],11.6,3.9)
s.text(695,192,'合镗与配钻',5.1,'l')
table(s,695,184,[20,41,27,38],[
 ['轴','孔径','分布圆','每端面螺孔'],
 ['Ⅰ','Φ110 H7','Φ126','6-M8'],
 ['Ⅱ','Φ100 H7','Φ112','6-M6'],
 ['Ⅲ','Φ130 H7','Φ142','6-M6']
 ],11.6,3.9)
s.text(695,128,'右壁孔位    X = 277，Y = -9',4.2,'l')
table(s,695,120,[39,52,35],[['孔名','螺纹','Z 坐标'],['油标','M24×1.5','-94'],['放油孔','M16×1.5','-145']],10.6,3.9)
s.text(475,92,'技术要求',5.2,'l')
for i,msg in enumerate([
 '1  HT200 铸造，粗加工后时效。未注铸造圆角 R3～R5，清除毛刺、浇冒口及残砂。',
 '2  以剖分面 A 为高度基准，底面 B 对 A 平行度 0.08。轴承孔 Ra1.6，端面 Ra3.2。',
 '3  箱盖与箱座配钻、配铰并打配对标记，装定位销后合镗。孔轴线对 A 等高偏差 ±0.02。',
 '4  Ⅱ、Ⅲ轴线平行度 0.03/300。Ⅰ、Ⅱ轴交角 90°，垂直度 0.03/100。',
 '5  各端面螺孔首孔偏离剖分面 30°，六孔均布，上下各三孔。油标与放油螺孔通壁。',
 '6  O 在Ⅱ轴上，Ⅰ轴线 Y = 64。俯视向右 +X、向上 +Y，A 面向上 +Z。',
 '7  箱内清洗后涂耐油漆，结合面、孔口与螺纹不得涂漆。盛油检查不得渗漏。',
 '8  未注加工尺寸公差按 GB/T 1804-m。铸造工艺、局部拔模斜度随工装复核。'
]):s.text(475,82-i*8.5,msg,4,'l')
s.save()

