"""下箱体零件图。正投影、C—C 剖切轮廓及切后可见投影来自 housing_project.py。
先比对 D15 §4.1、§4.2 箱壳示例及 §24.4.4。工作位看三组座孔为主视，
俯视给出分箱面和孔系，沿第三轴切开说明轴向结构，外端 D 向保留吊耳和油孔。
后视、仰视与另一外端没有补充的必要。放大图只补充缩小剖视不易分清的螺纹。
《机械制图手册》第六版，图 1-10、2-3、2-32、2-52、3-28、3-43、
3-46、5-5、9-2、9-4、9-7，表 3-8、5-2、5-3。原书图例只控制表达方式。
"""
from draw import *
from collections import defaultdict
import json

geo=json.loads(Path(__file__).with_name("housing_views.json").read_text(encoding="utf8"))
s=Sheet('02-下箱体','下箱体','BT31-02','A1','1:1','HT200')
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

def tapped_end(x,y,rmaj,f=.5):
    # 图 9-2，内螺纹端视。缩小图按约定留出可辨间距。
    s.circle(x,y,f*rmaj-.80)
    s.arc(x,y,f*rmaj,20,290,'D')

def projection(view,X,Y,f=1):
    for l,k,x,y,*tail in sorted(visible_lines(geo[view])):
        if view=='side' and l=='H':continue
        if k=='line':
            x1,y1=tail
            # 地脚孔局部剖视中可见边优先，去掉模型投影中重合的隐藏线。
            if view=='front' and l=='H' and x==x1 and x in (395,417) and y==-175:
                continue
            # 端盖螺孔已由主视、C—C 及放大图给出。俯视不重复 18 组交叠虚线。
            if view=='plan' and l=='H' and (y in (-10,224) or y1 in (-10,224)):
                continue
            # 油孔由主视及 D 向给出。两孔中心同在宽度中面，俯视会投影重合。
            if view=='plan' and l=='H' and (x,x1)==(385,395) and y==y1 and y in (95,99,115,119):
                continue
            # 油标处局部剖开。剖开部分的轮廓和内螺纹在下方单独绘制。
            if view=='front' and x==x1 and x in (385,395) and y==-155 and y1>=-16:
                s.line(X+x,Y+y,X+x,Y-118,l)
                s.line(X+x,Y-73,X+x,Y+y1,l)
                continue
            if view=='front' and l=='H' and (x,x1)==(385,395) and y==y1 and y in (-82,-106):
                continue
            if l=='H' and hypot(x1-x,y1-y)<2:continue
            s.line(X+f*x,Y+f*y,X+f*x1,Y+f*y1,l)
        elif k=='circle':
            r=tail[0]
            if view=='front' and r==3:
                s.circle(X+f*x,Y+f*y,2.5)
                s.arc(X+f*x,Y+f*y,3,15,285,'D')
            elif view=='side' and r in (8,12):
                tapped_end(X+f*x,Y+f*y,r,f)
            else:s.circle(X+f*x,Y+f*y,f*r,l)
        elif k=='arc':
            r,a,b=tail
            if l=='H' and view=='front' and y in (0,-47):continue
            s.arc(X+f*x,Y+f*y,f*r,a,b,l)

def cross(x,y,r):
    # 小图形用细实线。长点画线从圆心起绘，线段相交在长画处。
    if r<=10:
        s.line(x-r,y,x+r,y,'D')
        s.line(x,y-r,x,y+r,'D')
    else:
        for sign in (-1,1):
            s.line(x,y,x+sign*r,y,'C')
            s.line(x,y,x,y+sign*r,'C')

def port_axis(cx,top,external=False):
    # 缩小视图的两孔共轴，确保十字相交处是长画。
    upper,lower=top-47,top-72.5
    if external:
        s.line(cx,upper+9,cx,top+2.5,'C')
    s.line(cx,upper+9,cx,upper-11,'D')
    s.line(cx,upper-13,cx,upper-14,'D')
    s.line(cx,upper-16,cx,lower-(8.5 if external else 4.5),'D')

