"""题目 4，数据 1。两张低速级零件工作图，以 mm 为单位，以零件的标称值生成。

在同目录可导入 draw 后，运行 python parts.py。主图与 DXF 图框均 1:1；
移出剖面与局部细节使用独立倍率。采用齿轮工程制图的约定画法。
课程配合与精度依据《机械设计手册》第六版：
H1 PDF 307、309–311，H2 PDF 199、206、557、587、597、625、627、629、635、
642、644–646、648–650、652、656、665–666。附加几何公差与倒角为设计取值。
表 8.2-144 低速重载齿端修形：l≤0.1b+5，初选 l=4 mm，Δ=2Fβ（5级）=0.024 mm。
"""
from math import acos, atan, tan, pi, cos, sin, sqrt, radians, degrees, asin, floor, ceil
from draw import Sheet

MN = 2.5
Z3, Z4 = 23, 72
ALPHA = radians(20)
CENTRE = 120.0
BETA = acos(MN*(Z3+Z4)/(2*CENTRE))
AT = atan(tan(ALPHA)/cos(BETA))
# 齿轮轴沿装配 Y 方向的分段界面坐标，依次为左轴颈、齿轮2轴座、轴肩、
# 过渡段、齿轮3、右过渡段、轴肩、右轴颈。齿段单列直径并按轮齿规定画法处理。
Y = (-13.5,37,84,94,162.5,253.5,280.5,290.5,317.5)
DIAMS = (50,55,62,50,None,50,60,50)
SLOT = (38,83,16,6)
BORE, KEY_WIDTH, KEY_DEPTH = 70, 20, 4.9


def gear(z):
    d = MN*z/cos(BETA)
    z_equiv = z*(tan(AT)-AT)/(tan(ALPHA)-ALPHA)
    k = floor(z_equiv/9+1)
    wk = MN*cos(ALPHA)*(pi*(k-.5)+z*(tan(AT)-AT))
    b = Y[5]-Y[4] if z == Z3 else 86
    assert b > 1.015*wk*sin(atan(tan(BETA)*cos(AT)))
    return d, d+2*MN, d-2.5*MN, b, k, wk


def angle(beta):
    sec=round(degrees(beta)*3600)
    deg,sec=divmod(sec,3600)
    minute,sec=divmod(sec,60)
    return f'{deg}°{minute:02d}′{sec:02d}″'


def table(s,z):
    small = z==Z3
    d,da,df,b,k,w=gear(z)
    # 单项偏差按模数 2<m≤3.5、分度圆 50~125/125~280、齿宽80~160查手册6级表
    a,b1,c,e,f=(8.5,27,11,17,21) if small else (9,35,13,17,28)
    title='低速级小齿轮  z3' if small else '低速级大齿轮  z4'
    # 厚度按分度圆每侧减薄 0.070 mm。折为公法线平均减薄量 0.130 mm，
    # 取设计公差带 0.040 / 0.050 mm。侧隙需在实物配对后沿周向多点验收。
    assert round(.14*cos(BETA)*cos(ALPHA),3)==.130
    rows=[
        ('法向模数','mn','2.5'),('齿数','z',str(z)),
        ('法向压力角','αn','20°'),('齿顶高系数','ha*','1.00'),
        ('法向变位系数','xn','0'),('螺旋角','β',angle(BETA)),
        ('旋向','','左旋' if small else '右旋'),
        ('分度圆直径','d',f'{d:.3f}'),('齿根圆直径','df',f'{df:.3f}'),
        ('齿宽','b',f'{b:g}'),('中心距','a','120 ±0.0175'),
        ('配对图号、齿数','','BT41-04    72' if small else 'BT41-03    23'),
        ('精度等级','','6 级'),('单个齿距偏差','fpt',f'±{a/1000:g}'),
        ('齿距累积总偏差','Fp',f'{b1/1000:.3f}'),('齿廓总偏差','Fα',f'{c/1000:.3f}'),
        ('螺旋线总偏差','Fβ',f'{e/1000:.3f}'),('径向跳动','Fr',f'{f/1000:.3f}'),
        ('跨齿数','k',str(k)),('理论公法线长度','Wk',f'{w:.3f}'),
        ('公法线上、下偏差','Ebs / Ebi','-0.110 / -0.150' if small else '-0.105 / -0.155')]
    x,x1,x2,x3,y=422,482,516,574,400
    h=10.3
    y0=y-13-h*len(rows)
    s.rect(x,y0,x3-x,y-y0)
    s.text((x+x3)/2,y-6.5,title,5.3)
    y-=13
    for a in (x1,x2): s.line(a,y0,a,y,'D')
    for i,(k,v,t) in enumerate(rows):
        s.line(x,y,x3,y,'V' if i in (0,7,12,18) else 'F')
        s.text(x+3,y-h/2,k,4,'l')
        s.text((x1+x2)/2,y-h/2,v,4)
        s.text((x2+x3)/2,y-h/2,t,4.2)
        y-=h
    assert y0>155


