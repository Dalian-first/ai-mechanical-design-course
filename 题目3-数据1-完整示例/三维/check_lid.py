"""复核起盖螺钉落位，输出带两处简化螺纹底孔的上盖。坐标为三维总装坐标。"""
from reducer import *
out=root.parent/'核对记录'
loglines=[]
def record(t):loglines.append(t);print(t,flush=True)
def check():
 housing()
 lid=next(s for n,s,c,t in items if n=='Upper_housing')
 base=next(s for n,s,c,t in items if n=='Lower_housing')
 original=lid.Volume()
 record('俯视底板左下理论角对应总装平面坐标 (−95, −30)。以下长度单位 mm。')
 record('两处竖直起盖螺纹通孔仅在上盖。以名义直径 10 检查材料和支承，以直径 24 检查上方局部操作空间。')
 positions=[(-75,169),(408,45)]
 assert not set(positions).intersection(pins)
 for x,y in positions:
  assert min(sqrt((x-u)**2+(y-v)**2) for u,v in pins)>=124
  assert min(sqrt((x-u)**2+(y-v)**2) for u,v,h in joint)>50
  t=cz(x,y,0,16,5)
  nominal=t.Volume()
  assert abs(lid.intersect(t).Volume()-nominal)<.01
  pad=cz(x,y,-3,0,5)
  assert abs(base.intersect(pad).Volume()-pad.Volume())<.01
  probe=cz(x,y,16.01,60,12)
  assert lid.intersect(probe).Volume()<1e-5
  for n,s,c,tg in items:
   if n.startswith('Joint_bolt') or n.startswith('Pin'):assert s.intersect(probe).Volume()<1e-5
  # 8.5 仅表示 M10 粗牙底孔，完整螺纹要求以技术注释为准。
  lid=lid.cut(cz(x,y,-1,17,4.25))
  record(f'图面 ({x+95}, {y+30}) → 总装 ({x}, {y})。凸缘厚 16，下箱体顶面完整，上方 24 直径检查圆柱无体积干涉。')
 assert len(lid.Solids())==1 and lid.isValid()
 assert abs(original-lid.Volume()-2*pi*4.25**2*16)<.05
 name=root/'上箱盖-起盖孔定位.step'
 lid.exportStep(str(name))
 solid=cq.importers.importStep(str(name)).val()
 assert solid.isValid() and abs(solid.Volume()-lid.Volume())<.01
 record(f'两处底孔共去除 {original-lid.Volume():.3f} mm³。上盖单件 STEP 已回读。')
 record('拆盖时临时使用两只 M10×25 平端螺钉。仅复核位置与局部几何，不代表螺纹强度或实际工具操作验证。')
 record('SW2024 名义装配及两个同名总装 STEP 保留简化表达。补充上盖 STEP 使用总装坐标，单独给出起盖孔。')
 (out/'起盖孔复核.txt').write_text('\n'.join(loglines)+'\n','utf-8-sig')
if __name__=='__main__':check()
