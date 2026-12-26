"""题目 3，数据 1。两张低速级零件工作图，以 mm 为单位，以零件的标称值生成。

在同目录可导入 draw 后，运行 python parts.py。主图与 DXF 图框均 1:1；
移出断面与局部放大图使用独立倍率。采用齿轮工程制图的约定画法。
视图选择按 D15 PDF 84～85，轴线水平。轴槽朝前，端视会受台阶遮挡，
换用过键槽的移出断面。轮件沿键槽作轴向全剖，用左视图表达槽与孔的关系。
图 2-35、2-43、2-51、2-52、4-1、11-1 的画法与本题几何值分开。
课程配合与精度依据《机械设计手册》第六版：
H1 PDF 307、309–311，H2 PDF 199、206、557、625、627、629、635、
642、644–646、650、652、665–666。附加几何公差、热处理与倒角为设计取值。
"""
from math import acos, atan, tan, pi, cos, sin, sqrt, radians, degrees, asin, floor, ceil
from draw import Sheet

MN = 3.0
Z3, Z4 = 23, 68
ALPHA = radians(20)
CENTRE = 140.0
BETA = acos(MN*(Z3+Z4)/(2*CENTRE))
AT = atan(tan(ALPHA)/cos(BETA))
# 齿轮轴沿装配 Y 方向的分段界面坐标，依次为左轴颈、齿轮2轴座、轴肩、
# 退刀、齿轮3、右过渡段、右轴颈。齿段单列直径并按轮齿规定画法处理。
Y = (-12.5, 39, 86, 96, 102.5, 177.5, 201.5, 226.5)
DIAMS = (45, 50, 56, 52, None, 54, 45)
SLOT = (39.5, 84.5, 14, 5.5)
BORE, KEY_WIDTH, KEY_DEPTH = 65, 18, 4.4


def gear(z):
    d = MN*z/cos(BETA)
    z_equiv = z*(tan(AT)-AT)/(tan(ALPHA)-ALPHA)
    k = floor(z_equiv/9+1)
    wk = MN*cos(ALPHA)*(pi*(k-.5)+z*(tan(AT)-AT))
    b = Y[5]-Y[4] if z == Z3 else 70
    assert b > 1.015*wk*sin(BETA)
    return d, d+2*MN, d-2.5*MN, b, k, wk


def angle(beta):
    sec=round(degrees(beta)*3600)
    deg,sec=divmod(sec,3600)
    minute,sec=divmod(sec,60)
    return f'{deg}°{minute:02d}′{sec:02d}″'