def notes(s,x,y,lines,size=4.1,step=8.7):
    for i,t in enumerate(lines): s.text(x,y-step*i,t,size,'l')


def ra(s,x,y,t):
    s.poly([(x-2.7,y+4.7),(x,y),(x+5.4,y+9.4),(x+21,y+9.4)],'D')
    s.text(x+13,y+12.4,t,3.9)


def datum(s,x,y,name,up=False):
    d=1 if up else -1
    s.line(x-3,y,x+3,y,'V')
    s.line(x,y,x,y+9*d,'D')
    yc=y+14*d
    s.rect(x-5,yc-5,10,10,'D')
    s.text(x,yc,name,4.6)


def gdt(s,x,y,t,ref,kind='run'):
    """几何公差框。理论基准与待测要素由调用处引线指定。"""
    s.rect(x,y-5,46,10,'D')
    for i in (11,31): s.line(x+i,y-5,x+i,y+5,'D')
    if kind=='run':
        s.line(x+3,y-3,x+8,y+3,'D')
        s.poly([(x+5.1,y+2.0),(x+8,y+3),(x+7.7,y)],'D')
    if kind=='sym':
        for dy,w in ((2,2.6),(0,4),(-2,2.6)):
            s.line(x+5.5-w,y+dy,x+5.5+w,y+dy,'D')
    s.text(x+21,y,t,4.1)
    s.text(x+38.5,y,ref,4.1)


def lead(s,x0,y0,x1,y1,t,side=1,w=33):
    s.arrow(x1,y1,x0,y0)
    s.line(x1,y1,x1+side*w,y1,'D')
    s.text(x1+side*w/2,y1+3.5,t,4)


def linear(s,x1,x2,y,t):
    """只给出尺寸线与界限处的箭头，复用已画出的尺寸界线。"""
    mid=(x1+x2)/2
    s.arrow(mid,y,x1,y)
    s.arrow(mid,y,x2,y)
    s.text(mid,y+3.1,t,3.8)


