"""由题目6数据3减速器实体重新生成下箱体图，单位 mm，以 CadQuery 2.6.1 使用。"""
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

def section(shape,x):
    """垂直于 X 的剖切，沿 +X 观察，二维图上向右为 -Y。"""
    cut=cq.Workplane("YZ",origin=(x,0,0)).newObject([shape]).section()
    faces=[]
    for face in cut.faces().vals():
        polygons=[]
        for wire in face.Wires():
            pts=[]
            for e in wire:
                path=[e.startPoint(),e.endPoint()] if e.geomType()=='LINE' else e.sample(.02)[0]
                if e.IsClosed(): path.append(path[0])
                if not pts:pts.extend(path);continue
                if (pts[-1]-path[0]).Length>1e-5 and (pts[-1]-path[-1]).Length>1e-5:
                    pts.reverse()
                if (pts[-1]-path[0]).Length>1e-5:path.reverse()
                if (pts[-1]-path[0]).Length>1e-5:raise ValueError('section gap')
                pts.extend(path[1:])
            if (pts[-1]-pts[0]).Length>1e-5:raise ValueError('section not closed')
            polygons.append([(round(-v.y,4),round(v.z,4)) for v in pts])
        faces.append(polygons)
    return faces

if __name__=='__main__':
    r.housing()
    part=next(obj for name,obj,_,_ in r.items if name=='Lower_housing').clean()
    b=part.BoundingBox()
    d={'size':[round(val,3) for val in (b.xlen,b.ylen,b.zlen)]}
    for k,v,u in [('front',(0,-1,0),(1,0,0)),('plan',(0,0,1),(1,0,0)),('left',(-1,0,0),(0,-1,0)),('right',(1,0,0),(0,1,0))]:
        d[k]=project(part,v,u)
        print(k,len(d[k]))
    d['section']=section(part,140)
    print('Lower housing',d['size'],'section faces',len(d['section']))
    (here/'housing_views.json').write_text(json.dumps(d,ensure_ascii=False),encoding='utf-8')