def table(s,z):
    small = z==Z3
    d,da,df,b,k,w=gear(z)
    # 单项偏差按模数 2<m≤3.5、分度圆 50~125/125~280、齿宽40~80查手册7级表
    a,b1,c,e,f=(12,38,16,20,30) if small else (13,50,18,21,40)
    # 《机械制图手册》第六版表 5-3，在标题栏附近用括号内的基本符号统注。
    ra(s,531,70,'Ra 6.3')
    s.text(556,75,'(',6);s.text(573,75,')',6)
    s.poly([(560,75),(562.89,70),(568.95,80.5)],'D')
    title='低速级小齿轮  z3' if small else '低速级大齿轮  z4'
    rows=[
        ('法向模数','mn','3'),('齿数','z',str(z)),
        ('法向压力角','αn','20°'),('齿顶高系数','ha*','1.00'),
        ('顶隙系数','c*','0.25'),('法向变位系数','xn','0'),('螺旋角','β',angle(BETA)),
        ('旋向','','左旋' if small else '右旋'),
        ('分度圆直径','d',f'{d:.3f}'),('齿根圆直径','df',f'{df:.3f}'),
        ('齿宽','b',f'{b:g}'),('中心距','a','140 ±0.030'),
        ('配对图号、齿数','','BT31-04    68' if small else 'BT31-03    23'),
        ('精度等级','','7 级'),('单个齿距偏差','fpt',f'±{a/1000:.3f}'),
        ('齿距累积总偏差','Fp',f'{b1/1000:.3f}'),('齿廓总偏差','Fα',f'{c/1000:.3f}'),
        ('螺旋线总偏差','Fβ',f'{e/1000:.3f}'),('径向跳动','Fr',f'{f/1000:.3f}'),
        ('跨齿数','k',str(k)),('理论公法线长度','Wk',f'{w:.3f}'),
        ('公法线极限偏差','Ebs、Ebi',('','-0.120','-0.160' if small else '-0.170'))]
    x,x1,x2,x3,y=422,482,516,574,397
    h=9.05
    y0=y-13-h*len(rows)
    s.rect(x,y0,x3-x,y-y0)
    s.text((x+x3)/2,y-6.5,title,5.3)
    y-=13
    for a in (x1,x2): s.line(a,y0,a,y,'D')
    for i,(k,v,t) in enumerate(rows):
        s.line(x,y,x3,y,'V' if i in (0,8,13,19) else 'F')
        s.text(x+3,y-h/2,k,4,'l')
        # 第 272 页表 11-2。角标与正文分开排字。
        if v in ('mn','αn','ha*','xn','df','fpt','Fp','Fα','Fβ','Fr','Wk','c*'):
            center=(x1+x2)/2; yy=y-h/2
            s.text(center-1.3,yy,v[0],4.25)
            idx=v[1:].rstrip('*')
            if idx:s.text(center+1.7,yy-1.2,idx,3)
            if v.endswith('*'):s.text(center+1.7,yy+1.6,'*',3.3)
        else:s.text((x1+x2)/2,y-h/2,v,4)
        if isinstance(t,tuple):s.stacked((x2+x3)/2,y-h/2,*t,h=4.45)
        else:s.text((x2+x3)/2,y-h/2,t,4.2)
        y-=h
    assert y0>155


def notes(s,x,y,lines,size=4.1,step=8.7):
    for i,t in enumerate(lines): s.text(x,y-step*i,t,size,'l')


def ra(s,x,y,t,turn=False):
    """表5-2、表5-3，h=3.5，H1=5，H2=10.5，去除材料。"""
    half=5/sqrt(3)
    def p(i,j):return (x-j,y+i) if turn else (x+i,y+j)
    s.poly([p(-half,5),p(0,0),p(10.5/sqrt(3),10.5),p(20.5,10.5)],'D')
    s.line(*p(-half,5),*p(half,5),'D')
    t='Ra '+t[2:].strip()
    s.text(*p(13.4,6.3),t,4.55,'c',90 if turn else 0)


def datum(s,x,y,name,up=False):
    d=1 if up else -1
    # 图 7-17。三角形底边与尺寸延长线重合，方框避开相邻齿顶圆界线。
    s.poly([(x-2.4,y),(x+2.4,y),(x,y+2.8*d)],'D',True)
    s.line(x,y+2.8*d,x,y+5*d,'D')
    yc=y+9*d
    s.rect(x-4,yc-4,8,8,'D')
    s.text(x,yc,name,4.6)


def gdt(s,x,y,t,ref,kind='run'):
    """几何公差框。理论基准与待测要素由调用处引线指定。"""
    s.rect(x,y-5,46,10,'D')
    for i in (11,31): s.line(x+i,y-5,x+i,y+5,'D')
    if kind=='run':
        # 圆跳动符号按手册第 152、153 页，单个实心斜箭头。
        s.arrow(x+4.2,y-3.8,x+6.8,y+3.8,half=.69)
    if kind=='sym':
        for dy,w in ((2,2.6),(0,4),(-2,2.6)):
            s.line(x+5.5-w,y+dy,x+5.5+w,y+dy,'D')
    s.text(x+21,y,t,4.1)
    s.text(x+38.5,y,ref,4.1)


def lead(s,x0,y0,x1,y1,t,side=1,w=33):
    s.arrow(x1,y1,x0,y0)
    s.line(x1,y1,x1+side*w,y1,'D')
    s.text(x1+side*w/2,y1+3.5,t,4)


