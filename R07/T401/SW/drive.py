from common import *
from math import *
from platform8 import SHAFT_X,ROOTS,GEAR,blank_data,SLOTS as KEYS,HUB,PHASE,tooth_cham
RF=.6
def _checked(f,name):
    if not f: raise RuntimeError('SW 未生成 '+name)
    f.Name=name
    say('drive',name)
    return f

def _rename_sketch(d,name):
    # 该函数在打开草图时只改名称，无需退出草图。
    try:
        feat=feats(d)[-1]
        if feat[1]=='ProfileFeature':
            feat[2].Name=name
    except Exception as e:
        say('不能重命名',name,str(e))

def _turned(d,i):
    """在上视基准面以 X=x 的竖直中心线旋转，轴向局部 Y 对应世界 -Z。"""
    sm=d.SketchManager
    fm=d.FeatureManager
    x=SHAFT_X[i]
    seg=blank_data(i)
    a,b=seg[0][0],seg[-1][1]
    ri=GEAR[i][-1] if i in GEAR else 0
    pts=[(a,ri+1 if ri else 0)]
    arcs={}
    for j,(p,q,D) in enumerate(seg):
        r=D/2
        # 齿轮2及3齿端 C1，齿轮4齿端 C1.5。各轴两端 C1。
        edge=1.5 if i==4 else 1.
        l=edge if j==0 or tooth_cham(i,j) else 0.
        u=edge if j==len(seg)-1 or tooth_cham(i,j) else 0.
        if l:pts.append((p,r-l))
        left=j in ROOTS.get(i,()) and D<seg[j-1][2]
        right=j+1 in ROOTS.get(i,()) and D<seg[j+1][2]
        if left:
            pts.append((p,r+RF))
            arcs[len(pts)-1]=(p+RF,r+RF)
        pts.extend([(p+RF if left else p+l,r),(q-RF if right else q-u,r)])
        if right:
            arcs[len(pts)-1]=(q-RF,r+RF)
            pts.append((q,r+RF))
        if u:pts.append((q,r-u))
    if ri:pts.extend([(b,ri+1),(b-1,ri),(a+1,ri)])
    else:pts.append((b,0))
    pts.append(pts[0])
    if not plane(d,1):raise RuntimeError('上视基准')
    sm.InsertSketch(True)
    sm.AddToDB=True
    try:
        sm.CreateCenterLine(x/1000,(a-9)/1000,0.,x/1000,(b+9)/1000,0.)
        for n,((y,r),(u,v)) in enumerate(zip(pts,pts[1:])):
            if n in arcs:
                yc,rc=arcs[n]
                if not sm.CreateArc((x+rc)/1000,yc/1000,0.,(x+r)/1000,y/1000,0.,(x+v)/1000,u/1000,0.,-1):
                    raise RuntimeError('挡肩圆角')
            elif not sm.CreateLine((x+r)/1000,y/1000,0.,(x+v)/1000,u/1000,0.):
                raise RuntimeError('轴向剖面线段')
    finally:sm.AddToDB=False
    _rename_sketch(d,('低速轴挡肩与车削圆角' if i==2 else '轴向阶梯半剖_轴肩圆角') if i<3 else '轮毂截面及孔口倒角')
    d.ClearSelection2(True)
    f=fm.FeatureRevolve2(True,True,False,False,False,False,0,0,tau,0.,False,False,0.,0.,0,0.,0.,True,True,True)
    _checked(f,('输入齿轮轴旋转毛坯','中间齿轮轴旋转毛坯','输出阶梯轴旋转毛坯','高速大齿轮旋转毛坯','低速大齿轮旋转毛坯')[i])
    d.ClearSelection2(True)

def _keys(d,i):
    sm=d.SketchManager
    fm=d.FeatureManager
    x=SHAFT_X[i]*.001
    for center,w,L,bottom,rounded in KEYS.get(i,[]):
        if not plane(d,1):raise RuntimeError('键槽基准')
        sm.InsertSketch(True)
        sm.AddToDB=True
        try:
            h=w/2000
            m=center/1000
            if rounded:
                e=(L-w)/2000
                f=sm.CreateSketchSlot(0,0,2*h,x,m-e,0.,x,m+e,0.,x+h,m,0.,1,False)
            else:
                rpts=[(x-h,m-L/2000),(x+h,m-L/2000),(x+h,m+L/2000),(x-h,m+L/2000)]
                f=all([sm.CreateLine(u,v,0.,k,j,0.) for (u,v),(k,j) in zip(rpts,rpts[1:]+rpts[:1])])
            if not f: raise RuntimeError('键槽轮廓')
        finally:sm.AddToDB=False
        name=('伸出端圆头键槽' if center<0 or center>250 else '齿轮座平头键槽')+str(w)
        _rename_sketch(d,name+'轮廓')
        d.ClearSelection2(True)
        f=fm.FeatureCut3(True,False,False,0,0,.05-bottom/1000,0.,False,False,False,False,0.,0.,False,False,False,False,False,True,True,True,True,False,3,.05,False)
        _checked(f,name)
        d.ClearSelection2(True)
    if i in (3,4):
        ri=(GEAR[i][-1] if i in GEAR else 25)/1000
        hw,top=[q*.001 for q in HUB[i]]
        if not plane(d,0):raise RuntimeError('轮毂基准')
        sm.InsertSketch(True)
        sm.AddToDB=True
        try:
            if not sm.CreateCornerRectangle(x-hw,ri-.007,0.,x+hw,top,0.):
                raise RuntimeError('毂槽轮廓')
        finally:sm.AddToDB=False
        _rename_sketch(d,'轮毂键槽轮廓')
        d.ClearSelection2(True)
        f=fm.FeatureCut3(True,False,False,1,0,.5,0.,False,False,False,False,0.,0.,False,False,False,False,False,True,True,True,True,False,0,0.,False)
        _checked(f,'轮毂贯通键槽')
        d.ClearSelection2(True)