def note(x,y,tx,ty,width,msg,h=3.8):
    s.arrow(tx,ty,x,y)
    s.line(tx,ty,tx+width,ty,'D')
    s.text(tx+width/2,ty+3.5,msg,h)

def finish(x,y,label):
    # 表 5-2，字高 3.5 对应 H1=5、H2=10.5。图 5-5 的 a 位在顶横线下方。
    h1,h2=5,10.5
    a,b=h1/sqrt(3),h2/sqrt(3)
    def stroke(dx,dy,u,v):
        s.c.setStrokeGray(0);s.c.setDash([]);s.c.setLineWidth(.35)
        s.c.line(x+dx,y+dy,x+u,y+v)
        s.m.add_line((x+dx,y+dy),(x+u,y+v),dxfattribs={'layer':'D','lineweight':35})
    stroke(-a,h1,0,0);stroke(0,0,b,h2)
    stroke(-a,h1,a,h1);stroke(b,h2,b+15,h2)
    s.text(x+b+7,y+h2-3.2,label,4.6)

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
# D15 图 2-26、9-2。过油标中心在前壁开局部剖，直接表示端壁厚、通孔和螺纹。
# 波浪线从右外缘出发，绕过内壁后回到右外缘，内、外壁与波浪线相交处 z 相同。
def oil_section():
    def wave(z):
        return [(ox+395-.25*i,oz+z+1.0*sin(pi*i/20)) for i in range(41)]
    x0,x1=ox+385,ox+395
    center=oz-94
    top,bottom=wave(-73),wave(-118)
    side=[(x0-8*sin(pi*i/100)+1.05*sin(7*pi*i/100),oz-73-.45*i) for i in range(101)]
    s.poly(top+side[1:]+bottom[-2::-1],'D')
    for sg,edge in [(1,top),(-1,bottom)]:
        bore=center+sg*(12-.81)
        s.poly([(x0,edge[-1][1]),(x0,bore),(x1,bore),(x1,edge[0][1])])
        s.line(x0,center+sg*12,x1,center+sg*12,'D')
        hatch_poly(edge+[(x0,bore),(x1,bore)])
    s.line(x0-5,center,x1+4,center,'C')
    s.arrow(x0-27,oz-112,x0,oz-112)
    s.arrow(x1+8,oz-112,x1,oz-112)
    s.line(x0,oz-112,x1,oz-112,'D')
    s.text(x0-20,oz-108.5,'10',3.9)
oil_section()
# 放油孔保留主视图的虚线。D 向直接给出两个油孔的位置和规格。
for sg in (-1,1):
    yy=oz-145+sg*(8-.81)
    s.line(ox+385,yy,ox+395,yy,'H')
s.line(ox+381,oz-145,ox+399,oz-145,'C')
# 主视图。孔径偏差按手册第1卷表2.2-3，孔轴公差单位 mm。
for j,(x,(_,D,_,R,_),pcd) in enumerate(zip(axes,geo['bearings'],geo['pcd'])):
    xx=ox+x
    s.line(xx,oz+10,xx,oz+6,'D')
    s.line(xx,oz+6,xx,oz-pcd/2+5,'C')
    s.line(xx,oz-pcd/2+5,xx,oz-pcd/2-5,'D')
    s.line(xx,oz-pcd/2-5,xx,oz-R-8,'C')
    # 图 3-28。节圆与径向中心线相交，孔上不再叠画水平、垂直十字。
    for ang in (210,270,330):
        lo=182 if ang==210 else ang-30
        hi=358 if ang==330 else ang+30
        half=degrees(4.5/(pcd/2))
        s.arc(xx,oz,pcd/2,lo,ang-half,'C')
        s.arc(xx,oz,pcd/2,ang-half,ang+half,'D')
        s.arc(xx,oz,pcd/2,ang+half,hi,'C')
    for sg in (-1,1):s.line(xx,oz,xx+sg*D/2,oz,'C')
    s.text(xx+(19 if j==2 else 8),oz+8,'Ⅰ Ⅱ Ⅲ'.split()[j],4.3)
    alpha=radians(23)
    tx=xx+28;ty=oz-28*tan(alpha)
    s.arrow(tx,ty,xx+D/2*cos(alpha),oz-D/2*sin(alpha))
    s.line(xx+1.5,ty,tx,ty,'D')
    s.stacked(xx+14.75,ty+4.2,'Φ%d H7'%D,['+0.030','+0.035','+0.040'][j],'0',h=3.6,kind='both')

    finish(xx-D*.30,oz-D*.40,'Ra 1.6')
    s.line(xx,oy-28,xx,oy+242,'C')
    note(xx+R*cos(radians(290)),oz+R*sin(radians(290)),xx+(R+22)/tan(radians(70)),oz-R-22,27,'R%d'%R)
    if j==0:s.arrow(xx-20,oz-135,xx-4,oz-135)
    if j==0:s.arrow(xx+12,oz-135,xx+4,oz-135)
    if j==0:s.text(xx-15,oz-131.4,'6×8',3.8)