def section_aa(s,cx,cy,m=2):
    """移出剖面。键槽朝向与正视图一致，沿轴向观察。"""
    R=DIAMS[1]*m/2
    w=SLOT[2]*m/2
    h=(DIAMS[1]/2-SLOT[3])*m
    cut=sqrt(R**2-w**2)
    a=degrees(asin(w/R))
    s.arc(cx,cy,R,a,360-a)
    s.poly([(cx+cut,cy-w),(cx+h,cy-w),(cx+h,cy+w),(cx+cut,cy+w)])
    # 45° 剖面线按圆及槽壁解析裁切。
    for b in range(-int(R*1.41),int(R*1.41),6):
        q=sqrt(2*R*R-b*b)
        x0,x1=(-b-q)/2,(-b+q)/2
        t0=max(h,-w-b); t1=min(x1,w-b)
        pieces=[(x0,t0),(t1,x1)] if t0<t1 else [(x0,x1)]
        for l,r in pieces: s.line(cx+l,cy+l+b,cx+r,cy+r+b,'F')
    s.line(cx-R-8,cy,cx+R+8,cy,'C')
    s.line(cx,cy-R-7,cx,cy+R+7,'C')
    s.text(cx,cy+R+15,'A－A   2 : 1',5.2)
    s.vdim(cy-w,cy+w,cx+cut,cx+cut,cx+R+17,'16 N9')
    s.dim(cx-R,cx+h,cy,cy-w,cy-R-15,'49  ( 0 / -0.20 )')
    gdt(s,cx+R+25,cy+30,'0.025','B','sym')
    s.poly([(cx+R+25,cy+30),(cx+R+17,cy+30),(cx+R+17,cy+w)],'D')
    s.vdim(cy-R,cy+R,cx,cx,cx-R-15,'Φ55 m6')
    datum(s,cx-R-15,cy-R-6,'B')
    s.line(cx-R-15,cy-R,cx-R-15,cy-R-6,'D')
    lead(s,cx+h,cy-w,cx+R+22,cy-33,'槽底 R0.3',1,28)
    s.text(cx,cy-R-26,'槽宽偏差  0 / -0.043',3.9)


