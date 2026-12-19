"""总装 STEP 重读，检测包含轴承子件在内的不同实体，并按名义模型记录局部间隙。"""
from pathlib import Path
from itertools import combinations
import json
import cadquery as cq
root=Path(__file__).resolve().parent
def read(name):
 return cq.importers.importStep(str(name)).val()
def pairs():
 obj=read(root/'T6D3_closed.step')
 ss=obj.Solids()
 bs=[i.BoundingBox() for i in ss]
 count=0
 candidate=0
 errors=[]
 for i,j in combinations(range(len(ss)),2):
  count+=1
  A,B=bs[i],bs[j]
  if any(min(getattr(A,k+'max'),getattr(B,k+'max'))-max(getattr(A,k+'min'),getattr(B,k+'min'))<1e-5 for k in 'xyz'):continue
  candidate+=1
  overlap=abs(ss[i].intersect(ss[j]).Volume())
  if overlap>1e-3:errors.append((i,j,overlap))
 print('T6D3_closed.step solids',len(ss),'pairs',count,'candidates',candidate,'overlaps',len(errors),flush=True)
 assert not errors,errors
def gaps():
 # 单件毫米坐标与定位表的米制位移换算至 z=0 为分箱面的总装坐标。
 entries=json.loads((root/'SW2024'/'components.json').read_text())
 def part(tag):
  k=1 if tag=='Oil_slinger_3_2' else 0
  n='T6D3_'+('Oil_slinger_3_1' if k else tag)
  f=root/'SW2024'/(n+'.step')
  ofs=tuple(1000*x for x in [a[3] for a in entries if a[0]==n][k])
  return read(f).translate(ofs).rotate((0,0,0),(1,0,0),90)
 names=[
 ('Gear_Z51_bevel','S3_output',4),
 ('Gear_Z51_bevel','Oil_slinger_3_2',4),
 ('Gear_Z51_bevel','Lower_housing',10),
 ('Gear_Z69_RH','Lower_housing',13),
 ('Endcap_1_0','Endcap_2_0',2.99),
 ('Endcap_1_1','Endcap_2_1',2.99),
 ('S1_bevel_Z19','Spacer_2',40),
 ('S1_bevel_Z19','S2_Z22_LH',40)]
 for an,bn,limit in names:
  a=part(an)
  b=part(bn)
  d=a.distance(b)
  print(f'{an} ↔ {bn} = {d:.6f} mm',flush=True)
  assert d>=limit,(an,bn,d,limit)
if __name__=='__main__':pairs();gaps()

