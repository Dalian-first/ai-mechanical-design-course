"""从同轴式三维装配模型提取外观投影、箱座面和剖切轮廓。先运行本程序，再运行 housing.py 与 assembly.py。
运行环境为 Python 3.12、CadQuery 2.6.1，与三维建模环境相同。"""
import json, sys
from pathlib import Path
from math import atan2, degrees
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/"三维"))
import reducer as r
import cadquery as cq
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
from OCP.BRepLib import BRepLib
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector

def project(shape,direction,right):
    alg=HLRBRep_Algo()
    alg.Add(shape.wrapped)
    alg.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(),gp_Dir(*direction),gp_Dir(*right))))
    alg.Update()
    alg.Hide()
    paths={}
    for l,methods in [('V',('VCompound','OutLineVCompound')),('H',('HCompound','OutLineHCompound'))]:
        conv=HLRBRep_HLRToShape(alg)
        for method in methods:
            handle=getattr(conv,method)()
            if handle.IsNull():continue
            BRepLib.BuildCurves3d_s(handle,1.e-7)
            for e in cq.Shape.cast(handle).Edges():
                if e.Length()<.01:continue
                def add(kind,*p):
                    nums=tuple(round(i,5) for i in p)
                    if kind=="line" and nums[0:2]>nums[2:4]:nums=nums[2:4]+nums[0:2]
                    paths.setdefault((kind,*nums),l)
                if e.geomType()=='CIRCLE':
                    c=e.arcCenter()
                    if e.IsClosed():add("circle",c.x,c.y,e.radius())
                    else:
                        def angle(t):
                            q=e.positionAt(t)-c
                            return degrees(atan2(q.y,q.x))%360
                        a,m,b=map(angle,(0,.5,1))
                        if (m-a)%360>(b-a)%360:a,b=b,a
                        add('arc',c.x,c.y,e.radius(),a,b)
                else:
                    pts=[e.startPoint(),e.endPoint()] if e.geomType()=="LINE" else e.sample(.03)[0]
                    for v,w in zip(pts,pts[1:]):add('line',v.x,v.y,w.x,w.y)
    return [[layer,*k] for k,layer in paths.items()]


def section(shape,plane,level):
    """闭环按线段和圆弧的顺序离散，仅用于确定剖面线交点和剖面轮廓。"""
    cut=cq.Workplane(plane,origin=(level,0,0) if plane=='YZ' else (0,0,level)).newObject([shape]).section()
    result=[]
    for face in cut.faces().vals():
        loops=[]
        for wire in face.Wires():
            points=[]
            for edge in wire:
                samples=[edge.startPoint(),edge.endPoint()] if edge.geomType()=='LINE' else list(edge.sample(.012)[0])
                if edge.IsClosed():samples.append(samples[0])
                if points:
                    if (points[-1]-samples[-1]).Length<1e-4:samples.reverse()
                    if (points[-1]-samples[0]).Length>=1e-4:points.reverse()
                    if (points[-1]-samples[-1]).Length<1e-4:samples.reverse()
                    assert (points[-1]-samples[0]).Length<1e-4,(points[-1],samples[0])
                    points.extend(samples[1:])
                else:points.extend(samples)
            assert (points[-1]-points[0]).Length<1e-4
            loops.append([(round(v.y,4),round(v.z,4)) if plane=='YZ' else (round(v.x,4),round(v.y,4)) for v in points[:-1]])
        result.append(loops)
    assert result
    return result

def views():
    r.housing()
    base=next(obj for name,obj,_,_ in r.items if name=='Lower_housing')
    d={}
    for n,v,u in [('front',(0,-1,0),(1,0,0)),('plan',(0,0,1),(1,0,0)),('right',(1,0,0),(0,1,0))]:
        d[n]=project(base,v,u)
        print(n,len(d[n]),flush=True)
    d['cross']=section(base,'YZ',0.)
    d['plan_cut']=section(base,'XY',-.001)
    r.lids()
    # 投影时只取箱外传动段和可见的平键，避免经过整个齿面的无效消隐计算
    a=r.cy(0,-120,-40,17.5).fuse(r.cy(0,-40,-8,20))
    b=r.cy(0,315,484,30)
    ka=r.keystock(0,-80,10,8,70,12.5,True)
    kb=r.keystock(0,414,18,11,125,23,True)
    solid=cq.Compound.makeCompound([obj for name,obj,col,tag in r.items]+[a.cut(ka),ka,b.cut(kb),kb,r.ring(0,315,344,35,30)])
    for n,v,u in [('whole_front',(0,-1,0),(1,0,0)),('whole_left',(-1,0,0),(0,-1,0)),('iso',(1,-1,1),(1,1,0))]:
        d[n]=[i for i in project(solid,v,u) if i[0]=='V']
        print(n,len(d[n]),flush=True)
    (here/'casting_views.json').write_text(json.dumps(d,separators=(',',':')),encoding='utf8')
if __name__=='__main__':views()