for x in (-77,410):
    cross(ox+x,oz-47,16)
s.dim(ox-95,ox,oz-155,oz+3,551,'95')
s.dim(ox,ox+120,oz+4,oz+4,551,'120±0.027')
s.dim(ox+120,ox+260,oz+4,oz+4,551,'140±0.030')
s.dim(ox-88,ox+421,oz,oz,566,'509')
# 分箱连接凸台从 B 面向下量



s.vdim(oz-175,oz,ox-95,ox-88,39,'175±0.10')
s.vdim(oz-175,oz-155,ox-95,ox-95,58,'20')
s.vdim(oz-47,oz,ox-77,ox-88,58,'47')
s.line(ox+410,oz-31,ox+410,oz-29,'C')
s.vdim(oz-16,oz,ox+421,ox+421,611,'16')
# 右侧吊耳内外同心。两根引线分别落在孔口和外圆弧，沿半径方向。
def radial(cx,cy,r,dx,dy,width,t,sz=4.35):
    k=r/hypot(dx,dy)
    note(cx+k*dx,cy+k*dy,cx+dx,cy+dy,width,t,sz)
radial(ox+410,oz-47,8,21,15,21,'4×⌀16')
radial(ox+410,oz-47,13,23,-34,-26,'R13')
# 第三轴承座最下方一孔，其他两轴同制，每端每轴三孔。
def depth(x,y):
    # 表 3-8，深度符号采用横帽、竖线及实心向下箭头。
    s.line(x-1.85,y+1.9,x+1.85,y+1.9,'V')
    s.line(x,y+1.9,x,y-1.0,'V')
    tri=[(x-1.4,y+.1),(x,y-2.05),(x+1.4,y+.1)]
    p=s.c.beginPath();p.moveTo(*tri[0]);p.lineTo(*tri[1]);p.lineTo(*tri[2]);p.close()
    s.c.drawPath(p,fill=1,stroke=0)
    s.m.add_solid(tri,dxfattribs={'layer':'D'})
cx,cy=ox+260,oz-71
ex,ey=cx-29,cy-39
s.arrow(ex,ey,cx-3*29/hypot(29,39),cy-3*39/hypot(29,39))
s.line(ex-42,ey,ex,ey,'D')
s.text(ex-13,ey+3.9,'3×M6-7H-L',4.7,'r')
s.text(ex-13,ey-3.9,'孔',4.45,'r')
for y,number in ((ey+3.9,'14'),(ey-3.9,'18')):
    depth(ex-10,y)
    s.text(ex-4.4,y,number,4.7)
