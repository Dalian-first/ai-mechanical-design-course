"""题目8 数据10 R05 端盖、密封及箱体附件。mm。坐标映射 (x,y,z) -> (X,Y,Z) = (x,z,-y)。
螺纹按安装包络表达。合箱螺栓、螺母、垫圈分别建模。专用模块接管油封。
"""
from common import *
from math import sin,cos,pi,atan,sqrt,tan
from boltdata import T,N

# x, d, D, B, 止口内径, 法兰外径, 孔距圆
SEATS=((0,35,80,21,70,104,92),(120,45,100,25,90,122,112),(260,60,130,31,116,152,142))
CAPS={121:(0,0),128:(0,1),135:(1,0),142:(1,1),149:(2,0),157:(2,1)}
UNIQUE=(91,99,100,101,102,103,104,108,112,114,115,121,122,128,135,142,149,150,157,160,176,184,185)

def volume_mm3(i):
    """独立于 SW 布尔运算的实体体积复算。合箱组按单件计量。"""
    from math import sqrt
    def cyl(r,b):return pi*r*r*b
    def hexa(r,b):return 1.5*sqrt(3)*r*r*b
    if i==91:return hexa(10/sqrt(3),4)+cyl(3,16)
    if i==99:return 6*(96*140-(4-pi)*7**2-pi*6*3.4**2)
    if i==100:
        # 对两个相交垂直圆柱的截面用中点法积分，扣掉两孔共占的体积
        n=20000
        side=sum(4*sqrt(4-t*t)*(sqrt(64-t*t)-sqrt(9-t*t))
                 for t in ((j+.5)*4/n-2 for j in range(n)))*4/n
        return cyl(24,14)+cyl(31,5)+hexa(36/sqrt(3),8)+cyl(8,17)+cyl(16,8)+cyl(12,3)-cyl(3,47)-side
    if i==101:return cyl(8,15)+hexa(22/sqrt(3),8)
    if i==102:return cyl(12,13)+hexa(30/sqrt(3),6)-cyl(9,19)
    if i==103:return cyl(9,10)
    if i in (104,108):return cyl(6,140 if i==104 else 180)+hexa(18/sqrt(3),7.5)
    if i==112:return pi*36/3*(4**2+4*4.36+4.36**2)
    if i==160:return cyl(12,T)-cyl(6.5,T)
    if i==176:return hexa(18/sqrt(3),N)-cyl(6,N)
    if i==184:return cyl(11,1)-cyl(8.25,1)
    if i==185:return cyl(15,1)-cyl(12.25,1)
    if i==114:return cyl(25,8)-cyl(17.5,8)
    if i==150:return cyl(40,8)-cyl(30,8)
    if i in (115,122):return cyl(3,22)+hexa(10/sqrt(3),4)
    j,rear=CAPS[i]
    _,shaft,od,B,pilot,flange,_=SEATS[j]
    length=24-B/2-(.4 if rear else 0)
    v=cyl(flange/2,10)-6*cyl(3.3,10)+cyl(od/2-.1,length)-cyl(pilot/2,length)
    if i in (128,157):
        r=25 if i==128 else 40
        diff=.8*tan(pi/9)
        v-=cyl(r,8.9)+cyl(shaft/2+2,1.1)+pi*.8*(r*diff+diff**2/3)
    return v

