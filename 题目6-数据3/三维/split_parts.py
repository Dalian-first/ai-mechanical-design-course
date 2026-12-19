from reducer import *
import shutil
drivetrain();bearings();housing();lids()
folder=root/'SW2024'
folder.mkdir(exist_ok=False)
instances=[]
unique={}
for name,obj,col,tg in items:
 for j,shape in enumerate(obj.Solids(),1):
  objS=shape.rotate((0,0,0),(1,0,0),-90)
  bbox=objS.BoundingBox()
  center=bbox.center.toTuple()
  key=tuple(round(a,3) for a in (bbox.xlen,bbox.ylen,bbox.zlen,objS.Volume(),objS.Area()))+(col,)
  # 保持不同方向端盖、正反螺钉独立。平移重复件共享同一零件。
  if name.startswith('Cap_screw'):key+=(name.split('_')[3],)
  if name.startswith('Input_bolt'):key+=(name.split('_')[2],)
  if name.startswith('Endcap'):key+=(name,)
  if key not in unique:
   part='T6D3_'+name+('_'+str(j) if len(obj.Solids())>1 else '')
   filename=folder/(part+'.step')
   objS.exportStep(str(filename))
   unique[key]=[part,center]
  part,origin=unique[key]
  ofs=[round((a-b)/1000,10) for a,b in zip(center,origin)]
  hide=1 if (tg=='closed' or name.startswith(('Cap_screw','Input_bolt')) and not name.endswith(('3','4','5'))) else 0
  instances.append([part,col,hide,ofs])
(folder/'components.json').write_text(json.dumps(instances,indent=1))
print(len(unique),len(instances))