s.dim(ox+395,ox+410,oz-62,oz-47,oz-69,'15')
finish(ox+351,oz,'Ra 1.6')
# 下表面的表面结构符号取正读方向，按表 5-3 以指引线连接。
s.arrow(323,343,318,357)
s.line(323,343,349,343,'D')
finish(328,343,'Ra 3.2')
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
# 图 2-32(b)，箭尾接在剖切短粗画的外端，箭头朝投射方向。
for yy,sg in ((oz+12,1),(oz-187,-1)):
    s.line(ox+260,yy,ox+260,yy-8*sg,'B')
    s.arrow(ox+260,yy,ox+272,yy)
    s.text(ox+254,yy-4*sg,'C',5.7)
s.arrow(596,423,570,423)
s.text(584,428,'D',5.7)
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
s.dim(ox-62,ox+395,oy+43,oy+43,oy+64,'(457)')
# 图 3-46 右图。由圆心引出，不加箭头，上注数量及所配销公称直径，下注配作。
s.line(ox-75,oy+45,ox-46,oy+100,'D')
s.line(ox-46,oy+100,ox-5,oy+100,'D')
s.text(ox-32,oy+104.5,'2×',4.6,'r')
s.text(ox-25.5,oy+104.5,'锥销孔',4.3)
s.text(ox-19,oy+104.5,'⌀8',4.6,'l')
s.text(ox-25.5,oy+95.5,'配作',4.3)
radial(ox+182,oy+221,6.75,43,-43,30,'8×⌀13.5')
# 两端凸缘的下半箱螺孔均布在同一组节圆上
for u,pitch in zip(axes,geo['pcd']):
    xx=ox+u
    for ang in (210,330):
        ca,sa=cos(radians(ang)),sin(radians(ang))
        s.line(xx+(pitch/2-5)*ca,oz+(pitch/2-5)*sa,xx+(pitch/2+5)*ca,oz+(pitch/2+5)*sa,'D')
# 分箱孔两排中心线
for yy in (-7,221):s.line(ox-65,oy+yy,ox+357,oy+yy,'C')

# 主视底板右端作局部剖，显示通孔而不对虚线落笔
for u in (ox+406-11,ox+406+11):s.line(u,oz-175,u,oz-155)
s.line(ox+406,oz-179,ox+406,oz-149,'C')
# 图 2-26 和表 1-11。局部剖边界用细波浪线，同一零件剖面线同向同距。
wave=[(ox+381.5+1.65*sin(2.5*pi*i/60),oz-155-20*i/60) for i in range(61)]
s.poly(wave,'D')
hatch_poly(wave+[(ox+395,oz-175),(ox+395,oz-155)])
hatch_poly([(ox+417,oz-175),(ox+428,oz-175),(ox+428,oz-155),(ox+417,oz-155)])
s.dim(ox+395,ox+417,oz-155,oz-155,oz-127,'4×Φ22')
radial(ox+412,oy+229,9,14,24,-22,'R9')
radial(ox-83,oy+232,12,-26,32,-19,'R12')
note(ox+377+8/sqrt(2),oy+186+8/sqrt(2),ox+359,oy+168,-25,'R8',4.35)

# C-C 沿输出轴，方向自左向右，纸面向右即 -Y。纵剖肋按不剖处理。
sx,sz=767,539
def view_title(x,y,title):
    # 图 1-10、图 2-3。向视图只标大写字母，另在横线下标比例。
    s.text(x,y+4.5,title,5.7)
    s.line(x-10,y,x+10,y,'D')
    s.text(x,y-4.5,'1:2',4.7)
view_title(713.5,570,'C—C')
# 端盖螺纹按装配螺钉旋入 12 设计。三维孔为公称直径简化体。
# 此处底孔 Φ5，完整螺纹 14，圆柱底孔 18，另留 120° 示意钻尖。
t=14;L=18;rb=2.5;tip=rb/tan(radians(60))
assert t-12==2 and L-t==4 and L+tip<44
contour=geo['section'][0]
assert len(geo['section'])==1 and contour[0]==[224,-74]
def drill(origin,sg):
    # 以实体剖切轮廓替换平底孔。小径为粗实线，螺纹终止界线为粗实线。
    def pt(a,z):return (origin+sg*a,-71+z)
    return [pt(0,rb),pt(L,rb),pt(L+tip,0),pt(L,-rb),pt(0,-rb)]
