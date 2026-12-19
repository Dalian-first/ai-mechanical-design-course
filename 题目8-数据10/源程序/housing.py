"""下箱体零件图。正投影及 C—C 剖面来自 housing_project.py 提取的实际装配模型。"""
from draw import *
from collections import defaultdict
import json

geo=json.loads(Path(__file__).with_name("housing_views.json").read_text(encoding="utf8"))
s=Sheet('02-下箱体','下箱体（电动卷扬机减速器）','JY810-02','A1','1:1','HT200')
ox,oz,oy=170,532,78
axes=geo['centres']
assert axes==[0,120,260]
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

def projection(view,X,Y,f=1):
    for l,k,x,y,*tail in sorted(visible_lines(geo[view])):
        if view=='side' and l=='H':continue
        if k=='line':
            x1,y1=tail
            if l=='H' and hypot(x1-x,y1-y)<2:continue
            s.line(X+f*x,Y+f*y,X+f*x1,Y+f*y1,l)
        elif k=='circle':
            r=tail[0]
            if view=='front' and r==3:
                s.circle(X+f*x,Y+f*y,2.5)
                s.arc(X+f*x,Y+f*y,3,20,290,'D')
            elif view=='side' and r in (8,12):
                s.circle(X+f*x,Y+f*y,f*(r-.81))
                s.arc(X+f*x,Y+f*y,f*r,20,290,'D')
            else:s.circle(X+f*x,Y+f*y,f*r,l)
        elif k=='arc':
            r,a,b=tail
            if l=='H' and view=='front' and y in (0,-47):continue
            s.arc(X+f*x,Y+f*y,f*r,a,b,l)

def cross(x,y,r):
    s.line(x-r,y,x+r,y,'C')
    s.line(x,y-r,x,y+r,'C')

def note(x,y,tx,ty,width,msg,h=3.8):
    s.arrow(tx,ty,x,y)
    s.line(tx,ty,tx+width,ty,'D')
    s.text(tx+width/2,ty+3.3,msg,h)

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

def table(x,y,widths,rows,step=10,h=3.7):
    w=sum(widths)
    s.rect(x,y-step*len(rows),w,step*len(rows))
    for j in range(1,len(widths)):
        a=x+sum(widths[:j])
        s.line(a,y,a,y-step*len(rows),'D')
    for i,r in enumerate(rows):
        if i:s.line(x,y-i*step,x+w,y-i*step,'V' if i==1 else 'D')
        for j,t in enumerate(r):
            s.text(x+sum(widths[:j])+widths[j]/2,y-step*(i+.5),t,h if i else h+.15)

def hatch_poly(pts,gap=3.25):
    for b in range(floor(min(y-x for x,y in pts)/gap),ceil(max(y-x for x,y in pts)/gap)+1):
        k=b*gap
        xx=[]
        for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]):
            if min(y-x,v-u)<=k<max(y-x,v-u):
                xx.append(x+(u-x)*(k-y+x)/(v-u-y+x))
        xx.sort()
        for i,j in zip(xx[::2],xx[1::2]):s.line(i,i+k,j,j+k,'F')

projection('front',ox,oz)
projection('plan',ox,oy)
projection('side',660,392,.5)
# 主视图。孔径偏差按手册第1卷表2.2-3，孔轴公差单位 mm。
for j,(x,(_,D,_,R,_),pcd) in enumerate(zip(axes,geo['bearings'],geo['pcd'])):
    xx=ox+x
    s.line(xx,oz+10,xx,oz-R-8,'C')
    s.arc(xx,oz,pcd/2,182,358,'C')
    s.line(xx-D/2-4,oz,xx+D/2+4,oz,'C')
    for ang in (210,270,330):
        x1,y1=xx+pcd/2*cos(radians(ang)),oz+pcd/2*sin(radians(ang))
        cross(x1,y1,4.5)
    s.text(xx+8,oz+8,'Ⅰ Ⅱ Ⅲ'.split()[j],4.3)
    note(xx+D/2*cos(radians(310)),oz+D/2*sin(radians(310)),xx+23,oz-16,-21,'Φ%d H7'%D)
    s.text(xx+11.5,oz-19.8,'+'+['0.030','0.035','0.040'][j]+' / 0',3.4)
    s.line(xx,oy-28,xx,oy+242,'C')
    note(xx+R*cos(radians(305)),oz+R*sin(radians(305)),xx+32,oz-R-22,27,'2-R%d'%R)
    s.arrow(xx-20,oz-135,xx-4,oz-135)
    s.arrow(xx+12,oz-135,xx+4,oz-135)
    s.text(xx-12,oz-131.4,'8',3.8)
