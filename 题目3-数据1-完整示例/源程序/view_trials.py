"""题3数据1。观察者方位 v 与画面向右 u 为世界坐标，向上为 v × u。
对比未剖的六面基本投影。简化外形只供选择方向，不输出加工图。
Python 3.12, CadQuery 2.6.1。运行本文件后运行 view_sheet.py。
"""
from housing_project import project, r, cq, here, json
import math

def axis_cross(v,u):
    return tuple(v[i-2]*u[i-1]-v[i-1]*u[i-2] for i in range(3))
def neg(v): return tuple(-n for n in v)

def candidates(v,u):
    h=axis_cross(v,u)
    yield '前', v,u
    yield '后', neg(v),neg(u)
    yield '左', neg(u),v
    yield '右', u,neg(v)
    yield '上', h,u
    yield '下', neg(h),u

def surfaces():
    r.housing()
    yield '下箱体',next(o for name,o,*_ in r.items if name=='Lower_housing'),(0,-1,0),(1,0,0)
    r.lids()
    # 仅投影箱体、外附件、盖板、外露轴端和键。如装配图投影发生变化，需同步核对。
    p1=r.cy(0,-110,-40,15).fuse(r.cy(0,-40,-24,17.5))
    p2=r.cy(260,238,254,30).fuse(r.cy(260,254,364,27.5))
    k1=r.keystock(0,-75,8,7,56,11,True)
    k2=r.keystock(260,309,16,10,100,21.5,True)
    outside=cq.Compound.makeCompound([o for _,o,*_ in r.items]+[p1.cut(k1),p2.cut(k2),k1,k2])
    yield '装配外观',outside,(0,-1,0),(1,0,0)
    # 沿用三维源模型的各段、槽及孔，投影时以齿顶圆柱代替齿形，省去渐开线。
    def tip(i):
        x,y,n,m,b,cb,_=r.gear_data[i]
        return r.cy(x,y-b/2,y+b/2,m*n/(2*cb)+m)
    saved=r.gear
    try:
        r.gear=tip
        r.drivetrain()
    finally:
        r.gear=saved
    for label,match,v in [('中间轴','S2_Z23_LH',(0,0,1)),('低速大齿轮','Gear_Z68_RH',(1,0,0))]:
        yield label,next(o for name,o,*_ in r.items if name==match),v,(0,1,0)

def arc_length(e):
    if e[1]=='line': return math.hypot(e[4]-e[2],e[5]-e[3])
    return e[4]*math.radians(360 if e[1]=='circle' else (e[6]-e[5])%360)
def main():
    records={}
    for name,shape,v,u in surfaces():
        group={}
        for key,view,right in candidates(v,u):
            curves=project(shape,view,right)
            lengths={k:round(sum(arc_length(e) for e in curves if e[0]==k),2) for k in ('V','H')}
            group[key]=dict(observer=view,right=right,up=axis_cross(view,right),lengths=lengths,curves=curves)
            print(name,key,view,len(curves),lengths,flush=True)
        records[name]=group
    (here/'view_trials.json').write_text(json.dumps(records,ensure_ascii=False,separators=(',',':')),'utf8')
if __name__=='__main__': main()