outline=drill(238,-1)[::-1]+contour[3:9]+drill(-24,1)+contour[13:23]
def project_section(points):
    return [(sx-yy*.5,sz+zz*.5) for yy,zz in points]
# D15 §2.2.2，图 2-30、2-45。剖视图保留剖切面后方可见轮廓。
# 对消隐投影中已经存在于切面边界上的线不重画。座孔内的四段竖线
# 截止在孔底 z=-65，两油孔来自右端内壁，均不填剖面线。
def project_behind_cut():
    remaining=list(visible_lines(geo['cut_back']))
    sides=set(); oil=set(); top=False
    for layer,kind,u,z,*v in remaining:
        if layer!='V':continue
        if kind=='circle':
            radius=v[0]
            oil.add((u,z,radius))
            cx,cz=sx+u*.5,sz+z*.5
            tapped_end(cx,cz,radius)
            s.line(cx-radius*.5-2.5,cz,cx+radius*.5+2.5,cz,'D')
            continue
        if kind!='line':continue
        w,h=v
        if z==h==0:
            assert (u,w)==(-238,24)
            s.line(sx+u*.5,sz,sx+w*.5,sz)
            top=True
        elif u==w and h==0 and z<=-65:
            s.line(sx+u*.5,sz-32.5,sx+u*.5,sz)
            sides.add(u)
    assert sides=={-238,-194,-20,24} and top
    assert oil=={(-107,-94,12),(-107,-145,8)}
    assert sx-.5*107==660+.5*107
    # 上段止于上油孔上方，不穿过整幅剖视。
    port_axis(sx-.5*107,sz)
project_behind_cut()
s.poly(project_section(outline),closed=True)
hatch_poly(project_section([(10 if y==-8 else 204 if y==222 else y,z) for y,z in outline]))
for yy in (10,204):s.line(sx-yy*.5,sz-40,sx-yy*.5,sz-77.5)
for yy,sg in ((-24,-1),(238,1)):
    x=sx-.5*yy
    for sign in (-1,1):
        z=sz-35.5+sign*1.5
        s.line(x,z,x+sg*t*.5,z,'D')
    s.line(x+sg*t*.5,sz-37,x+sg*t*.5,sz-34)
    s.line(x+sg*L*.5,sz-36.75,x+sg*L*.5,sz-34.25)
    s.line(x-sg*3,sz-35.5,x+sg*12.7,sz-35.5,'C')
s.line(640,sz,648,sz,'C')
s.line(779,sz,787,sz,'C')
# 两端轴承座相同。已标注总宽 262、底板厚 20、内孔和凸台半径，
# 不再列另一端的参考宽度、半径、底板厚度或内腔深度。
s.dim(670,757,sz,sz,sz+11,'174')
s.dim(757,779,sz,sz,sz+11,'44')
s.arrow(647,sz-54,656,sz-54)
s.arrow(681,sz-54,665,sz-54)
s.text(674,sz-50.8,'18',3.8)
# C—C 比例 1:2，左壁纸面宽 5 mm。
s.line(656,sz-54,665,sz-54,'D')
s.arrow(653,sz-65,665,sz-65)
s.line(665,sz-65,670,sz-65,'D')
s.arrow(686,sz-65,670,sz-65)
s.text(679,sz-61.8,'10',3.8)

# 图 2-52。只有一处局部放大，另注比例。图 9-7 示孔底为 120°。
s.circle(654,503.5,7,'D')
s.text(646,445,'2:1',4.7)
xf,zf=622,427
def detail_pt(a,z):
    return xf+a*2,zf+2*z