def build(sw,d,i):
    if i not in UNIQUE:raise ValueError(('请提供附件首件下标',i))
    if i not in (91,99) and any(meta[i][3]):raise ValueError(('非原点首件',i))
    sm=d.SketchManager
    fm=d.FeatureManager
    sm._FlagAsMethod('CreateArc','CreateLine','CreateCircleByRadius')
    def pnt(p):return p[0]*.001,p[1]*.001,0.
    def line(a,b):
        if not sm.CreateLine(*pnt(a),*pnt(b)):raise RuntimeError(('附件轮廓',a,b))
    def arc(c,a,b):
        if not sm.CreateArc(*pnt(c),*pnt(a),*pnt(b),1):raise RuntimeError(('附件圆弧',c,a,b))
    def circle(x,y,r):
        if not sm.CreateCircleByRadius(x*.001,y*.001,0.,r*.001):raise RuntimeError(('附件圆',x,y,r))
    def hexagon(x,y,r):
        pts=[(x+r*cos(j*pi/3),y+r*sin(j*pi/3)) for j in range(6)]
        for a,b in zip(pts,pts[1:]+pts[:1]):line(a,b)
    def op(name,pl,a,b,sketch,cut=False,draft=0.):
        st,en=(-a,-b) if pl==0 else (a,b)
        if not plane(d,pl):raise RuntimeError(name+'基准')
        sm.InsertSketch(True);sm.AddToDB=True
        try:sketch()
        finally:sm.AddToDB=False
        d.ClearSelection2(True)
        dep=abs(en-st)*.001
        mode=3 if st else 0
        off=abs(st)*.001
        if cut:
            f=fm.FeatureCut3(True,False,en>st,0,0,dep,0.,bool(draft),False,draft<0,False,abs(draft),0.,
                             False,False,False,False,False,True,True,True,True,False,mode,off,st<0)
        else:
            f=fm.FeatureExtrusion2(True,False,en<st,0,0,dep,0.,bool(draft),False,draft<0,False,abs(draft),0.,
                                   False,False,False,False,True,True,True,mode,off,st<0)
        if not f:raise RuntimeError(('附件建模失败',i,name))
        f.Name=name
        try:
            s=prop(f,'GetFirstSubFeature')
            if s and prop(s,'GetTypeName2')=='ProfileFeature':s.Name=name+'_定位草图'
        except Exception as e:say('附件草图命名',e)
        d.ClearSelection2(True)
    def cyl(name,pl,a,b,x,y,r,cut=False):
        op(name,pl,a,b,lambda:circle(x,y,r),cut)
    def hexhead(name,pl,a,b,x,y,r):
        op(name,pl,a,b,lambda:hexagon(x,y,r))
    def ring(name,pl,a,b,x,y,R,r):
        op(name,pl,a,b,lambda:(circle(x,y,R),circle(x,y,r)))
    if i==91:
        cyl('检查盖_M6杆长16',1,135,151,4,44.5,3)
        hexhead('六角头对边10',1,151,155,4,44.5,10/sqrt(3))
    elif i==99:
        def hatch():
            line((3,37),(85,37));arc((85,44),(85,37),(92,44))
            line((92,44),(92,170));arc((85,170),(92,170),(85,177))
            line((85,177),(3,177));arc((3,170),(3,177),(-4,170))
            line((-4,170),(-4,44));arc((3,44),(-4,44),(3,37))
        op('检查盖板_厚6_圆角7',1,145,151,hatch)
        op('检查盖_六处间隙孔',1,144,152,
           lambda:[circle(x,y,3.4) for x in (4,44,84) for y in (44.5,169.5)],True)
    elif i==100:
        from envB import vx,vs
        cyl('低速观察孔堵头_M48螺距2',1,130,144,vx,vs,24)
        cyl('环形贴合面_外径62',1,144,149,vx,vs,31)
        hexhead('扳手六角面_对边36',1,149,157,vx,vs,36/sqrt(3))
        cyl('通气颈部',1,157,174,vx,vs,8)
        cyl('防尘帽',1,174,182,vx,vs,16)
        cyl('防尘帽_上台阶',1,182,185,vx,vs,12)
        cyl('轴向通气孔',1,129,177,vx,vs,3,True)
        cyl('径向排气孔',2,vx-15,vx+15,vs,170,2,True)
    elif i==101:
        cyl('放油塞_M16细牙',2,396,411,107,-148,8)
        hexhead('放油塞_六角22',2,411,419,107,-148,22/sqrt(3))
    elif i==102:
        cyl('油标座_M24细牙',2,394,407,107,-94,12)
        hexhead('油标座_六角30',2,407,413,107,-94,30/sqrt(3))
        cyl('油窗安装孔',2,393,414,107,-94,9,True)
    elif i==103:
        cyl('观察窗_玻璃',2,402,412,107,-94,9)
    elif i in (104,108):
        x,h=(-65,61) if i==104 else (182,80)
        L=140 if i==104 else 180
        cyl('合箱螺杆_M12长度'+str(L),1,h+T-L,h+T,x,-7,6)
        hexhead('螺栓头_对边18',1,h+T,h+T+7.5,x,-7,18/sqrt(3))
    elif i==112:
        op('定位锥销_小端8长36',1,20,-16,lambda:circle(-75,80,4.36),draft=atan(.01))
    elif i==160:
        ring('合箱平垫圈_13乘24',1,61,61+T,-65,-7,12,6.5)
    elif i==176:
        op('螺母_M12对边18',1,-61-T,-61-T-N,lambda:(hexagon(-65,-7,18/sqrt(3)),circle(-65,-7,6)))
    elif i==184:
        ring('放油密封垫_厚1',2,410,411,107,-148,11,8.25)
    elif i==185:
        ring('油标密封垫_厚1',2,406,407,107,-94,15,12.25)
    elif i in (114,150):
        if i==114:ring('输入油封_35乘50乘8',0,-33.1,-25.1,0,0,25,17.5)
        else:ring('输出油封_60乘80乘8',0,239.1,247.1,260,0,40,30)
    elif i in (115,122):
        x,z=46*cos(pi/6),23
        a,b,c=(-34,-12,-38) if i==115 else (248,226,252)
        cyl('端盖_M6杆',0,a,b,x,z,3)
        hexhead('端盖螺钉六角头_对边10',0,a,c,x,z,10/sqrt(3))
    elif i in CAPS:
        j,rear=CAPS[i]
        x,shaft,od,B,pilot,flange,pcd=SEATS[j]
        # 沿箱外向内生成。A端抵紧轴承外圈，B端预留轴向0.4。
        a,b,c,s=(248,238,214+B/2+.4,-1) if rear else (-34,-24,-B/2,1)
        cyl('端盖_定位法兰',0,a,b,x,0,flange/2)
        ring('B端游动止口' if rear else 'A端压紧止口',0,b,c,x,0,od/2-.1,pilot/2)
        if i in (128,157):
            seal_r=25 if i==128 else 40
            cyl('透盖_轴伸避让孔',0,a-s,b+s,x,0,shaft/2+2,True)
            cyl('油封沉孔_深8点9',0,a-s,a+8.9*s,x,0,seal_r,True)
            op('油封入口_轴向08倾角20度',0,a-.2*s,a+.9*s,lambda:circle(x,0,seal_r+tan(pi/9)),True,pi/9)
        def bolt_circle():
            for k in range(6):
                t=pi/6+k*pi/3
                circle(x+pcd/2*cos(t),pcd/2*sin(t),3.3)
        op('端盖_均布六孔',0,a-s,b+s,bolt_circle,True)
    prop(d,'EditRebuild3')
    volume=measure(d)
    ref=volume_mm3(i)
    say('附件',i,'SW体积',volume,'积分体积',ref,'偏差',volume-ref)
    return volume
