"""R03 装入状态下的唇形密封剖面，名义尺寸 mm。弹簧和骨架以轮廓包络表达。"""
from common import *
from math import pi,tau
def profile(i):
    x,rd,ro,a,s={114:(0,17.5,25,247.1,-1),150:(260,30,40,247.1,-1)}[i]
    # 从空气侧朝油侧，外圈直段贴合座孔，唇峰接触轴，油侧开口。
    sk=[(rd+2,0),(ro-.4,0),(ro,.4),(ro,7.6),(ro-.4,8),
        (ro-1.7,8),(ro-1.7,1.8),(rd+3.1,1.8),
        (rd+2.9,5.4),(rd+2.2,7.25),(rd+.85,7.25),
        (rd,5.8),(rd,5.65),(rd+1.25,2.1)]
    return x,[(x+r,a+s*y) for r,y in sk],s,a
def nominal_volume(i):
    x,pts,_,_=profile(i)
    return abs(sum(pi/3*(ya-yb)*((a-x)**2+(a-x)*(b-x)+(b-x)**2)
                   for (a,ya),(b,yb) in zip(pts,pts[1:]+pts[:1])))
def build(sw,d,i):
    x,pts,s,a=profile(i)
    sm=d.SketchManager
    sm._FlagAsMethod('CreateLine','CreateCenterLine')
    if not plane(d,1):raise RuntimeError('油封上视平面')
    sm.InsertSketch(True);sm.AddToDB=True
    def pt(u,v):return u*.001,v*.001,0.
    try:
        if not sm.CreateCenterLine(*pt(x,a-2*s),*pt(x,a+10*s)):raise RuntimeError('油封旋转基准')
        for p,q in zip(pts,pts[1:]+pts[:1]):
            if not sm.CreateLine(*pt(*p),*pt(*q)):raise RuntimeError('油封唇口线段')
    finally:sm.AddToDB=False
    nm='输入密封_35乘50乘8_朝A' if i==114 else '输出密封_60乘80乘8_朝A'
    f=feats(d)[-1]
    if f[1]=='ProfileFeature':f[2].Name=nm+'截面'
    d.ClearSelection2(True)
    f=d.FeatureManager.FeatureRevolve2(True,True,False,False,False,False,0,0,tau,0.,False,False,0.,0.,0,0.,0.,True,True,True)
    if not f:raise RuntimeError(nm)
    f.Name=nm
    d.ClearSelection2(True);prop(d,'EditRebuild3')
    vol=measure(d)
    if abs(vol-nominal_volume(i))>.1:raise RuntimeError(('密封体积',i,vol,nominal_volume(i)))
    return vol
