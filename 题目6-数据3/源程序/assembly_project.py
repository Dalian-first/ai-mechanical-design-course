"""闭盖投影及 A—A 水平剖面。使用三维/reducer.py 的箱体和端盖实体，与同目录 housing_project.py 共用消隐投影。
以 z = 0 处下箱座的实际剖分面作为剖面轮廓，剖面线避开孔口。
"""
from housing_project import project,r,cq,here,json,atan2,degrees
from math import ceil
r.housing()
r.lids()
def joint_face(part):
    shape=[]
    for face in part.Faces():
        box=face.BoundingBox()
        if max(abs(box.zmin),abs(box.zmax))>1e-6:continue
        edges=[]
        segments=[]
        for e in face.Edges():
            def xy(p):return [round(p.x,6),round(p.y,6)]
            if e.geomType()=='LINE':
                p=xy(e.startPoint())+xy(e.endPoint())
                edges.append(['line',*p]);segments.append(p)
            elif e.geomType()=='CIRCLE':
                c=e.arcCenter()
                pt=[*xy(c),round(e.radius(),6)]
                if e.IsClosed():edges.append(['circle',*pt])
                else:
                    def arg(t):
                        p=e.positionAt(t)-c
                        return degrees(atan2(p.y,p.x))%360
                    a,m,b=map(arg,(0,.5,1))
                    if (m-a)%360>(b-a)%360:a,b=b,a
                    edges.append(['arc',*pt,round(a,5),round(b,5)])
                n=max(5,ceil(e.Length()/.6))
                pts=[xy(e.positionAt(i/n)) for i in range(n+1)]
                segments.extend([a+b for a,b in zip(pts,pts[1:])])
            else:raise ValueError(e.geomType())
        shape.append([edges,segments])
    if not shape:raise ValueError('没有找到 z=0 剖分面')
    return shape
# 消隐时只需考虑外露轴段和键，全部齿轮均在闭合箱内。
solidparts=[obj for name,obj,col,tag in r.items]
def cyl(a,b,d):return r.cx(a,b,64,0,d/2)
s1=cyl(-337,-257,35).fuse(cyl(-257,-237,40))
s3=r.cy(140,181,201,30).fuse(r.cy(140,201,286,27.5))
k1=cq.Workplane('XY',origin=(-297,64,12.5)).slot2D(70,10).extrude(8).val()
k3=r.keystock(140,243.5,16,10,70,21.5,True)
solidparts.extend((s1.cut(k1),s3.cut(k3),k1,k3))
solid=cq.Compound.makeCompound(solidparts)
bb=solid.BoundingBox()
extent=[round(k,3) for k in (bb.xlen,bb.ylen,bb.zlen)]
print('Assembly envelope',extent)
records={'size':extent,'caps':{}}
for name,obj,col,tag in r.items:
    if not name.startswith(('Endcap','Input_carrier','Input_endcap','Seal_','Retaining_ring_')):continue
    print(name,flush=True)
    faces=[]
    for f in cq.Workplane("XY").newObject([obj]).section().faces().vals():
        pts=[]
        for e in f.Edges():
            if e.geomType()=='LINE':
                p,q=e.startPoint(),e.endPoint()
                pts.append([round(v,4) for v in (p.x,p.y,q.x,q.y)])
            else:raise ValueError(e.geomType())
        faces.append(pts)
    records['caps'][name]=faces
records['section']=joint_face(next(obj for name,obj,col,tag in r.items if name=='Lower_housing').clean())
for name,view,right in [('front',(0,-1,0),(1,0,0)),('left',(-1,0,0),(0,-1,0)),('iso',(-1,1,.90),(-1,-1,0))]:
    records[name]=[i for i in project(solid,view,right) if i[0]=='V']
    print(name,len(records[name]),flush=True)
(here/'assembly_views.json').write_text(json.dumps(records),encoding='utf8')