def bevel(s,x0,y0,x1,y1,t,side):
    # 每端独立标注 45° 倒角。斜边延长至水平基准线。
    assert abs(abs(x0-x1)-abs(y0-y1))<1.e-7
    w=12 if t=='C1' else 17
    s.poly([(x0,y0),(x1,y1),(x1+side*w,y1)],'D')
    s.text(x1+.5*side*w,y1+3.3,t,4.1)


def slot_radius(s,xc,yc,scale,ex,ey,outer,side):
    # 两侧取同一圆角。按表 5.3-4 选 0.30，极限 0.25、0.40。
    # 引线过圆心。轴槽箭头由凹侧指向轮廓，轮毂槽由材料侧指向轮廓。
    f=0.30*scale/sqrt((ex-xc)**2+(ey-yc)**2)
    if not outer:f=-f
    px,py=xc+f*(ex-xc),yc+f*(ey-yc)
    assert px<xc and py>yc
    s.arrow(ex,ey,px,py)
    s.line(ex,ey,ex+side*24,ey,'D')
    s.stacked(ex+side*12,ey+4.3,'R0.3','+0.10','-0.05',h=4.3)


def linear(s,x1,x2,y,t):
    """只给出尺寸线与界限处的箭头，复用已画出的尺寸界线。"""
    mid=(x1+x2)/2
    s.arrow(mid,y,x1,y)
    s.arrow(mid,y,x2,y)
    s.text(mid,y+3.1,t,3.8)


def detail_tag(s,x,y,r,tx,ty,number):
    """图2-51。细实线从圈缘引出，罗马数字下画基准线。"""
    dx,dy=tx-x,ty-y
    m=r/sqrt(dx*dx+dy*dy)
    s.circle(x,y,r,'D')
    side=1 if dx>0 else -1
    s.poly([(x+dx*m,y+dy*m),(tx,ty),(tx+10*side,ty)],'D')
    s.text(tx+5*side,ty+3.8,number,5.4)


def detail_heading(s,x,y,number,scale):
    s.line(x-10,y,x+10,y,'D')
    s.text(x,y+4.5,number,5.4)
    s.text(x,y-4.5,f'{scale} : 1',5.4)


def lip_detail(s,x,y,lip,scale=10):
    """槽左上角及轴肩在局部同向放大。括号内为由位置尺寸推得的参考值。"""
    half=lip*scale/2
    shoulder,slot=x-half,x+half
    detail_heading(s,x,169,'I',scale)
    radius=2.2*scale
    s.circle(x,y,radius,'D')
    h=sqrt(radius**2-half**2)
    s.line(shoulder,y-h,shoulder,y+h)
    s.poly([(slot,y-h),(slot,y),(x+radius,y)])
    for v in (slot,shoulder):
        s.line(v,y-h,v,y-35,'D')
    # 图 3-21、3-22。小间距箭头移外，括号内仅给参考尺寸，不加入公差链。
    s.arrow(shoulder-13,y-33,shoulder,y-33)
    s.line(shoulder,y-33,slot,y-33,'D')
    s.arrow(slot+17,y-33,slot,y-33)
    s.text(slot+9,y-29.5,f'({lip:g})',4.1)