def shaft():
    s=Sheet('03-中间轴','中间齿轮轴','BT41-03','A2','1:1','20CrMnTi')
    d,da,df,b,k,w=gear(Z3)
    L=Y[-1]-Y[0]
    x0=51; cy=282
    xx=[x0+v-Y[0] for v in Y]
    x0,x1,x2,x3,x4,x5,x6,x7,x8=xx
    slot0,slot1=[x0+v-Y[0] for v in SLOT[:2]]
    rs=[v/2 if v else da/2 for v in DIAMS]
    assert slot0-x1==x2-slot1==1 and L==331 and b==91
    s.line(x0-7,cy,x3+26,cy,'C')
    s.line(x3+36,cy,x8+8,cy,'C')
    # 两端轴颈、齿轮轴座、两轴肩与小齿轮两侧的过渡段
    for side in (-1,1):
        for i,r in enumerate(rs):
            xa,xb=xx[i],xx[i+1]
            c1=1 if i in (0,4) else 0
            c2=1 if i in (4,7) else 0
            y=cy+side*r
            s.line(xa+c1,y,xb-c2,y)
            if c1:s.line(xa,y-side*c1,xa+c1,y)
            if c2:s.line(xb,y-side*c2,xb-c2,y)
        s.line(x4,cy+side*d/2,x5,cy+side*d/2,'C')
        s.line(x4,cy+side*df/2,x5,cy+side*df/2,'F')
    for i,x in enumerate(xx):
        r=max(rs[max(0,i-1):i+1])
        if i in (0,4,5,8):r-=1
        s.line(x,cy-r,x,cy+r)
    # 左旋斜齿的三条方向线。
    for shift in [-6,0,6]:
        t=tan(BETA)*b/2
        s.line(x4,cy+shift-t,x5,cy+shift+t,'D')
    s.rect(slot0,cy-SLOT[2]/2,slot1-slot0,SLOT[2])
    xcut=(slot0+slot1)/2
    s.line(xcut,cy-36,xcut,cy+36,'C')
    for side in (-1,1):
        yy=cy+side*33
        s.line(xcut,yy-4,xcut,yy+4,'V')
        s.arrow(xcut-10,yy,xcut,yy)
        s.text(xcut-14,yy,'A',4.5)
    # 给出齿段距左端的位置。两过渡段长度均为参考尺寸，避免封闭尺寸链。
    for i,x in enumerate(xx):
        r=max(rs[max(0,i-1):i+1])
        s.line(x,cy+r,x,385 if i in (0,8) else 366 if i==4 else 347,'D')
    for i in range(8):
        label=f'{xx[i+1]-xx[i]:g}'
        if i in (3,5):label=f'({label})'
        if i in (1,4,7): label+=' ±0.05'
        linear(s,xx[i],xx[i+1],345,label)
    linear(s,x0,x4,364,f'{x4-x0:g} ±0.10')
    linear(s,x0,x8,383,f'{L:g} ±0.20')
    s.dim(slot0,slot1,cy-8,cy-8,230,'45 +0.20 / 0')
    s.dim(x0,slot0,cy-24,cy-8,210,'51.5 ±0.10')
    s.vdim(cy-25,cy+25,x0+1,x0+1,37,'Φ50 k6')
    s.vdim(cy-25,cy+25,x8-1,x8-1,394,'Φ50 k6')
    s.vdim(cy-da/2,cy+da/2,x5-1,x5-1,409,f'Φ{da:.3f} h8')
    for x,name in [(37,'C'),(394,'D')]:
        s.line(x,cy-25,x,cy-37,'D');datum(s,x,cy-37,name)
    for x,r,v in [(x0+11,25,'Ra0.8'),(x1+28,27.5,'Ra0.8'),
                  (x4+31,da/2,'Ra1.6'),(x7+4,25,'Ra0.8')]:
        ra(s,x,cy+r,v)
    lead(s,x0+.35,cy-24.35,x0+9,cy-40,'2×C1',1,22)
    lead(s,x5-.5,cy-da/2+.5,x5+6,cy-52,'2×C1',1,23)
    lead(s,x2+5,cy-31,x2+15,cy-61,'Φ62',1,20)
    lead(s,x6+5,cy-30,x6+15,cy-61,'Φ60',1,20)
    xg=x3+33
    s.vdim(cy-25,cy+25,xg,xg,xg,'2×Φ50')
    # 轮座与齿顶圆相对两轴颈公共轴线的径向圆跳动。
    gdt(s,x2-38,197,'0.010','C-D')
    s.arrow(x2-6,202,x2-6,cy-27.5)
    gdt(s,x4+23,215,'0.011','C-D')
    s.arrow(x4+48,220,x4+48,cy-da/2)
    s.circle(x4,cy-28,11,'D')
    s.poly([(x4,cy-39),(x4,224),(x4-7,217)],'D')
    s.text(x4-10,214,'E',4.6)
    section_aa(s,104,106)
    # E 处为过渡段到齿部下侧轮廓。用参考尺寸提示齿根与轴身的单边高差。
    ax=308; ay=139; sc=5
    s.text(308,169,'E   5 : 1',5.4)
    q=[(-14,0),(0,0),(0,26-da/2),(1,25-da/2),(15,25-da/2)]
    s.poly([(ax+u*sc,ay+v*sc) for u,v in q])
    root_y=ay+(25-df/2)*sc
    pitch_y=ay+(25-d/2)*sc
    s.line(ax,pitch_y,ax+15*sc,pitch_y,'C')
    s.line(ax,root_y,ax+15*sc,root_y,'F')
    lead(s,ax+2*sc,root_y,ax+6*sc,ay+14,'齿根圆',1,29)
    lead(s,ax-6*sc,ay,ax-8*sc,ay-29,'Φ50',-1,20)
    lead(s,ax+.5*sc,ay+(25.5-da/2)*sc,ax-2*sc,ay-44,'C1',-1,20)
    s.text(308,77,f'齿根至过渡段单边高差  ({(df-50)/2:.3f})',4.1)
    s.text(296,56,'两轴颈共同基准  C-D      键槽对称基准  B',4.3)
    s.text(296,43,'Φ50 k6   +0.018 / +0.002      Φ55 m6   +0.030 / +0.011',4.15)
    s.text(296,30,'齿顶圆 h8   0 / -0.046      键槽侧面 Ra1.6、底面 Ra3.2',4.15)
    table(s,Z3)
    s.text(422,158,'技术要求',5.2,'l')
    notes(s,422,145,[
        '1. 齿面和齿根渗碳淬火，非齿部防渗。',
        '2. 齿面 58～62 HRC，心部硬度不低于 30 HRC。',
        '3. 精加工后有效硬化层深度 0.375～0.500 mm。',
        '4. 齿向修形初选两端各长 4，端部线性修薄 0.024。',
        '5. 热处理后精磨齿面至 Ra0.8，未注表面 Ra6.3。',
        '6. B 型方头键槽。未注轴肩圆角 R0.5，去毛刺。',
        '7. 未注线性尺寸公差按 GB/T 1804-m。',
        '8. 按 GB/T 10095.1、10095.2（2008）6 级检验。',
        '9. 装配后最小法向侧隙 0.13，按圆周多点检验。',
        '10. 加工前复核滚、磨齿刀具在齿两端的越程。',
        '11. 齿向修形量须按负载试配的接触斑点确定。'],4.1,8.0)
    s.save()


