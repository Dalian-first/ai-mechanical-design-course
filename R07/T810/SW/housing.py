"""电动卷扬机 题目8 数据10 T810-R05。原生零件半箱，在三轴基准坐标系直接建立同一组接口。
x 为轴间距，y 沿轴线，z 为高度，分箱面 z=0。SW (X,Y,Z)=(x,z,-y)。
mm 进入 API 前转换为 m。HT200，外壳向分型面放大，砂芯成腔。螺纹分螺纹段和底孔段。
"""
from common import *
from roof import fillet,sloped,body
import envB as E
from math import cos,sin,pi,atan
from boltdata import JOINT,FEET

# x、轴承孔半径、座凸台半径、端盖螺钉分布圆半径
SEATS=((0,40,55,46),(120,50,65,56),(260,65,80,71))
PINS=((-75,80),(408,204))
JACK=((-75,169),(408,45))
SHOULDER=((10.5,35),(12.5,45),(15.5,58))  # A 端外圈轴向止面 y = B/2，通孔半径

def _support_axes(d):
    """分箱面与三个纵向中心面相交，各轴沿 SW Z 轴。"""
    for j,(x,*_) in enumerate(SEATS,1):
        if x:
            plane(d,2)
            if not d.FeatureManager.InsertRefPlane(8,x*.001,0,0.,0,0.):
                raise RuntimeError('支承纵向平面'+str(j))
            ap=feats(d)[-1][-1]
            ap.Name='支承纵向基准面'+str(j)
            d.ClearSelection2(True)
            ap.Select2(False,0)
            prop(d,'BlankRefGeom')
        else:
            ap=[f for nm,k,f in feats(d) if k=='RefPlane'][2]
        plane(d,1)
        ap.Select2(True,0)
        if not d.InsertAxis2(True):raise RuntimeError('支承轴'+str(j))
        ax=feats(d)[-1][-1]
        ax.Name='支承轴'+str(j)
        d.ClearSelection2(True)
        ax.Select2(False,0)
        prop(d,'BlankRefGeom')
        d.ClearSelection2(True)

