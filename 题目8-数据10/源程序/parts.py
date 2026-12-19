"""题目 8，数据编号 10。两张低速级零件工作图，以 mm 为单位，以零件的标称值生成。

在同目录可导入 draw 后，运行 python parts.py。主图与 DXF 图框均 1:1；
移出剖面与局部细节使用独立倍率。采用齿轮工程制图的约定画法。
课程配合与精度依据《机械设计手册》第六版：
H1 PDF 307、309–311，H2 PDF 199、206、557、625、627、629、635、
642、644–646、650、652，H3 PDF 363。附加几何公差、热处理、
齿厚偏差、倒角与轴向定位公差为设计取值。适用于题目8的卷扬机。
"""
from math import acos, atan, tan, pi, cos, sin, sqrt, radians, degrees, asin, floor, ceil
from draw import Sheet

import json
from pathlib import Path
case=json.loads(Path(__file__).with_name('复算结果.json').read_text(encoding='utf-8-sig'))
MN = case['l']['m']
Z3, Z4 = case['l']['z']
assert (Z3,Z4,MN,case['l']['a'],case['l']['b'])==(22,69,3,140,70)
ALPHA = radians(20)
CENTRE = float(case['l']['a'])
BETA = acos(MN*(Z3+Z4)/(2*CENTRE))
AT = atan(tan(ALPHA)/cos(BETA))
BB = atan(tan(BETA)*cos(AT))
# 齿轮轴沿装配 Y 方向的分段界面坐标，依次为左轴颈、齿轮2轴座、轴肩、
# 退刀、齿轮3、右过渡段、右轴颈。齿段单列直径并按轮齿规定画法处理。
Y = (-12.5, 39, 86, 96, 102.5, 177.5, 201.5, 226.5)
DIAMS = (45, 50, 56, 52, None, 54, 45)
SLOT = (39.5, 84.5, 14, 5.5)
BORE, KEY_WIDTH, KEY_DEPTH = 65, 18, 4.4
AXES = (120, 260)
BEARINGS = (0, 214)
GRADE = {Z3:(12,38,16,20,30), Z4:(13,50,18,21,40)}    # 单位 μm
EBS = {Z3:-0.120, Z4:-0.120}
EBI = {Z3:-0.160, Z4:-0.170}
AC_TOL = 0.030
JN_MIN = 0.15


def gear(z):
    d = MN*z/cos(BETA)
    z_equiv = z*(tan(AT)-AT)/(tan(ALPHA)-ALPHA)
    k = floor(z_equiv*ALPHA/pi+1)
    wk = MN*cos(ALPHA)*(pi*(k-.5)+z*(tan(AT)-AT))
    b = Y[5]-Y[4] if z == Z3 else 70
    assert b > 1.015*wk*sin(BB)
    return d, d+2*MN, d-2.5*MN, b, k, wk