def section_aa(s,cx,cy,m=2):
    """移出剖面。键槽朝向与正视图一致，沿轴向观察。"""
    R=DIAMS[1]*m/2
    w=SLOT[2]*m/2
    h=(DIAMS[1]/2-SLOT[3])*m
    cut=sqrt(R**2-w**2)
    a=degrees(asin(w/R))
    s.arc(cx,cy,R,a,360-a)
    rf=.30*m
    s.line(cx+h,cy-w+rf,cx+h,cy+w-rf)
    for sign in [-1,1]:
        s.line(cx+h+rf,cy+sign*w,cx+cut,cy+sign*w)
        s.arc(cx+h+rf,cy+sign*(w-rf),rf,90 if sign>0 else 180,180 if sign>0 else 270)
    # 45° 剖面线按圆及槽壁解析裁切。
    for b in range(-int(R*1.41),int(R*1.41),6):
        q=sqrt(2*R*R-b*b)
        x0,x1=(-b-q)/2,(-b+q)/2
        t0=max(h,-w-b); t1=min(x1,w-b)
        pieces=[(x0,t0),(t1,x1)] if t0<t1 else [(x0,x1)]
        for l,r in pieces: s.line(cx+l,cy+l+b,cx+r,cy+r+b,'F')
    s.line(cx-R-4,cy,cx+R+4,cy,'C')
    s.line(cx,cy-R-3,cx,cy+R+4,'C')
    detail_heading(s,cx,cy+R+13,'A—A',m)
    xa=cx+R+19
    for sy in (-1,1):
        s.line(cx+cut,cy+sy*w,xa+2,cy+sy*w,'D')
        if sy<0:s.arrow(xa,cy,xa,cy-w)
        else:s.line(xa,cy,xa,cy+w,'D')
    s.stacked(xa-4.2,cy,'14 N9','0','-0.043',90,h=3.85,kind='both')
    s.tolerance(cx-R,cx+h,cy,cy-w,cy-R-16,'44.5','0','-0.20',ratio=m)
    gdt(s,cx+R+25,cy+30,'0.025','B','sym')
    # 图 7-6，公差框指引线沿槽宽尺寸线引至尺寸界线。
    s.line(cx+R+25,cy+30,xa,cy+30,'D')
    s.arrow(xa,cy+30,xa,cy+w)
    s.vdim(cy-R,cy+R,cx,cx,cx-R-15,'Φ50 m6')
    datum(s,cx-R-15,cy-R,'B')
    slot_radius(s,cx+h+rf,cy+w-rf,m,cx+72,cy-32,False,1)