def build(sw,d,upper):
    fm=d.FeatureManager
    sm=d.SketchManager
    sm._FlagAsMethod('CreateArc','CreateLine','CreateCircleByRadius')
    side=1 if upper else -1
    project=None
    turn=1
    def xyz(p):
        if project:p=project(*p)
        return (p[0]/1000.,p[1]/1000.,0.)
    def ln(a,b):
        if not sm.CreateLine(*xyz(a),*xyz(b)):
            raise RuntimeError(('箱体线',a,b))
    def arc(c,a,b):
        if not sm.CreateArc(*xyz(c),*xyz(a),*xyz(b),turn):
            raise RuntimeError(('箱体圆弧',c,a,b))
    def circle(x,y,r):
        if not sm.CreateCircleByRadius(*xyz((x,y)),r/1000.):
            raise RuntimeError(('箱体圆',x,y,r))
    def rect(x,y,u,v,r=0):
        if not r:
            corners=[(x,y),(u,y),(u,v),(x,v),(x,y)]
            for a,b in zip(corners,corners[1:]):ln(a,b)
            return
        ln((x+r,y),(u-r,y));arc((u-r,y+r),(u-r,y),(u,y+r))
        ln((u,y+r),(u,v-r));arc((u-r,v-r),(u,v-r),(u-r,v))
        ln((u-r,v),(x+r,v));arc((x+r,v-r),(x+r,v),(x,v-r))
        ln((x,v-r),(x,y+r));arc((x+r,y+r),(x,y+r),(x+r,y))
    def semi(x,r):
        # XY 前视截面沿分箱面对半
        a,b=(x+side*r,0),(x-side*r,0)
        arc((x,0),a,b);ln(b,a)
    def operation(name,p,a,b,draw,cut=False,draft=0.0):
        nonlocal project,turn
        project=None;turn=1
        # 前视平面有向法向为 -y，顶面为 +z，右面为 +x
        st,ed=(-a,-b) if p==0 else (a,b)
        say('箱体特征',name,p,a,b,'切除' if cut else '增材')
        if p==3:
            project,turn=sloped(d,sm,139 if name.startswith('检查凸缘') else 145)
            if turn<0:st=-st;ed=-ed
        else:
            if not plane(d,p):raise RuntimeError('基准面 '+name)
            sm.InsertSketch(True)
        sm.AddToDB=True
        try:draw()
        finally:sm.AddToDB=False
        d.ClearSelection2(True)
        dep=abs(ed-st)*.001
        start=3 if st else 0
        off=abs(st)*.001
        if cut:
            ft=fm.FeatureCut3(True,False,ed>st,0,0,dep,0.,bool(draft),False,draft<0,False,abs(draft),0.,
                              False,False,False,False,False,True,True,True,True,False,start,off,st<0)
        else:
            ft=fm.FeatureExtrusion2(True,False,ed<st,0,0,dep,0.,bool(draft),False,draft<0,False,abs(draft),0.,
                                    False,False,False,False,True,True,True,start,off,st<0)
        if not ft:raise RuntimeError('未生成 '+name)
        ft.Name=name
        try:
            sub=prop(ft,'GetFirstSubFeature')
            if sub and prop(sub,'GetTypeName2')=='ProfileFeature':sub.Name=name+'_截面'
        except Exception as e:say('草图命名提示',str(e))
        d.ClearSelection2(True)
    def sideprofile(offset=0,leave=True):
        a,b,c,d1,d2,d3,e=E.pts(offset)
        ln(a,b)
        arc((E.xc,E.zc),c,b)
        ln(c,d1)
        arc((120.,0.),d2,d1);ln(d2,d3);arc((260.,0.),e,d3)
        if leave:
            line=[e,(420,0),(420,200),(-100,200),(-100,0),a]
        else:
            line=[e,(e[0],-6),(a[0],-6),a]
        for v,w in zip(line,line[1:]):ln(v,w)
    from roof import draftfaces
    if upper:
        operation('上盖前后侧壁_分型面起模1度',1,0,155,lambda:rect(-78,7,412,207),draft=E.draft)
        operation('输入圆弧R30_长坡18度_中轮过渡弧_低速R138',0,-30,245,lambda:sideprofile(),True)
        v=E.z(175);f=7+v*E.dt
        fillet(d,'肩部铸造圆角',18,[(175,v,f),(175,v,214-f)])
        operation('检查凸缘_沿18度斜面法向增高6',3,0,6,lambda:rect(-8,30,96,184,12),draft=20*E.draft)
        fillet(d,'检查窗根部过渡',2.5,[E.pose(44,139,30)])
        fillet(d,'检查窗顶缘',1,[E.pose(44,145,30+6*E.tan(20*E.draft))])
        operation('低速观察兼通气座_竖直拔模1度',1,123,144,lambda:circle(E.vx,E.vs,36),draft=E.draft)
        fillet(d,'通气座根部',3,[(E.vx,E.z(E.vx),E.vs+36-(E.z(E.vx)-123)*E.dt)])
        fillet(d,'通气座顶缘',1.5,[(E.vx,144,E.vs+36-21*E.dt)])
        if 'pilot'in sys.argv:return
    else:
        operation('下座外壁_起模1度_铸角18',1,0,-165,lambda:rect(-65,7,398,207,18),draft=E.draft)
        operation('安装底板_厚25_中心高175',1,-150,-175,lambda:rect(-150,-40,483,254,26))
        fillet(d,'地脚上缘',4,[(100,-150,-40)])
        fillet(d,'座身脚部',6,[(100,-150,7+150*E.dt)])
        if 'pilot'in sys.argv:return

        # 底部留出四个安装足。前后两边收腰，保持地脚孔边桥和套筒通道。
        operation('地脚沉台_中部减加工面3',1,-180,-172,lambda:rect(-82,-47,415,261,12),True)
        operation('两侧腰弧_端部过渡24',1,-185,-142,lambda:[rect(-75,a,408,b,24) for a,b in ((-83,-19),(233,297))],True)
        fillet(d,'腰弧上棱',3,[(140,-150,-19),(140,-150,233)],critical=False)
    operation('分箱法兰_厚16_四角14',1,0,16*side,lambda:rect(-88,-24,421,238,14))
    vf=7+16*E.dt
    fillet(d,'合箱带非接合外棱',2,[(110,16*side,-24)])
    if not upper:
        fillet(d,'下座凸缘根部',4,[(110,-16,vf)])
    else:
        fillet(d,'上盖凸缘根部',4,[(110,16,vf)])
    # 吊耳与壁连接的轮廓在芯腔之前合并，吊孔随后加工。
    if not upper:
        for y in (45,169):
            def lug():
                for x,t in ((-77,-56),(410,390)):
                    if x<0:arc((x,-47),(x,-34),(x,-60))
                    else:arc((x,-47),(x,-60),(x,-34))
                    ln((x,-60),(t,-60));ln((t,-60),(t,-34));ln((t,-34),(x,-34))
            operation('箱座支耳_'+str(y),0,y-6,y+6,lug)
            fillet(d,'下吊耳外棱'+str(y),2,[(x,h,yp) for yp in (y-6,y+6)for x,h in ((-90,-47),(423,-47))])
            fillet(d,'下吊耳根部'+str(y),3,[(x,hh,y) for hh in (-34,-60)for x in (-65+abs(hh)*E.dt,398-abs(hh)*E.dt)],critical=False)
            operation('箱座支耳孔_'+str(y),0,y-7,y+7,lambda:[circle(x,-47,8) for x in (-77,410)],True)
    else:
        td=E.tan(E.draft/2)
        def ears():
            for x,h,r,foot in E.ears:
                a=r*E.cos(E.draft/2);b=h+r*E.sin(E.draft/2)
                w=r/E.cos(E.draft/2)+(h-foot)*td
                ln((x-w,foot),(x+w,foot));ln((x+w,foot),(x+a,b))
                arc((x,h),(x+a,b),(x-a,b));ln((x-a,b),(x-w,foot))
        operation('随盖高错位双吊耳_仅吊上盖',0,99,115,ears)
        draftfaces(d,'吊耳主侧面',[(x,h-3,s)for x,h,r,foot in E.ears for s in (99,115)],.5,False)
        fillet(d,'吊耳外缘',2,[(x,h+r,s)for x,h,r,foot in E.ears for s in (99+(h+r)*td,115-(h+r)*td)],.12,False)
        fillet(d,'吊耳接拱顶根部',3,[(x,E.z(x),99+E.z(x)*td)for x,h,r,foot in E.ears],.2,False)
        operation('仅吊盖_两孔20',0,98,116,lambda:[circle(x,h,10)for x,h,r,foot in E.ears],True)
    # 合镗座外圆和承压台在剖分面同轴对合。
    for j,(x,r,R,pc) in enumerate(SEATS):
        operation('轴承座凸台_'+str(j+1),0,-24,238,lambda:semi(x,R))
    for h in (61,80):
        def flanges():
            for x,y,H in JOINT:
                if H!=h:continue
                a,b=(-22,17) if y<0 else (197,236)
                rect(x-15,a,x+15,b,14)
        operation('合箱螺栓凸台_高'+str(h),1,0,h*side,flanges,draft=E.draft/2)
        fset=[(x,side*h,y+(-1 if y<0 else 1)*(15-h*E.tan(E.draft/2)))for x,y,h0 in JOINT if h0==h]
        # 定版保留下座两档及上盖高 80 的 R1.5。上盖 61 档与座壁相交，按原树保留加工外缘。
        if not (upper and h==61):
            fillet(d,'承压面外缘'+str(h),1.5,fset,critical=True)
    if upper:
        # 6 个三角形加强肋。根部连轴承座，顶端逐渐并入壁面。
        for j,(x,r,R,pc) in enumerate(SEATS):
            hi=72. if j==0 else E.z(x)-20
            def webs():
                for i in (0,1):
                    w=[(-18,R-11),(-18,R+5),(10.6,hi),(16,hi),(16,R-11)]
                    if i:w=[(214-s,z)for s,z in w]
                    for a,b in zip(w,w[1:]+w[:1]):ln(a,b)
            operation('上轴座斜筋_双面'+str(j+1),2,x-5.5,x+5.5,webs)
            pm=[(x+dx,R+6,s)for dx in (-5.5,5.5)for s in (0,214)]
            pm+=[(x,R+2,s)for s in (-18,232)]
            draftfaces(d,'上箱筋组'+str(j+1),pm,.5,False)
            rootwidth=5.5-R*td
            fillet(d,'双面筋根'+str(j+1),3,[(x+dx,(R**2-dx**2)**.5,s)for s in (-8,222)for dx in (-rootwidth,rootwidth)],.20,False)
            elev=R+(10 if j==0 else 13);sp=7+E.dt*elev
            fillet(d,'筋与外壁过渡'+str(j+1),3,[(x+dx,elev,s)for dx in (-5.5+elev*td,5.5-elev*td)for s in (sp,214-sp)],.16,False)
            h1=R+5+(hi-R-5)*.43
            sp=-18+28.6*.43
            fillet(d,'斜筋外缘'+str(j+1),1.5,[(x+dx,h1,s)for dx in (-5.5+h1*td,5.5-h1*td)for s in (sp,214-sp)],.18,False)
    else:
        operation('支承加强筋_根部10_起模半度',1,0,-155,lambda:[rect(x-5,-9,x+5,223,3) for x,*_ in SEATS],draft=E.draft/2)
        fillet(d,'下座筋脚',3,[(x,-150,s)for x,*_ in SEATS for s in (-9+150*E.tan(E.draft/2),223-150*E.tan(E.draft/2))],critical=False)
    # 分芯方案沿 s 左右起芯，中央截面最大。
    if upper:
        for end in (20,194):
            operation('双向砂芯_圆弧R125_端面'+str(end),0,107,end,lambda:sideprofile(13,False),True,draft=E.draft*.75)
        v=E.z(170,13+87*E.tan(E.draft*.75))
        fillet(d,'内腔铸造圆角',6,[(170,v,s) for s in (20,194)],.25)
    else:
        operation('砂芯内腔_铸角8_壁厚不小于10',1,1,-155,lambda:rect(-52,20,385,194,8),True)
        fillet(d,'油池底根',6,[(120,-155,20)])


    # 预通两端，再分别沉镗。内腔 y=20～194，A端止肩在 y=20 截止。
    operation('合镗止肩通孔_70_90_116',0,-25,239,
              lambda:[circle(seat[0],0,rin) for seat,(_,rin) in zip(SEATS,SHOULDER)],True)
    for j,((x,r,R,pc),(stop,rin)) in enumerate(zip(SEATS,SHOULDER),1):
        operation('A端固定座孔_'+str(j),0,-25,stop,lambda:circle(x,0,r),True)
    operation('B端游动座孔_80_100_130',0,239,193,
              lambda:[circle(x,0,r) for x,r,R,pc in SEATS],True)
    def cap(rad):
        for x,r,R,pc in SEATS:
            for k in range(3):
                phi=pi/6+k*pi/3
                circle(x+pc*cos(phi),side*pc*sin(phi),rad)
    for label,face,sgn in [('前',-24,1),('后',238,-1)]:
        operation(label+'端盖_底孔5深16',0,face-sgn,face+16*sgn,lambda:cap(2.5),True)
        operation(label+'端盖_M6深14',0,face-sgn,face+14*sgn,lambda:cap(3),True)
    operation('合箱间隙孔_8处',1,-side,100*side,
              lambda:[circle(x,y,6.75) for x,y,h in JOINT],True)
    operation('对角配铰锥销孔_锥度五十分之一',1,17,-17,lambda:[circle(x,y,4.33) for x,y in PINS],True,atan(.01))
    if upper:
        # 起盖螺钉 M10 粗牙按底孔直径8.5表示，只在上盖设置
        operation('起盖螺纹孔_M10_底孔',1,-1,20,lambda:[circle(x,y,4.25) for x,y in JACK],True)
        operation('低速观察孔_底径46',1,145,94,lambda:circle(E.vx,E.vs,23),True)
        operation('通气塞_M48细牙螺距2深16',1,145,128,lambda:circle(E.vx,E.vs,24),True)
        operation('检查孔_68乘110_沿18度坡法线',3,3,-30,lambda:rect(10,52,78,162,6),True)
        operation('检查盖_底孔5深14',3,1,-14,
                  lambda:[circle(x,y,2.5) for x in (4,44,84) for y in (44.5,169.5)],True)
        operation('检查盖_M6深12',3,1,-12,
                  lambda:[circle(x,y,3) for x in (4,44,84) for y in (44.5,169.5)],True)

    else:
        operation('地脚改位_四处通孔22',1,-180,-145,
                  lambda:[circle(x,y,11) for x,y in FEET],True)
        operation('放油套筒通道_宽46',1,-148,-168,lambda:rect(400,84,490,130,4),True)
        operation('放油口密封平台',2,390,410,lambda:circle(107,-148,17))
        operation('油标密封平台',2,390,406,lambda:circle(107,-94,20))
        operation('放油通孔_下缘低于油池025',2,411,380,lambda:circle(107,-148,7.25),True)
        operation('放油螺孔M16细牙_深16',2,411,394,lambda:circle(107,-148,8),True)
        operation('油标通孔_直径22点5',2,407,380,lambda:circle(107,-94,11.25),True)
        operation('油标螺孔M24细牙_深14',2,407,392,lambda:circle(107,-94,12),True)
        _support_axes(d)
    d.ClearSelection2(True)
    prop(d,'EditRebuild3')
    bodies=partdoc(d).GetBodies2(0,False)
    if len(bodies)!=1:raise RuntimeError('箱体实体数量 '+str(len(bodies)))
    vmm3=bodies[0].GetMassProperties(1.)[3]*1e9
    say('箱体体积mm3',upper,vmm3)
    return vmm3