def check_design():
    """H2 表 8.2-127。按公法线偏差预留中心距、齿轮误差及轴线偏差影响。"""
    assert AXES[1]-AXES[0] == CENTRE
    for i,z in enumerate((Z3,Z4)):
        assert all(abs(gear(z)[j]-case['l'][field][i])<1e-6 for j,field in enumerate(('ds','da','df')))
    assert case['keys'][2][1:5] == [DIAMS[1], SLOT[2], 9, SLOT[1]-SLOT[0]]
    assert case['keys'][3][1:5] == [BORE, KEY_WIDTH, 11, 63]
    assert Y[-1]-Y[0] == 239 and Y[4]+gear(Z3)[3]/2 == 140
    assert SLOT[0] > Y[1] and SLOT[1] < Y[2] and SLOT[1]-SLOT[0] == 45
    assert Y[2]-Y[1] == 47 and Y[7]-Y[6] == 25 and DIAMS[5] >= 54
    assert abs(gear(Z3)[0]+gear(Z4)[0]-2*CENTRE)<1e-8
    assert abs(gear(Z4)[1]-218.308)<.0005 and abs(gear(Z3)[1]-73.692)<.0005
    assert Y[1]-Y[0]+.05 < SLOT[0]-Y[0]-.05
    assert Y[2]-Y[0]-.10 > SLOT[1]-Y[0]+.25
    span = BEARINGS[1]-BEARINGS[0]
    parallel = min(.5*span*GRADE[z][3]/gear(z)[3] for z in (Z3,Z4))
    normal = 2*parallel
    c = cos(ALPHA)
    jn = sqrt(sum((GRADE[z][0]*cos(AT))**2+(GRADE[z][3]*c)**2 for z in (Z3,Z4))
              +(normal*sin(ALPHA))**2+(parallel*c)**2)/1000
    reserve = -sum(EBS.values())-2*AC_TOL*sin(ALPHA)-jn
    assert reserve >= JN_MIN
    print(f'计入误差后法向侧隙估算 {reserve:.3f} mm，仍需装配实测。')
    for z in (Z3,Z4):
        wk = gear(z)[5]
        # 标称模型每侧法向减薄量由分度圆切向退让的 0.070 mm 换算。
        assert EBI[z] < -.14*cos(BETA)*c < EBS[z]
        print(f'z={z}，跨 {gear(z)[4]} 齿，公法线极限尺寸 {wk+EBI[z]:.3f}～{wk+EBS[z]:.3f} mm')


def angle(beta):
    sec=round(degrees(beta)*3600)
    deg,sec=divmod(sec,3600)
    minute,sec=divmod(sec,60)
    return f'{deg}°{minute:02d}′{sec:02d}″'


def table(s,z):
    small = z==Z3
    d,da,df,b,k,w=gear(z)
    # 单项偏差按模数 2<m≤3.5、分度圆 50~125/125~280、齿宽40~80查手册7级表
    a,b1,c,e,f=GRADE[z]
    title='低速级小齿轮  z3' if small else '低速级大齿轮  z4'
    rows=[
        ('法向模数','mn','3'),('齿数','z',str(z)),
        ('法向压力角','αn','20°'),('齿顶高系数','ha*','1.00'),
        ('法向变位系数','xn','0'),('螺旋角','β',angle(BETA)),
        ('旋向','','左旋' if small else '右旋'),
        ('分度圆直径','d',f'{d:.3f}'),('齿根圆直径','df',f'{df:.3f}'),
        ('齿宽','b',f'{b:g}'),('中心距','a',f'{CENTRE:g} ±{AC_TOL:.3f}'),
        ('配对图号、齿数','','JY810-04    69' if small else 'JY810-03    22'),
        ('精度等级','','7 级'),('单个齿距偏差','fpt',f'±{a/1000:.3f}'),
        ('齿距累积总偏差','Fp',f'{b1/1000:.3f}'),('齿廓总偏差','Fα',f'{c/1000:.3f}'),
        ('螺旋线总偏差','Fβ',f'{e/1000:.3f}'),('径向跳动','Fr',f'{f/1000:.3f}'),
        ('跨齿数','k',str(k)),('理论公法线长度','Wk',f'{w:.3f}'),
        ('公法线上、下偏差','Ebs / Ebi',f'{EBS[z]:.3f} / {EBI[z]:.3f}')]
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
    s.vdim(cy-w,cy+w,cx+cut,cx+cut,cx+R+17,'14 N9')
    s.dim(cx-R,cx+h,cy,cy-w,cy-R-15,'44.5  ( 0 / -0.20 )')
    gdt(s,cx+R+25,cy+30,'0.025','B','sym')
    s.poly([(cx+R+25,cy+30),(cx+R+17,cy+30),(cx+R+17,cy+w)],'D')
    s.vdim(cy-R,cy+R,cx,cx,cx-R-15,'Φ50 m6')
    datum(s,cx-R-15,cy-R-6,'B')
    s.line(cx-R-15,cy-R,cx-R-15,cy-R-6,'D')
    lead(s,cx+h,cy-9,cx+R+22,cy-33,'槽底 R0.3',1,28)
    s.text(cx,cy-R-26,'槽宽偏差  0 / -0.043',3.9)