def wheel():
    """低速级大齿轮，实心盘。主视轴向剖视，左视图按第一角法置于右边。"""
    s=Sheet('04-低速大齿轮','低速级大齿轮','BT41-04','A2','1:1','20CrMnTi')
    d,da,df,b,k,w=gear(Z4)
    R=da/2; r=BORE/2; q=KEY_WIDTH/2
    dx=sqrt(r*r-q*q); kh=r+KEY_DEPTH
    cen=252
    left,right=73,73+b
    # 轴向全剖。通过键槽中心，孔上表面取键槽顶，孔下表面取孔壁。
    l,rgt=left,right
    top,bottom=cen+R,cen-R
    ot,ob=cen+df/2,cen-df/2
    pt,pb=cen+d/2,cen-d/2
    it,ib=cen+kh,cen-r
    s.line(l-6,cen,rgt+12,cen,'C')
    s.line(l,pt,rgt,pt,'C');s.line(l,pb,rgt,pb,'C')
    s.line(l,ot,rgt,ot);s.line(l,ob,rgt,ob)
    s.poly([(l,it),(l,top-1.5),(l+1.5,top),(rgt-1.5,top),(rgt,top-1.5),(rgt,it),(l,it)])
    s.poly([(l,ib-1),(l,bottom+1.5),(l+1.5,bottom),(rgt-1.5,bottom),(rgt,bottom+1.5),(rgt,ib-1),(rgt-1,ib),(l+1,ib),(l,ib-1)])
    s.hatch(l,it,b,ot-it,5)
    # 45° 剖线在孔两侧倒角处裁切。
    h=ib-ob
    for j in range(1,ceil((b+h)/5)):
        t=j*5; a=max(0,t-h); c=min(t,b)
        a=max(a,(t-h+1)/2)
        if c>a:s.line(l+a,ob+t-a,l+c,ob+t-c,'F')
    # 俯视到外圆时有斜齿线，轴向全剖仍保留真实截面，旋向在参数表中明示。
    s.vdim(bottom,top,l+1.5,l+1.5,43,f'Φ{da:.3f} h8')
    s.dim(l,rgt,top-1.5,top-1.5,389,'86 ±0.10')
    s.vdim(ib,cen+r,l,l,58,'Φ70 H7')
    datum(s,58,ib-6,'A')
    s.line(58,ib,58,ib-6,'D')
    s.line(l,cen+r,rgt,cen+r,'H')
    ra(s,(l+rgt)/2-12,top,'Ra1.6')
    ra(s,l+8,ib,'Ra0.8')
    lead(s,l+1.0,top-.45,l-8,top+13,'2×C1.5',-1,26)
    lead(s,rgt-.5,ib-.5,rgt-11,ib+20,'2×C1',-1,17)
    # 右侧端视图与键槽
    front=285
    for rr,lay in ((R,'V'),(d/2,'C'),(df/2,'F')):
        s.circle(front,cen,rr,lay)
    s.line(front-R-9,cen,front+48,cen,'C')
    s.line(front+59,cen,front+R+11,cen,'C')
    s.line(front,cen-R-10,front,cen+55,'C')
    s.line(front,cen+68,front,cen+R+10,'C')
    a=degrees(asin(q/r))
    s.arc(front,cen,r,90+a,450-a)
    s.poly([(front-q,cen+dx),(front-q,it),(front+q,it),(front+q,cen+dx)])
    for v in (front-q,front+q):
        s.line(v,it,v,cen+62,'D')
        s.arrow(front,cen+60,v,cen+60)
    s.text(front,cen+64.6,'20 JS9',4.15)
    s.vdim(ib,it,front,front+q,front+55,'74.9  ( +0.20 / 0 )')
    # 键槽对称度框置于端视图上方，避开三个齿轮圆和径向圆跳动框。
    gdt(s,front+42,cen+99,'0.030','A','sym')
    s.poly([(front+q,cen+60),(front+32,cen+60),
            (front+32,cen+99),(front+42,cen+99)],'D')
    lead(s,front-q,it,front-30,cen+46,'R0.5',-1,20)
    # B-B 剖切面与视图标记
    for sg in [1,-1]:
        y=cen+sg*(R+8)
        s.line(front,y-4,front,y+4)
        s.arrow(front+13,y,front,y)
        s.text(front+18,y,'B',4.7)
    s.text(116,402,'B－B',5)
    # 齿顶圆径向圆跳动，轴向定位端面圆跳动
    gdt(s,front+83,cen+65,'0.014','A')
    dist=sqrt(88**2+60**2)
    s.arrow(front+88,cen+60,front+88*R/dist,cen+60*R/dist)
    gdt(s,rgt+12,cen-81,'0.014','A')
    s.arrow(rgt+12,cen-81,rgt,cen-81)
    table(s,Z4)
    # 表格右下为齿面和公法线检验条件
    s.text(422,158,'检验要求',5.3,'l')
    notes(s,422,146,[
        '1. 按 GB/T 10095.1、10095.2（2008）6 级检验。',
        '2. 以孔轴线 A 为回转基准，精加工后检验。',
        '3. 跨 9 齿量公法线，按上表极限偏差验收。',
        '4. 与 BT41-03 配对，实测最小法向侧隙 0.13。',
        '5. 轻载试转，检查整周各位置啮合及接触斑点。',
        '6. 轮齿应无裂纹、崩刃、烧伤和明显磕碰。'],4.05,11)
    s.text(42,111,'技术要求',5.3,'l')
    notes(s,42,98,[
        '1. 齿面及齿根渗碳淬火，非齿部防渗。齿面 58～62 HRC，心部≥30 HRC。',
        '2. 齿面 Ra0.8，定位端面 Ra1.6，其余未注表面 Ra6.3。',
        '3. 键槽两侧 Ra1.6，槽底 Ra3.2，槽角圆弧 R0.5。',
        '4. 以精加工内孔和端面定位，热处理后复查孔径及端面跳动。',
        '5. 未注线性尺寸公差按 GB/T 1804-m。去毛刺，锐边倒钝。',
        '6. 精加工后有效硬化层深度 0.375～0.500 mm，复验后清洗并涂防锈油。'],4.3,11)
    s.text(229,110,'公差明细     单位 mm',5.2,'l')
    x0=228;x1=395;y=99;rh=14
    s.rect(x0,y-rh*5,x1-x0,rh*5)
    for v in range(1,5):
        s.line(x0,y-rh*v,x1,y-rh*v,'D')
    for v in (299,347):s.line(v,y-rh*5,v,y,'D')
    for i,row in enumerate([('尺寸','上偏差','下偏差'),('Φ70 H7','+0.030','0'),('20 JS9','+0.026','-0.026'),('Φ186.895 h8','0','-0.072'),('键槽量高 74.9','+0.20','0')]):
        for x,t in zip((263,323,371),row):s.text(x,y-rh*(i+.5),t,4.4)
    s.save()


if __name__=='__main__':
    assert abs(gear(Z3)[0]+gear(Z4)[0]-2*CENTRE)<1e-8
    shaft()
    wheel()