for x in (-77,410):
    cross(ox+x,oz-47,16)
s.dim(ox-95,ox,oz-155,oz+3,551,'95')
s.dim(ox,ox+120,oz+4,oz+4,551,'120±0.027')
s.dim(ox+120,ox+260,oz+4,oz+4,551,'140±0.030')
s.dim(ox-88,ox+421,oz,oz,566,'509')
s.vdim(oz-175,oz,ox-95,ox-88,39,'175±0.10')
s.vdim(oz-175,oz-155,ox-95,ox-95,58,'20')
s.vdim(oz-47,oz,ox-77,ox-88,58,'47')
s.vdim(oz-16,oz,ox+421,ox+421,611,'16')
note(ox-77+8*cos(radians(240)),oz-47+8*sin(radians(240)),ox-86,oz-84,22,'4-Φ16')
note(ox+410+13*cos(radians(312)),oz-47+13*sin(radians(312)),ox+417,oz-81,-25,'4-R13')
s.dim(ox+395,ox+410,oz-62,oz-47,oz-69,'15')
finish(ox+351,oz,'Ra 1.6')
finish(ox+148,oz-175,'Ra 3.2',180)
datum(ox+92,oz-175,-1,'A')
datum(ox+330,oz,1,'B')
# 分箱面的平面度与相对底面的平行度。
s.rect(553,536,23,14,'D')
s.line(553,543,576,543,'D')
s.line(561,536,561,550,'D')
s.rect(576,536,7,7,'D')
s.poly([(554,545),(558.5,545),(560,548),(555.5,548)],'D',True)
for dx in [0,2.4]:s.line(554.7+dx,537.6,556.9+dx,541.4,'D')
s.text(568.5,546.5,'0.05',3.6)
s.text(568.5,539.5,'0.08',3.6)
s.text(579.5,539.5,'A',3.7)
s.line(553,543,545,543,'D')
s.arrow(545,543,545,532)
# 剖切位置
for yy,tagY in [(oz+5,oz+11),(oz-179,oz-185)]:
    s.line(ox+260,yy-3,ox+260,yy+3,'B')
    s.arrow(ox+247,yy,ox+260,yy)
    s.text(ox+250,tagY,'C',5)
s.arrow(646,421,627,421)
s.text(637,427,'D',5)
# 俯视图及其孔系
for x,y,h in geo['bolts']:cross(ox+x,oy+y,10)
for x,y in geo['pins']:cross(ox+x,oy+y,8)
for x in (-73,406):
    for y in (-8,222):cross(ox+x,oy+y,14)
s.dim(ox-95,ox+428,oy-18,oy-18,19,'523')
s.dim(ox-73,ox+406,oy-8,oy-8,33,'479')
s.dim(ox-95,ox-73,oy-18,oy-8,33,'22')
s.dim(ox-95,ox-65,oy+232,oy+221,334,'30')
for a,b in [(-65,55),(55,182),(182,357)]:
    s.dim(ox+a,ox+b,oy+221,oy+221,334)
s.vdim(oy-30,oy+244,ox-83,ox-83,38,'274')
s.vdim(oy-8,oy+222,ox-73,ox-73,51,'230')
s.vdim(oy-30,oy-8,ox-83,ox-73,51,'22')
s.vdim(oy-24,oy+238,ox-79,ox-79,65,'262')
s.vdim(oy-7,oy+221,ox+357,ox+357,610,'228')
s.vdim(oy-24,oy-7,ox+412,ox+357,610,'17')
s.dim(ox-52,ox+385,oy+172,oy+172,oy+153,'437')
s.dim(ox-62,ox+395,oy+43,oy+43,oy+64,'457')
note(ox-75+3.46,oy+45+2,ox+10,oy+79,56,'2-Φ8  配铰  1:50')
note(ox+182+4.77,oy+221-4.77,ox+212,oy+174,40,'8-Φ13.5  通孔')
note(ox+406-7.78,oy-8+7.78,ox+366,oy+45,-36,'4-Φ22  地脚孔')
note(ox+412+6.36,oy+229+6.36,ox+404,oy+252,-22,'4-R9')
note(ox-83-8.49,oy+232+8.49,ox-102,oy+262,-21,'4-R12')
note(ox+377+5.66,oy+186+5.66,ox+358,oy+167,-25,'4-R8')
note(ox-48-9.9,oy+24-9.9,ox-23,oy+39,24,'4-R14')
# C-C 沿输出轴，方向自左向右。纵剖肋按不剖处理。
sx,sz=767,539
s.text(712,573,'C—C    1:2',5.7)
for contour in geo['section']:
    pts=[(sx-y*.5,sz+z*.5) for y,z in contour]
    s.poly(pts,closed=True)
    # 减去两处纵剖肋，保留 10 mm 侧壁原厚。
    q=[]
    for yy,zz in contour:
        if yy in (-8,222):
            yy=10 if yy==-8 else 204
        q.append((sx-yy*.5,sz+zz*.5))
    hatch_poly(q)
