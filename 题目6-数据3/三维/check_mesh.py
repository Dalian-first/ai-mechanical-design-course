"""标称轴交角及中心距下，检查两齿圈无载按理想速比转动时的离散相交体积。"""
from reducer import gear,gear_data
def sample():
 for i in (0,2):
  a,b=gear(i),gear(i+1)
  x1,x2=gear_data[i][0],gear_data[i+1][0]
  n1,n2=gear_data[i][2],gear_data[i+1][2]
  for k in range(8):
   if i==0:
    aa=a.rotate((0,64,0),(1,64,0),360*k/(8*n1))
    bb=b.rotate((0,0,0),(0,1,0),360*k/(8*n2))
   else:
    aa=a.rotate((x1,0,0),(x1,1,0),360*k/(8*n1))
    bb=b.rotate((x2,0,0),(x2,1,0),-360*k/(8*n2))
   vol=aa.intersect(bb).Volume()
   print(f'pair {i+1}-{i+2}, pitch {k}/8, common volume {vol:.6f} mm3',flush=True)
   assert vol<1e-3
if __name__=='__main__':sample()