def _axis(d,i):
    x=SHAFT_X[i]*.001
    if x:
        plane(d,2)
        if not d.FeatureManager.InsertRefPlane(8,x,0,0.,0,0.): raise RuntimeError('轮心面')
        ap=feats(d)[-1][-1]
        ap.Name='轴心纵向基准面'
        d.ClearSelection2(True)
        ap.Select2(False,0)
        prop(d,'BlankRefGeom')
    else:ap=[f for nm,k,f in feats(d) if k=='RefPlane'][2]
    plane(d,1)
    ap.Select2(True,0)
    if not d.InsertAxis2(True):raise RuntimeError('旋转轴')
    ax=feats(d)[-1][-1]
    ax.Name='轮心轴线'
    d.ClearSelection2(True)
    ax.Select2(False,0)
    prop(d,'BlankRefGeom')
    d.ClearSelection2(True)
    return ax

def _gap(d,i,ax):
    x,mid,n,m,b,cb,hand,_=GEAR[i]
    x*=.001
    r=m*n/cb/2000
    rt=r+m*.001
    rf=r-1.25*m*.001
    beta=acos(cb)
    a=atan(tan(pi/9)/cb)
    rb=r*cos(a)
    def half(rad):
        t=acos(min(1.,rb/rad))
        return pi/(2*n)+tan(a)-a-(tan(t)-t)-.00007/r
    def pt(rad,az):
        return (x+rad*cos(az),rad*sin(az),0.)
    # 两侧分度圆各退 0.070 mm。基圆以下用单独直线过渡。
    sm=d.SketchManager
    fm=d.FeatureManager
    k0=sqrt(max(0.,(rf/rb)**2-1))
    k1=sqrt(((rt+.00090)/rb)**2-1)
    rr=[rb*sqrt(1+(k0+(k1-k0)*j/13)**2) for j in range(14)]
    profiles=[]
    num=7 if i in (0,1) else 5
    for j in range(num):
        y=(mid+b*(j/(num-1)-.5))*.001
        plane(d,0)
        if not fm.InsertRefPlane(264,y,0,0.,0,0.):raise RuntimeError('截面基准面')
        ref=feats(d)[-1][-1]
        ref.Name='齿形横截面'+str(j+1)
        d.ClearSelection2(True)
        ref.Select2(False,0)
        sm.InsertSketch(True)
        sm.AddToDB=True
        try:
            xf=sm.ActiveSketch.ModelToSketchTransform.ArrayData
            if abs(xf[11]-y)>1e-7:raise RuntimeError('截面位置')
            shift=-hand*(y-mid*.001)*tan(beta)/r+tau*(n//6+int(i==3)*2)/n+PHASE.get(i,0.)
            lo=[pt(z,shift+half(z)) for z in rr]
            hi=[pt(z,shift+tau/n-half(z)) for z in rr]
            for seq in (lo,hi[::-1]):
                if not sm.CreateSpline2(dbl([t for p in seq for t in p]),True):raise RuntimeError('渐开线')
            if not sm.CreateLine(*lo[-1],*hi[-1]):raise RuntimeError('齿顶')
            p=pt(rf,shift+half(rf))
            q=pt(rf,shift+tau/n-half(rf))
            if rf<rb:
                if not sm.CreateLine(*p,*lo[0]):raise RuntimeError('左齿根过渡')
                if not sm.CreateLine(*hi[0],*q):raise RuntimeError('右齿根过渡')
            if not sm.CreateArc(x,0.,0.,*p,*q,1):raise RuntimeError('齿根圆')
        finally:sm.AddToDB=False
        d.ClearSelection2(True)
        sm.InsertSketch(True)
        f=feats(d)[-1][-1]
        f.Name='渐开线齿槽截面'+str(j+1)
        profiles.append((f,(lo[5][0],lo[5][1],-y)))
        d.ClearSelection2(True)
        ref.Select2(False,0)
        prop(d,'BlankRefGeom')
        d.ClearSelection2(True)
    for j,(f,loc) in enumerate(profiles):
        if not d.Extension.SelectByID2(f.Name,'SKETCH',*loc,j!=0,1,null,0):raise RuntimeError('选截面')
        d.SelectionManager.SetSelectionPoint2(j+1,1,*loc)
    gap=fm.InsertCutBlend(False,False,False,1.,0,0,False,0.,0.,0,True,True)
    _checked(gap,('右旋' if hand==1 else '左旋')+'渐开线齿槽放样')
    d.ClearSelection2(True)
    if not ax.Select2(False,1) or not gap.Select2(True,4):raise RuntimeError('阵列元素')
    pat=fm.FeatureCircularPattern4(n,tau,False,'',True,True,False)
    _checked(pat,'圆周阵列'+str(n)+'齿')
    d.ClearSelection2(True)

def build(sw,d,i):
    sm=d.SketchManager
    sm._FlagAsMethod('CreateSpline2','CreateArc','CreateLine','CreateCornerRectangle')
    d._FlagAsMethod('ClearSelection2')
    _turned(d,i)
    _keys(d,i)
    ax=_axis(d,i)
    if i in GEAR:_gap(d,i,ax)
    prop(d,'EditRebuild3')
    solids=partdoc(d).GetBodies2(0,False)
    if not solids or len(solids)!=1:raise RuntimeError('实体个数错误')
    vol=solids[0].GetMassProperties(1.)[3]*1e9
    say('drive',i,'mm3',vol)
    return vol