def shaft():
    s=Sheet('03-中间轴','中间齿轮轴','JY810-03','A2','1:1','40Cr')
    d,da,df,b,k,w=gear(Z3)
    L=Y[-1]-Y[0]
    x0=80; cy=282
    xx=[x0+v-Y[0] for v in Y]
    x0,x1,x2,x3,x4,x5,x6,x7=xx
    slot0,slot1=[x0+v-Y[0] for v in SLOT[:2]]
    rs=[v/2 if v else da/2 for v in DIAMS]
    s.line(x0-16,cy,x5+4,cy,'C')
    s.line(x5+13,cy,x7+16,cy,'C')
    # 两端轴颈、齿轮轴座及退刀段
    for side in (-1,1):
        for i,r in enumerate(rs):
            xa,xb=xx[i],xx[i+1]
            c1=1 if i in (0,4) else 0
            c2=1 if i in (4,6) else 0
            y=cy+side*r
            s.line(xa+c1,y,xb-c2,y)
            if c1:s.line(xa,y-side*c1,xa+c1,y)
            if c2:s.line(xb,y-side*c2,xb-c2,y)
        s.line(x4,cy+side*d/2,x5,cy+side*d/2,'C')
        s.line(x4,cy+side*df/2,x5,cy+side*df/2,'F')
    for i,x in enumerate(xx):
        r=max(([rs[i-1]] if i else [])+([rs[i]] if i<len(rs) else []))
        if i in (0,4,5,7):r-=1
        s.line(x,cy-r,x,cy+r)
    # 标出左右端倒角和斜齿方向。沿水平轴投影的左旋线向右上倾斜。
    for shift in [-6,0,6]:
        t=tan(BETA)*b/2
        s.line(x4,cy+shift-t,x5,cy+shift+t,'D')
    s.rect(slot0,cy-SLOT[2]/2,slot1-slot0,SLOT[2])
    # 移出剖面标记
    xcut=(slot0+slot1)/2
    s.line(xcut,cy-32,xcut,cy+32,'C')
    for side in (-1,1):
        yy=cy+side*30
        s.line(xcut,yy-4,xcut,yy+4,'V')
        s.arrow(xcut-10,yy,xcut,yy)
        s.text(xcut-14,yy,'A',4.5)
    # 左侧轴肩长度、右过渡段长度作参考尺寸，避免封闭尺寸链。
    for i,x in enumerate(xx):
        r=max(rs[max(0,i-1):i+1])
        s.line(x,cy+r,x,385 if i in (0,7) else 366 if i==4 else 347,'D')
    for i in (0,1,2,4,5,6):
        label=f'{xx[i+1]-xx[i]:g}'
        if i in (2,5):label=f'({label})'
        else:label += ' ±0.05'
        linear(s,xx[i],xx[i+1],345,label)
    linear(s,x0,x4,364,f'{x4-x0:g} ±0.10')
    linear(s,x0,x7,383,f'{L:g} ±0.20')
    s.dim(slot0,slot1,cy-7,cy-7,230,'45 +0.20 / 0')
    s.dim(x0,slot0,cy-22.5,cy-7,210,'52 ±0.05')
    s.vdim(cy-22.5,cy+22.5,x0,x0,56,'Φ45 k6')
    s.vdim(cy-22.5,cy+22.5,x7,x7,355,'Φ45 k6')
    s.vdim(cy-da/2,cy+da/2,x5-1,x5-1,390,f'Φ{da:.3f} h9')
    for x,name in [(56,'C'),(355,'D')]:
        s.line(x,cy-22.5,x,cy-33,'D');datum(s,x,cy-33,name)
    for x,r in [(x0+11,22.5),(x1+1.5,25),(x4+31,da/2),(x6+2,22.5)]:
        ra(s,x,cy+r,'Ra0.8')
    lead(s,x0+.35,cy-21.8,x0+9,cy-40,'2×C1',1,22)
    lead(s,x5-.5,cy-da/2+.5,x5+8,cy-52,'2×C1',1,23)
    s.vdim(cy-27,cy+27,x5+11,x5+11,x5+11,'Φ54 (+0.05/0)')
    # 轮座径向圆跳动与齿顶圆径向圆跳动
    gdt(s,x2-34,197,'0.015','C-D')
    s.arrow(x2-8,202,x2-8,cy-25)
    gdt(s,x4+10,215,'0.025','C-D')
    s.arrow(x4+35,220,x4+35,cy-da/2)
    # 主要配合尺寸与移出剖面
    s.circle(x3+2,cy-29,12,'D')
    s.poly([(x3+2,cy-41),(x3+2,223),(x3+8,217)],'D')
    s.text(x3+11,214,'E',4.6)
    section_aa(s,119,106)
    # 轴肩、退刀段放大，取下侧轮廓
    ax=296; ay=123; sc=5
    s.text(294,169,'E   5 : 1',5.4)
    q=[(-15.5,1),(-10,1),(-10,-2),(0,-2),(0,0),(6.5,0),(6.5,26-da/2+1),(7.5,26-da/2),(15,26-da/2)]
    s.poly([(ax+u*sc,ay+v*sc) for u,v in q])
    s.line(ax+6.5*sc,ay+(26-d/2)*sc,ax+15*sc,ay+(26-d/2)*sc,'C')
    s.line(ax+6.5*sc,ay+(26-df/2)*sc,ax+15*sc,ay+(26-df/2)*sc,'F')
    s.dim(ax,ax+6.5*sc,ay,ay,148,'6.5 ±0.10')
    lead(s,ax-29,ay-10,ax-42,ay-32,'Φ56',-1,23)
    lead(s,ax+17,ay,ax+6,ay-39,'Φ52',-1,21)
    s.text(296,61,f'跨 {k} 齿公法线极限尺寸   {w+EBI[Z3]:.3f} ～ {w+EBS[Z3]:.3f} mm',4.2)
    s.text(296,50,'两轴颈共同基准  C-D      键槽对称基准  B',4.3)
    s.text(296,39,'Φ45 k6   +0.018 / +0.002      Φ50 m6   +0.025 / +0.009',4.15)
    s.text(296,28,'齿顶圆 h9   0 / -0.074      键槽侧面 Ra1.6、底面 Ra3.2',4.15)
    table(s,Z3)
    s.text(422,158,'技术要求',5.2,'l')
    notes(s,422,145,[
        '1. 40Cr 调质，心部 241～286 HBW。',
        '2. 齿面感应淬火至齿根，齿面硬度 52～56 HRC。',
        '3. 热处理后精加工轴颈、配合面及齿面。',
        '4. 齿面 Ra0.8，未注表面 Ra6.3。',
        '5. 平键槽为 B 型方头，槽角 R0.3。',
        '6. 未注轴肩圆角 R0.5，锐边去毛刺。',
        '7. 未注线性尺寸公差按 GB/T 1804-m。',
        '8. 7 级按 GB/T 10095.1、10095.2（2008）检验。',
        '9. 装配后最小法向侧隙 0.15，按圆周多点检验。',
        '10. 加工前核实插齿及精加工刀具在 E 处的越程。'])
    s.save()


