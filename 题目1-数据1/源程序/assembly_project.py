"""生成箱体外观正视及左视可见轮廓，内部结构在水平剖面单列表达。"""
from housing_project import project,r,cq,here,json
r.housing();r.lids()
# 仅保留外部可见段，无需投影油池内部的齿
p1=r.cy(0,-110,-40,15).fuse(r.cy(0,-40,-24,17.5))
p2=r.cy(260,238,254,30).fuse(r.cy(260,254,364,27.5))
k1=r.keystock(0,-75,8,7,56,11,True)
k2=r.keystock(260,309,16,10,100,21.5,True)
solid=cq.Compound.makeCompound([obj for name,obj,col,tag in r.items]+[p1.cut(k1),p2.cut(k2),k1,k2])
records={}
for name,view,right in [('front',(0,-1,0),(1,0,0)),('left',(-1,0,0),(0,1,0))]:
 # 左视时图右是 -Y，因此校正投影方向
 if name=='left':right=(0,-1,0)
 records[name]=[i for i in project(solid,view,right) if i[0]=='V']
 print(name,len(records[name]),flush=True)
(here/'assembly_views.json').write_text(json.dumps(records),encoding='utf8')
