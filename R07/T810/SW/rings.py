"""题目8 数据10。原生 SW 平键、定距套、封油盘及深沟球轴承简化件。
尺寸 mm。坐标同总装。轴承分体为内圈、外圈、滚珠，不建保持架。
滚道采用小圆弧，滚动体与滚道半径留量 0.04 mm。内部不作厂家剖面依据。
"""
from common import *
from math import sqrt, pi, tau
# x，轴向中点，键宽、高、总长、座底、圆头
KEYS={5:(0,294,8,7,70,11,True),6:(120,62,14,9,45,19.5,False),
      7:(260,140,18,11,63,25.5,False),8:(260,309,16,10,100,21.5,True)}
# x，轴向起、止，外半径，内半径。I 轴左隔套承压肩按 6307 修至 44。
RINGS={9:(0,10.5,25.5,22,17.5),10:(120,12.5,38,29,22.5),
       11:(260,15.5,35,36,30),12:(260,175,198.5,36,32),
       13:(0,21.2,23,41.5,22),14:(0,191,192.8,41.5,22),
       15:(120,21.2,23,51.5,29),16:(120,191,192.8,51.5,27),
       17:(260,21.2,23,66.5,36)}
BEARINGS={19:(0,35,80,21,6307),43:(120,45,100,25,6309),67:(260,60,130,31,6312)}

def bearing(i):
    index=next(k for k in BEARINGS if 0<=i-k<3)
    x,di,do,B,code=BEARINGS[index]
    return i-index,x,di/2,do/2,B,code,(di+do)/4,(do-di)*.132

def nominal_volume(i):
    if i in KEYS:
        x,y,w,h,L,z,rounded=KEYS[i]
        return (w*L-(1-pi/4)*w*w*int(rounded))*h
    if i in RINGS:
        x,a,b,ro,ri=RINGS[i]
        C=.8 if i<13 else 0
        return pi*(ro**2-ri**2)*(b-a)-2*pi*C*C*(ri+C/3)
    t,x,ri,ro,B,code,r,rb=bearing(i)
    if t==2:return 4*pi*rb**3/3
    f=.67*rb
    g=rb+.04
    h=sqrt(g*g-f*f)
    # 槽圆弓形面积和形心半径。基本环体扣除该圆弓形绕轴扫掠的体积。
    S=g*g*math.acos(f/g)-f*h
    delta=2*h**3/(3*S)
    C=2.1 if code==6312 else 1.5
    return (pi*((r-f)**2-ri**2)*B-2*pi*(r-delta)*S-2*pi*C*C*(ri+C/3) if t==0 else
            pi*(ro**2-(r+f)**2)*B-2*pi*(r+delta)*S-2*pi*C*C*(ro-C/3))

def build(sw,d,i):
    sm=d.SketchManager
    fm=d.FeatureManager
    sm._FlagAsMethod('CreateArc','CreateLine','CreateCenterLine','CreateCornerRectangle')
    d._FlagAsMethod('ClearSelection2')
    def pt(p):
        return (p[0]*.001,p[1]*.001,0.)
    def path(*ps):
        for p,q in zip(ps,ps[1:]):
            if not sm.CreateLine(*pt(p),*pt(q)):raise RuntimeError(('直线',p,q))
    def axis(x,a,b):
        if not sm.CreateCenterLine(*pt((x,a-4)),*pt((x,b+4))):
            raise RuntimeError('旋转中心线')
    def arc(c,p,q):
        if not sm.CreateArc(*pt(c),*pt(p),*pt(q),1):raise RuntimeError(('圆弧',c,p,q))
    if not plane(d,1):raise RuntimeError('上视基准')
    sm.InsertSketch(True)
    sm.AddToDB=True
    try:
        if i in KEYS:
            x,y,w,h,L,z,rounded=KEYS[i]
            a=y-L/2
            b=y+L/2
            if rounded:
                name='圆头平键'+str(w)
                half=w/2
                if not sm.CreateSketchSlot(0,0,w*.001,*pt((x,a+half)),*pt((x,b-half)),
                                           *pt((x+half,y)),1,False):
                    raise RuntimeError('圆头键')
            else:
                name='方头平键'+str(w)
                if not sm.CreateCornerRectangle(*pt((x-w/2,a)),*pt((x+w/2,b))):
                    raise RuntimeError('方头键')
        elif i in RINGS:
            x,a,b,ro,ri=RINGS[i]
            name=('低速轮锁紧螺套_M64乘2_公称孔' if i==12 else '定距套旋转_孔口倒角') if i<13 else '封油盘旋转'
            axis(x,a,b)
            if i<13:
                C=.8
                path((x+ri+C,a),(x+ro,a),(x+ro,b),(x+ri+C,b),
                     (x+ri,b-C),(x+ri,a+C),(x+ri+C,a))
            else:
                path((x+ri,a),(x+ro,a),(x+ro,b),(x+ri,b),(x+ri,a))
        else:
            t,x,ri,ro,B,code,r,rb=bearing(i)
            name=str(code)+('内圈及滚道','外圈及滚道','钢球')[t]
            c=x+r
            if t==2:
                axis(c,-rb,rb)
                arc((c,0),(c,-rb),(c,rb))
                path((c,rb),(c,-rb))
            else:
                axis(x,-B/2,B/2)
                # 沿正向圆弧构建内圈左凹弧、外圈右凹弧。
                side=-1 if t==0 else 1
                dlt=.67*rb
                u=c+side*dlt
                v=x+(ri if t==0 else ro)
                h=sqrt((rb+.04)**2-dlt**2)
                a=-side*h
                b=-side*B/2
                arc((c,0),(u,a),(u,-a))
                C=2.1 if code==6312 else 1.5
                path((u,-a),(u,-b),(v-side*C,-b),(v,-b-side*C),
                     (v,b+side*C),(v-side*C,b),(u,b),(u,a))
    finally:sm.AddToDB=False
    try:
        feat=feats(d)[-1]
        if feat[1]=='ProfileFeature':feat[2].Name=name+'截面'
    except Exception as ex:
        say('截面命名',ex)
    d.ClearSelection2(True)
    if i in KEYS:
        f=fm.FeatureExtrusion2(True,False,False,0,0,h*.001,0.,False,False,False,False,0.,0.,
                              False,False,False,False,True,True,True,3,z*.001,False)
    else:
        f=fm.FeatureRevolve2(True,True,False,False,False,False,0,0,tau,0.,False,False,0.,0.,0,0.,0.,True,True,True)
    if not f:raise RuntimeError('零件生成 '+name)
    f.Name=name
    d.ClearSelection2(True)
    prop(d,'EditRebuild3')
    vol=measure(d)
    ref=nominal_volume(i)
    say('附件',i,name,'SW体积',vol,'积分体积',ref,'偏差',vol-ref)
    if abs(vol-ref)>max(.1,ref*.0002):raise RuntimeError(('体积核对',i,vol,ref))
    return vol