def wheel():
    """低速级大齿轮，实心盘。主视轴向剖视，左视图按第一角法置于右边。"""
    s=Sheet('04-低速大齿轮','低速级大齿轮','JY810-04','A2','1:1','40Cr')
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
    s.line(l-13,cen,rgt+12,cen,'C')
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
    s.vdim(bottom,top,l+1.5,l+1.5,43,f'Φ{da:.3f} h9')
    s.dim(l,rgt,top-1.5,top-1.5,389,'70 ±0.10')
    s.vdim(ib,cen+r,l,l,58,'Φ65 H7')
    datum(s,58,ib-6,'A')
    s.line(58,ib,58,ib-6,'D')
    s.line(l,cen+r,rgt,cen+r,'H')
    ra(s,(l+rgt)/2-12,top,'Ra1.6')
    ra(s,l+8,ib,'Ra0.8')
    lead(s,l+1.0,top-.45,l-8,top+13,'2×C1.5',-1,26)
    lead(s,rgt-.5,ib-.5,rgt-11,ib+20,'2×C1',-1,17)
    # 右侧端视图与键槽
    front=279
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
    s.text(front,cen+64.6,'18 JS9',4.15)
    s.vdim(ib,it,front,front+q,front+55,'69.4  ( +0.20 / 0 )')
    gdt(s,front+28,cen+60,'0.030','A','sym')
    s.line(front+q,cen+60,front+28,cen+60,'D')
    lead(s,front-q,it,front-30,cen+46,'R0.3',-1,20)
    # B-B 剖切面与视图标记
    for sg in [1,-1]:
        y=cen+sg*(R+8)
        s.line(front,y-4,front,y+4)
        s.arrow(front+13,y,front,y)
        s.text(front+18,y,'B',4.7)
    s.text(108,402,'B－B',5)
    # 齿顶圆径向圆跳动，轴向定位端面圆跳动
    gdt(s,front+76,cen+134,'0.035','A')
    off=sqrt(R*R-81**2)
    s.arrow(front+81,cen+129,front+81,cen+off)
    gdt(s,rgt+12,cen-93,'0.025','A')
    s.arrow(rgt+12,cen-93,rgt,cen-93)
    table(s,Z4)
    # 表格右下为齿面和公法线检验条件
    s.text(422,158,'检验要求',5.3,'l')
    notes(s,422,146,[
        '1. 按 GB/T 10095.1、10095.2（2008）7 级检验。',
        '2. 以孔轴线 A 为回转基准，精加工后检验。',
        f'3. 跨 {k} 齿量公法线，极限尺寸 {w+EBI[Z4]:.3f}～{w+EBS[Z4]:.3f} mm。',
        '4. 与 JY810-03 配对，实测最小法向侧隙 0.15。',
        '5. 轻载试转，检查整周各位置啮合及接触斑点。',
        '6. 轮齿应无裂纹、崩刃、烧伤和明显磕碰。'],4.05,11)
    s.text(42,111,'技术要求',5.3,'l')
    notes(s,42,98,[
        '1. 40Cr 调质，心部 241～286 HBW，感应淬火至齿根，齿面 48～52 HRC。',
        '2. 齿面 Ra0.8，定位端面 Ra1.6，其余未注表面 Ra6.3。',
        '3. 键槽两侧 Ra1.6，槽底 Ra3.2，槽角圆弧 R0.3。',
        '4. 以精加工内孔和端面定位，热处理后复查孔径及端面跳动。',
        '5. 未注线性尺寸公差按 GB/T 1804-m。去毛刺，锐边倒钝。',
        '6. 与低速轴配装前清洗，齿面和配合面涂防锈油。'],4.3,11)
    s.text(229,110,'公差明细     单位 mm',5.2,'l')
    x0=228;x1=395;y=99;rh=14
    s.rect(x0,y-rh*5,x1-x0,rh*5)
    for v in range(1,5):
        s.line(x0,y-rh*v,x1,y-rh*v,'D')
    for v in (299,347):s.line(v,y-rh*5,v,y,'D')
    for i,row in enumerate([('尺寸','上偏差','下偏差'),('Φ65 H7','+0.030','0'),('18 JS9','+0.0215','-0.0215'),('Φ218.308 h9','0','-0.115'),('键槽量高 69.4','+0.20','0')]):
        for x,t in zip((263,323,371),row):s.text(x,y-rh*(i+.5),t,4.4)
    s.save()


if __name__=='__main__':
    check_design()
    shaft()
    wheel()