def shaft():
    s=Sheet('03-中间轴','中间轴（低速级齿轮轴）','BT31-03','A2','1:1','40Cr')
    d,da,df,b,k,w=gear(Z3)
    L=Y[-1]-Y[0]
    x0=80; cy=282
    xx=[x0+v-Y[0] for v in Y]
    x0,x1,x2,x3,x4,x5,x6,x7=xx
    slot0,slot1=[x0+v-Y[0] for v in SLOT[:2]]
    rs=[v/2 if v else da/2 for v in DIAMS]
    s.line(x0-5,cy,x5+8,cy,'C')
    s.line(x5+17,cy,x7+5,cy,'C')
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
    # 第 273 页图 11-1b，在轴线一侧绘三根细实线表示左旋齿向。
    for shift in [11,14.6,18.2]:
        t=tan(BETA)*b/2
        s.line(x4,cy+shift-t,x5,cy+shift+t,'F')
    s.rect(slot0,cy-SLOT[2]/2,slot1-slot0,SLOT[2])
    # D15 图2-51。槽起点贴近轮座台阶，按原尺寸引向同向放大图。
    assert abs(slot0-x1-.5)<1.e-6 and abs(x2-slot1-1.5)<1.e-6
    detail_tag(s,(x1+slot0)/2,cy+SLOT[2]/2,2.2,119,296,'I')
    # 移出断面标记。投影向右，断面槽口也位于右侧。
    xcut=slot0+16
    # 第44、46页图2-35、2-43。布置在剖切线延长线上，保留字母对应倍率。
    for side in (-1,1):
        yy=cy+side*35
        s.line(xcut,cy+side*28,xcut,yy,'V')
        s.arrow(xcut,yy,xcut+8,yy,half=.6)
        s.text(xcut-4,cy+side*31.5,'A',4.5)
    # 轴向尺寸按装配坐标链与总长给出。右过渡段为参考尺寸，避免封闭链。
    for i,x in enumerate(xx):
        r=max(rs[max(0,i-1):i+1])
        s.line(x,cy+r,x,385 if i in (0,7) else 366 if i==4 else 347,'D')
    for i in (1,2,4,6):
        label=f'{xx[i+1]-xx[i]:g}'
        linear(s,xx[i],xx[i+1],345,label)
    # 在左轴颈、右过渡段留开口，51.5、24由其余尺寸推得。
    linear(s,x0,x4,364,f'{x4-x0:g} ±0.10')
    linear(s,x0,x7,383,f'{L:g} ±0.20')
    # §10.1.4.1 第2条和附表6-1，45 H14 的 IT14 为 0.62 mm。
    s.tolerance(slot0,slot1,cy-7,cy-7,230,'45','+0.62','0')
    s.dim(x0,slot0,cy-22.5,cy-7,210,'52 ±0.10')
    s.vdim(cy-22.5,cy+22.5,x0,x0,56,'Φ45 k6')
    s.vdim(cy-22.5,cy+22.5,x7,x7,355,'Φ45 k6')
    s.vdim(cy-da/2,cy+da/2,x5-1,x5-1,396,f'Φ{da:.3f} h9')
    for x,name in [(56,'C'),(355,'D')]:
        datum(s,x,cy-22.5,name)
    for x,r in [(x0+11,22.5),(x1+25,25),(x4+31,da/2),(x6+3.65,22.5)]:
        ra(s,x,cy+r,'Ra0.8')
    # 第 68 页图 3-34a。45° 倒角引出线与斜边共线。
    bevel(s,x0,cy-21.5,x0-10,cy-11.5,'C1',-1)
    bevel(s,x7,cy-21.5,x7+12,cy-9.5,'C1',1)
    bevel(s,x4+1,cy-da/2,x4+13,cy-da/2-12,'C1',1)
    bevel(s,x5-1,cy-da/2,x5-13,cy-da/2-12,'C1',-1)
    s.vdim(cy-27,cy+27,x5+15,x5+15,x5+15,'Φ54')
    # 轮座径向圆跳动与齿顶圆径向圆跳动
    gdt(s,82.5,241,'0.015','C-D')
    s.line(128.5,241,163,241,'D');s.arrow(163,241,163,cy-25)
    gdt(s,181,212,'0.025','C-D')
    s.line(227,212,232,212,'D');s.arrow(232,212,232,cy-da/2)
    # 主要配合尺寸与移出剖面
    detail_tag(s,x3+1,cy-29,15,195,224,'II')
    lip_detail(s,51,116,slot0-x1)
    section_aa(s,xcut,106)
    # 轴肩、退刀段放大，取下侧轮廓
    ax=340; ay=135; sc=5
    detail_heading(s,340,183,'II',sc)
    q=[(-12,1),(-10,1),(-10,-2),(0,-2),(0,0),(6.5,0),(6.5,26-da/2+1),(7.5,26-da/2),(12,26-da/2)]
    # 放大图按未注轴肩 R0.5 画出内圆角，保留两侧直边及齿端 C1。
    def pt(u,v): return (ax+sc*u,ay+sc*v)
    s.line(*pt(-12,1),*pt(-10.5,1))
    s.arc(*pt(-10.5,.5),.5*sc,0,90)
    s.poly([pt(-10,.5),pt(-10,-2),pt(0,-2),pt(0,-.5)])
    s.arc(*pt(.5,-.5),.5*sc,90,180)
    s.line(*pt(.5,0),*pt(6,0))
    s.arc(*pt(6,-.5),.5*sc,0,90)
    s.poly([pt(6.5,-.5)]+[pt(u,v) for u,v in q[6:]])
    s.line(ax+6.5*sc,ay+(26-d/2)*sc,ax+12*sc,ay+(26-d/2)*sc,'C')
    s.line(ax+6.5*sc,ay+(26-df/2)*sc,ax+12*sc,ay+(26-df/2)*sc,'F')
    s.dim(ax,ax+6.5*sc,ay,ay,159,'6.5×Φ52')
    lead(s,ax-29,ay-10,ax-42,ay-32,'Φ56',-1,21)

    s.line(217,57,387,57,'D')
    s.line(217,34,387,34,'D')
    for u in (217,271,307,348,387):s.line(u,34,u,57,'D')
    for i,row in enumerate([('配合尺寸','Φ45 k6','Φ50 m6','Φ76.769 h9'),('上偏差','+0.018','+0.025','0'),('下偏差','+0.002','+0.009','-0.074')]):
        for u,t in zip((244,289,327.5,367.5),row):s.text(u,53.2-7.65*i,t,4.1)
    for y in (41.67,49.33):s.line(217,y,387,y,'D')
    s.text(302,24,'两轴颈共同基准 C-D    键槽侧面 Ra1.6、槽底 Ra3.2',4.2)

    table(s,Z3)
    s.text(422,172,'技术要求',5.2,'l')
    notes(s,422,160,[
        '1. 40Cr 调质，心部 241～286 HBW。',
        '2. 齿面感应淬火至齿根，齿面硬度 52～56 HRC。',
        '3. 热处理后精加工轴颈、配合面及齿面。',
        '4. 齿面 Ra0.8。',
        '5. 平键槽与 B 型平键配用。',
        '6. 未注轴肩圆角 R0.5，锐边去毛刺。',
        '7. 未注线性尺寸公差按 GB/T 1804-m。',
        '8. 7 级按 GB/T 10095.1、10095.2（2008）检验。',
        '9. 装配后最小法向侧隙 0.15，按圆周多点检验。',
        '10. 齿端退刀段精加工后不得留有毛刺。'],4.05,7.7)
    s.save()


