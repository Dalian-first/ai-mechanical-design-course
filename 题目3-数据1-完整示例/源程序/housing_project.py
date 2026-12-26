"""Regenerate the lower casting's 2D projections from the same reducer.py solids as the assembly."""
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
    cut=cq.Workplane("YZ",origin=(x,0,0)).newObject([shape]).section()
    polys=[]
    for face in cut.faces().vals():
        for wire in face.Wires():
            pts=[]
            for e in wire:
                if e.geomType()!='LINE':raise ValueError("Section requires non-linear edge support")
                if not pts: pts.extend([e.startPoint(),e.endPoint()])
                else:
                    a,b=e.startPoint(),e.endPoint()
                    if (pts[-1]-a).Length<1e-5: pts.append(b)
                    elif (pts[-1]-b).Length<1e-5: pts.append(a)
                    elif len(pts)==2:
                        pts.reverse()
                        pts.append(a if (pts[-1]-b).Length<1e-5 else b)
                    else:raise ValueError('section gap')
            polys.append([(round(v.y,4),round(v.z,4)) for v in pts])
    return polys

if __name__=='__main__':
    r.housing()
    part=next(obj for name,obj,_,_ in r.items if name=='Lower_housing')
    d={'centres':r.xaxes,'bearings':r.bearing_data,'bolts':r.joint,'pins':r.pins,'pcd':r.capPCD}
    for k,v,u in [('front',(0,-1,0),(1,0,0)),('plan',(0,0,1),(1,0,0)),('side',(1,0,0),(0,1,0))]:
        d[k]=project(part,v,u)
        print(k,len(d[k]))
    # C—C 为从左向右看的全剖。切面轮廓只确定剖面线范围，还要投影留下的右半箱体。
    # 平面在第三轴处，沿 +X 看，纸面右方为 -Y，上方仍为 +Z。
    xc=r.xaxes[-1]
    d['section']=section(part,xc)
    half=part.intersect(r.box(xc,500,-50,270,-200,0))
    d['cut_back']=[p for p in project(half,(-1,0,0),(0,-1,0)) if p[0]=='V']
    print('section',d['section'])
    (here/'housing_views.json').write_text(json.dumps(d,ensure_ascii=False),encoding='utf-8')