for yy in (10,204):s.line(sx-yy*.5,sz-40,sx-yy*.5,sz-77.5)
for yy in (-24,238):
    x=sx-.5*yy
    s.line(x-2,sz-35.5,x+(10 if yy==238 else -10),sz-35.5,'C')
s.line(640,sz,787,sz,'C')
s.dim(648,670,sz-32.5,sz-32.5,sz+8,'44')
s.dim(670,757,sz-32.5,sz-32.5,sz+8,'174')
s.dim(757,779,sz-32.5,sz-32.5,sz+8,'44')
s.vdim(sz-32.5,sz,779,779,792,'65')
s.vdim(sz-40,sz,779,779,807,'80')
s.vdim(sz-87.5,sz-77.5,782,782,803,'(20)')
s.arrow(647,sz-54,656,sz-54)
s.arrow(681,sz-54,665,sz-54)
s.text(674,sz-50.8,'18',3.8)
note(667,sz-64,688,sz-59,34,'壁厚 10')
note(778,sz-35.5,790,sz-52,29,'M6 深14')
s.vdim(sz-77.5,sz,757,757,737,'155')
# 右端 D 向
s.text(713.5,423,'D 向    1:2',5.7)
s.dim(682.5,744.5,392-17,392-17,403,'124')
s.dim(645,682.5,392-77.5,392-17,403,'75')
for z in (-94,-145):cross(713.5,392+z*.5,9)
s.line(713.5,393,713.5,305,'C')
s.vdim(392-47,392,713.5,779,798,'94')
s.vdim(392-72.5,392,713.5,779,812,'145')
note(710,349,698,349,-32,'M24×1.5')
note(710,321.5,698,332,-32,'M16×1.5')
s.arrow(668,369,679.5,369)
s.arrow(698,369,685.5,369)
s.text(674,372.4,'12',3.8)
s.vdim(314.5,392,655,648,635,'(155)')
# 孔系与工艺说明
s.text(718,289,'轴承座及端盖孔    前、后端同制',4.8)
table(618,281,[22,42,44,43,49],[
 ['轴线','座孔 H7','座外圆','孔分度圆','下半箱每端'],
 ['Ⅰ','Φ80','R55','Φ92','3-M6 深14'],
 ['Ⅱ','Φ100','R65','Φ112','3-M6 深14'],
 ['Ⅲ','Φ130','R80','Φ142','3-M6 深14']],9.5)
s.text(620,237,'以分箱面向右为0°，主视各组孔位角210°、270°、330°。',3.8,'l')
s.text(620,229,'铰销孔按小端直径标注。以俯视底板左下理论角为原点。',3.8,'l')
s.text(620,221,'两销中心坐标（20，75）、（503，199），配对装配后铰制。',3.8,'l')
s.line(618,215,818,215,'D')
s.text(620,207,'技术要求',5.6,'l')
notes=[
'1  灰铸铁 HT200。毛坯清砂，粗加工后时效，去毛刺，清理内腔。',
'2  基准 A 为底面，B 为分箱面。分箱凸缘、内腔与箱壁在底板上居中。',
'3  上下箱体合装，定位销配铰后紧固，在同一装夹中镗削三组座孔。',
'   各座孔轴线在 B 面内。每组前、后孔同轴度 Φ0.020，Ra 1.6。',
'   三轴线对 A 面平行度 0.03 / 262，相邻轴线平行度 0.03 / 262。',
'4  端盖螺孔按表分布，合箱后每端每组共 6 孔均布，孔底留退刀量。',
'   两侧轴承凸台及端盖配合端面 Ra 3.2，端面对座孔轴线垂直度 0.04。',
'5  分箱螺栓座共8处，外半径13。自 B 面向下，左两列高61，右两列高80。',
'   竖肋前后各3条，对准相应座孔轴线。吊耳共4处，关于两端壁对称。',
'6  右端两油孔均在宽度中面，螺纹贯通。密封座面刮平，Ra 3.2。',
'   放油孔入口与箱底局部修通，去除积油棱边，合箱后检查渗漏。',
'7  未注机加工尺寸按 GB/T 1804-m。铸造圆角与拔模斜度按铸造工艺确定。',
'   螺纹孔和定位孔按本图加工，三维装配以公称直径简化。']
for i,t in enumerate(notes):s.text(620,195-9.6*i,t,3.95,'l')
s.save()

