"""检查标称中心距、无载、按理想速比转动时两个齿圈的离散相交体积，非动态接触仿真。"""
from reducer import gear, gear_data
def sample():
 for index in (0,2):
  a,b=gear(index),gear(index+1)
  x1=gear_data[index][0]; x2=gear_data[index+1][0]
  n1,n2=gear_data[index][2],gear_data[index+1][2]
  for k in range(4):
   aa=a.rotate((x1,0,0),(x1,1,0),360*k/(4*n1))
   bb=b.rotate((x2,0,0),(x2,1,0),-360*k/(4*n2))
   vol=aa.intersect(bb).Volume()
   print(f'pair {index+1}-{index+2}, pitch {k}/4, common volume {vol:.6f} mm3',flush=True)
   assert vol<1e-3
if __name__=='__main__': sample()
