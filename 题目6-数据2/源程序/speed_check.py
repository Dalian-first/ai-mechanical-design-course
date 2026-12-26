"""第 2 组附页，依赖 reportlab 和 Windows 宋体、黑体。"""
from math import pi,sin,cos
from pathlib import Path
import json
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4
src=Path(__file__).resolve().parent
for k,n in [('cn','simsun.ttc'),('bold','simhei.ttf')]:pdfmetrics.registerFont(TTFont(k,'C:/Windows/Fonts/'+n))
def check(z,n):
 i=(51/19)*(69/22)*(z/23)
 v=n/i*8*80/60000
 g=z*sin(pi/z)/(23*sin(pi/23))
 top=v*pi/8/sin(pi/8)
 return [z,n,v,100*(v/.42-1),top*cos(pi/8)*g*cos(pi/23),top*g/cos(pi/z)]
rows=[check(67,960),check(66,960),check(66,965),check(66,970),check(66,1000)]
data=json.loads((src/'复算结果.json').read_text('utf8'))
assert abs(rows[1][2]-data['speed'])<1e-9
assert max(abs(x-y) for x,y in zip(rows[1][4:],data['polygon_effect']['estimated_bounds_at_960_mps']))<1e-9
(src/'链速复算.json').write_text(json.dumps(dict(columns=['Z','rpm','mean','error_pct','lo','hi'],cases=rows),indent=2),encoding='utf8')
c=Canvas(str(src.parent/'题目6数据2-链速校核补充页.pdf'),pagesize=A4)
c.setTitle('题目 6　数据 2　牵引链速度复核')
def put(y,s,f=11.3,k='cn'):
 assert pdfmetrics.stringWidth(s,k,f)<478,s
 c.setFont(k,f);c.drawString(61,y,s)
put(787,'链式运输机传动装置设计                                      题目 6　数据 2',10)
c.line(60,776,535,776)
put(738,'附录 B　牵引链平均速度与瞬时速度复核',18,'bold')
put(705,'1　按每转输送长度计算平均速度',13,'bold')
put(681,'工作链轮每转带动 8 节，输送长度为 8 × 80 = 640 mm。允许速度为 0.399～0.441 m/s。')
put(661,'设主动链轮为 23 齿，从动链轮为 Z 齿，电机转速为 n（r/min）。则')
put(638,'i = (51/19) × (69/22) × (Z/23)　　　　v = 0.640 n / (60 i)　（m/s）',12)
put(604,'2　两级链传动的多边形效应',13,'bold')
put(580,'按文献 [1] 第 9 章的几何关系，假设滚子链无伸长、无滑跳，各齿轮匀速传动。')
put(560,'令 g = Z sin(π/Z) / [23 sin(π/23)]，u = v (π/8) / sin(π/8)。两链相位独立取极值。')
put(537,'下界 = u cos(π/8) g cos(π/23)　　　　 上界 = u g / cos(π/Z)',12)
put(507,'各工况速度比较　　速度单位 m/s，电机转速单位 r/min',11,'bold')
for j,row in enumerate([['齿数 Z','电机转速','平均速度','偏差 / %','瞬时下界','瞬时上界']]+rows):
 y=480-j*25
 if j==2:c.setFillGray(.91);c.rect(60,y-7,475,25,fill=1,stroke=0);c.setFillGray(0)
 c.setFont('bold' if j in [0,2] else 'cn',10.8)
 for m,x in enumerate(row):
  s=str(x) if j==0 or m<2 else (f'{x:+.3f}' if m==3 else f'{x:.6f}')
  c.drawCentredString(99.5+79*m,y,s)
 c.setLineWidth(.4);c.line(60,y-7,535,y-7)
c.line(60,498,535,498)
put(316,'3　取值与适用条件',13,'bold')
put(290,'67 齿时平均速度更接近目标，但瞬时下界偏低。取 66 齿，960 r/min 时的速度下界')
put(270,'高于允许下限约 0.00021 m/s。这里的上下界是几何估计，未包含弹性、冲击和制造误差。')
put(242,'按所选链轮，若只考核平均速度，电机转速应处于 %.2f～%.2f r/min。'%(.399*960/rows[1][2],.441*960/rows[1][2]))
put(222,'若要求瞬时几何包络也满足限值，按两界反算，转速区间约为 959.50～969.55 r/min。')
put(194,'960 r/min 是额定满载转速。实际负载下应测转速和链速，不能以同步转速代替实测值。')
put(174,'若需调速，可将 965 r/min 作为闭环调试参考。调速器未计入原传动方案和三维装配。')
put(146,'实测建议：在稳定带载工况记录 100 节通过时间，按 8 m 除以时间求平均速度。瞬时')
put(126,'波动可用编码器配合链条位移测量，并同时检查松边垂度、两轮对中及防护罩间隙。')
c.line(60,95,535,95)
put(74,'依据　《机械设计》第十一版第 9 章，PDF 第 187～188 页。计算文件 speed_check.py。',10)
c.showPage();c.save()
