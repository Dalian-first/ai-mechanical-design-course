"""复查导出的总装 STEP 与单件 STEP + 装配实例位移是否一致。检查实体有效性、体积、重心、外廓。"""
from pathlib import Path
from math import dist
import json
import cadquery as cq
root=Path(__file__).resolve().parent
folder=root/'SolidWorks'
def load(p):return cq.importers.importStep(str(p)).val()
def audit():
 entries=json.loads((folder/'components.json').read_text())
 parts={name:load(folder/(name+'.step')) for name in sorted({r[0] for r in entries})}
 for s in parts.values():assert len(s.Solids())==1 and s.isValid()
 proto={k:(v.Center().toTuple(),v.Volume()) for k,v in parts.items()}
 print('Valid unique parts',len(parts),flush=True)
 for which in ('closed','open'):
  model=load(root/('T8D2_'+which+'.step'))
  bbox=model.BoundingBox()
  shapes=model.Solids()
  invalid=[i for i,s in enumerate(shapes) if not s.isValid()]
  print(which,'solids',len(shapes),'invalid',invalid,'size',*[round(a,3) for a in (bbox.xlen,bbox.ylen,bbox.zlen)],'extent',*[round(a,3) for a in (bbox.xmin,bbox.ymin,bbox.zmin,bbox.xmax,bbox.ymax,bbox.zmax)],flush=True)
  assert not invalid
  refs=[]
  for s in shapes:
   x,y,z=s.Center().toTuple()
   refs.append(((x,z,-y),s.Volume()))
  diffs=[]
  for name,col,hidden,offset in entries:
   if which=='open' and hidden: continue
   center,volume=proto[name]
   new=tuple(a+1000*b for a,b in zip(center,offset))
   match=min(refs,key=lambda e:dist(e[0],new)+abs(volume-e[1])/volume)
   refs.remove(match)
   diffs.append((dist(match[0],new),abs(volume-match[1])/volume,name))
  assert not refs
  pos,relvol=max(q[0] for q in diffs),max(q[1] for q in diffs)
  print('Matches',len(diffs),'max centre error mm:',format(pos,'.4g'),'max relative volume error:',format(relvol,'.4g'),flush=True)
  assert pos<1e-3 and relvol<1e-5
if __name__=='__main__':audit()