def wheel():
    """低速级大齿轮，实心盘。主视轴向剖视，左视图按第一角法置于右边。"""
    s=Sheet('04-低速大齿轮','低速级大齿轮','BT31-04','A2','1:1','40Cr')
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
    s.line(l-5,cen,rgt+5,cen,'C')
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
    # B—B 中剖切面后方可见的键槽侧壁不剖。内孔 C1 倒角与两侧壁相交。
    edge=cen+sqrt((r+1)**2-q**2)
    s.poly([(l,it),(l,edge),(l+1,cen+dx),(rgt-1,cen+dx),(rgt,edge),(rgt,it)])


    ra(s,(l+rgt)/2+4,top,'Ra1.6')
    ra(s,l+26,ib,'Ra0.8')
    # 定位端面用同一符号旋转 90°。图3-34a 采用两侧孔口共用的一条倒角引线。
    ra(s,l,cen+72,'Ra1.6',turn=True)
    bevel(s,l+1.5,top,l+13.5,top+12,'C1.5',1)
    bevel(s,rgt-1.5,bottom,rgt-13.5,bottom-12,'C1.5',-1)
    s.poly([(l+1,ib),(l+18,ib+17),(rgt-18,ib+17),(rgt-1,ib)],'D')
    s.text((l+rgt)/2,ib+20.5,'C1',4.1)
    # 第一角法。左视图置右，两图沿同一水平中心线对正。
    front=279
    for rr,lay in ((R,'V'),(d/2,'C'),(df/2,'F')):
        s.circle(front,cen,rr,lay)
    s.line(front-R-5,cen,front+45,cen,'C')
    s.line(front+59,cen,front+R+5,cen,'C')
    s.line(front,cen-R-4,front,cen-61,'C')
    s.line(front,cen-51,front,cen+55,'C')
    s.dim(front-r,front+r,cen,cen,cen-58,'Φ65 H7')
    u=front+r;v=cen-58
    s.poly([(u,v-3),(u,v+3),(u+4,v)],'D',True)
    s.line(u+4,v,u+9,v,'D');s.rect(u+9,v-5,10,10,'D')
    s.text(u+14,v,'A',4.6)
    s.line(front,cen+68,front,cen+R+4,'C')
    a=degrees(asin(q/r))
    s.arc(front,cen,r,90+a,450-a)
    # 端视图中内孔倒角的外圆弧也在槽口处中断。
    eangle=degrees(asin(q/(r+1)))
    s.arc(front,cen,r+1,90+eangle,450-eangle)
    rf=.30
    s.line(front-q+rf,it,front+q-rf,it)
    for sign in [-1,1]:
        s.line(front+sign*q,cen+dx,front+sign*q,it-rf)
        s.arc(front+sign*(q-rf),it-rf,rf,90 if sign<0 else 0,180 if sign<0 else 90)
    # 图2-52。仅一个放大部位，圆角公差仅在10:1局部放大图标注。
    sc=10
    s.circle(front-q+rf,it-rf,2.3,'D')
    ux,uy=195,361
    s.text(ux,397,'10 : 1',5.4)
    outer=2.3*sc
    s.circle(ux,uy,outer,'D')
    rad=rf*sc
    tangent=sqrt(outer**2-rad**2)
    s.line(ux-rad,uy-tangent,ux-rad,uy)
    s.arc(ux,uy,rad,90,180)
    s.line(ux,uy+rad,ux+tangent,uy+rad)
    slot_radius(s,ux,uy,sc,172,378,True,-1)
    for v in (front-q,front+q):
        s.line(v,it+(3.3 if v<front else 1.0),v,cen+62,'D')
        if v<front:s.arrow(front,cen+60,v,cen+60)
        else:s.line(front,cen+60,v,cen+60,'D')
    s.text(front,cen+64.6,'18 JS9',4.15)
    s.tolerance(ib,it,front,front+q+1.0,front+55,'69.4','+0.20','0',vertical=True)
    gdt(s,front+30,cen+60,'0.030','A','sym')
    s.arrow(front+30,cen+60,front+q,cen+60)
    # B-B 剖切面与视图标记
    for sg in [1,-1]:
        y=cen+sg*(R+8)
        s.line(front,y-4,front,y+4)
        # 图2-32b。剖切线通过毂槽和孔的中心，按第一角投影向左观察。
        s.arrow(front,y+sg*4,front-9,y+sg*4,half=.6)
        s.text(front+5,y,'B',4.7)
    s.text(108,402,'B—B',5.4)
    # 齿顶圆径向圆跳动，轴向定位端面圆跳动
    gdt(s,front+76,cen+129,'0.035','A')
    s.line(front+76,cen+129,front+67,cen+129,'D')
    rr=sqrt(67**2+129**2);s.arrow(front+67,cen+129,front+67*R/rr,cen+129*R/rr)
    gdt(s,55,129,'0.025','A')
    s.poly([(55,129),(51,129),(51,166)],'D');s.arrow(51,166,l,166)
    table(s,Z4)
    # 表格右下为齿面和公法线检验条件
    s.text(422,172,'检验要求',5.3,'l')
    notes(s,422,159,[
        '1. 按 GB/T 10095.1、10095.2（2008）7 级检验。',
        '2. 以孔轴线 A 为回转基准，精加工后检验。',
        '3. 跨 9 齿量公法线，按上表极限偏差验收。',
        '4. 与 BT31-03 配对，法向侧隙不小于 0.15。',
        '5. 轻载试转，检查整周各位置啮合及接触斑点。',
        '6. 轮齿应无裂纹、崩刃、烧伤和明显磕碰。'],4.05,11)
    s.text(42,111,'技术要求',5.3,'l')
    notes(s,42,98,[
        '1. 40Cr 调质，心部 241～286 HBW，感应淬火至齿根，齿面 48～52 HRC。',
        '2. 齿面 Ra0.8。',
        '3. 键槽两侧 Ra1.6，槽底 Ra3.2。',
        '4. 以精加工内孔和端面定位，热处理后复查孔径及端面跳动。',
        '5. 未注线性尺寸公差按 GB/T 1804-m。去毛刺，锐边倒钝。',
        '6. 与低速轴配装前清洗，齿面和配合面涂防锈油。'],4.3,11)
    s.text(229,110,'公差明细     单位 mm',5.2,'l')
    x0=228;x1=395;y=99;rh=14
    s.rect(x0,y-rh*5,x1-x0,rh*5)
    for v in range(1,5):
        s.line(x0,y-rh*v,x1,y-rh*v,'D')
    for v in (299,347):s.line(v,y-rh*5,v,y,'D')
    for i,row in enumerate([('尺寸','上偏差','下偏差'),('Φ65 H7','+0.030','0'),('18 JS9','+0.0215','-0.0215'),('Φ215.231 h9','0','-0.115'),('键槽量高 69.4','+0.20','0')]):
        for x,t in zip((263,323,371),row):s.text(x,y-rh*(i+.5),t,4.4)
    s.save()


if __name__=='__main__':
    assert abs(gear(Z3)[0]+gear(Z4)[0]-2*CENTRE)<1e-8
    shaft()
    wheel()