edge=[detail_pt(a,b) for a,b in [(24,6),(0,6),(0,rb),(L,rb),(L+tip,0),(L,-rb),(0,-rb),(0,-6)]]
wave_d=[detail_pt(u*.4,-6-.5*sin(pi*u/12)) for u in range(61)]
wave_d.extend(detail_pt(24+.48*sin(pi*u/12),-6+u*.25) for u in range(1,49))
s.poly(edge);s.poly(wave_d,'D')
hatch_poly(edge+wave_d[1:-1])
for z in (-3,3):
    s.line(*detail_pt(0,z),*detail_pt(t,z),'D')
s.line(*detail_pt(t,-3),*detail_pt(t,3))
s.line(*detail_pt(L,-rb),*detail_pt(L,rb))
s.line(*detail_pt(-1.8,0),*detail_pt(22,0),'C')
# 右端 D 向
view_title(713.5,425,'D')
s.dim(682.5,744.5,392-17,392-17,403,'124')
s.dim(645,682.5,392-77.5,392-17,403,'75')
for z in (-94,-145):s.line(704.5,392+z*.5,722.5,392+z*.5,'D')
port_axis(713.5,392,external=True)
s.vdim(392-47,392,713.5,779,798,'94')
s.vdim(392-72.5,392,713.5,779,812,'145')
radial(713.5,345,6,-15.6,9,-29,'M24×1.5-6H',3.9)
radial(713.5,319.5,4,-17.5,13.125,-29,'M16×1.5-6H',3.9)
s.arrow(671,369,679.5,369)
s.arrow(705,369,685.5,369)
s.text(697.5,372.4,'4×12',3.8)

# 孔系与工艺说明
s.text(718,289,'轴承座及端盖孔    前、后端同制',4.8)
table(618,281,[22,42,44,43,49],[
 ['轴线','轴承型号','孔位分角','孔分度圆','下箱每端孔数'],
 ['Ⅰ','6307','60°','Φ92','3'],
 ['Ⅱ','6309','60°','Φ112','3'],
 ['Ⅲ','6312','60°','Φ142','3']],9.5)
s.text(620,237,'各轴端盖螺孔同制。自分箱面向右为 0°，下半箱首孔方位角 210°。',3.8,'l')
s.text(620,229,'锥度 1:50，⌀8 为所配圆锥销的公称直径。俯视底板左下理论角为坐标原点。',3.8,'l')
s.text(620,221,'两销中心坐标（20，75）、（503，199），配对装配后铰制。',3.8,'l')
s.line(618,215,818,215,'D')
s.text(620,207,'技术要求',5.6,'l')
notes=[
'1  灰铸铁 HT200。毛坯清砂，粗加工后时效，去毛刺，清理内腔。',
'2  基准 A 为底面，B 为分箱面。分箱凸缘、内腔与箱壁在底板上居中。',
'3  上下箱体合装，紧固后配钻、铰锥销孔，在同一装夹中镗削三组座孔。',
'   各座孔轴线在 B 面内。每组前、后孔同轴度 Φ0.020，Ra 1.6。',
'   在 262 mm 长度内，三轴线对 A 及相邻轴线间的平行度公差均为 0.03 mm。',
'4  端盖螺孔合箱后每端每轴 6 孔均布。底孔深度不含钻尖，孔底留退刀余量。',
'   两侧轴承凸台及端盖配合端面 Ra 3.2，端面对座孔轴线垂直度 0.04。',
'5  分箱螺栓座 8 处，外圆 R13。自 B 面向下，左起四列高 61、61、80、80，前后同制。',
'   竖肋前后各3条，对准相应座孔轴线。吊耳共4处，关于两端壁对称。',
'6  右端两油孔均在宽度中面，螺纹贯通。密封座面刮平，Ra 3.2。',
'   放油孔入口与箱底局部修通，去除积油棱边，合箱后检查渗漏。',
'7  未注机加工尺寸按 GB/T 1804-m。铸造圆角与拔模斜度按铸造工艺确定。',
'   吊耳孔同高。箱壁外轮廓四角 R14。']
for i,t in enumerate(notes):s.text(620,195-8.95*i,t,3.95,'l')
s.save()
