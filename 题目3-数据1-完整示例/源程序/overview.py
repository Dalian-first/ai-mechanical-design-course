"""用本题的计算结果、SW 截图和 DXF 渲染图生成可跳转总览。"""
from pathlib import Path
import json,io,sys
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor
from PIL import Image
from pypdf import PdfWriter,PdfReader
from pypdf.annotations import Link
from pypdf.generic import Fit
import pypdfium2 as pdf
root=Path(__file__).resolve().parent.parent
calc=json.loads((root/'源程序'/'复算结果.json').read_text('utf8'))
photos=root/'三维'
prev=root/'预览'
for file,name in [('msyh','norm'),('msyhbd','bold')]:
 pdfmetrics.registerFont(TTFont(name,'C:/Windows/Fonts/'+file+'.ttc',subfontIndex=0))
ink='#10293b';green='#007967';mid='#415767';hair='#cdd9dd';blue='#17538b';white='#ffffff';amber='#9d570c'
W=960;H=660
buf=io.BytesIO()
c=Canvas(buf,pagesize=(W,H),pageCompression=1)
links=[]
def tx(x,y,s,size=12,color=ink,b=False,right=False):
 c.setFont('bold' if b else 'norm',size)
 c.setFillColor(HexColor(color))
 (c.drawRightString if right else c.drawString)(x,H-y,s)
def rule(x,x1,y,col=hair,lw=.85):
 c.setStrokeColor(HexColor(col));c.setLineWidth(lw);c.line(x,H-y,x1,H-y)
def rect(x,y,w,h,col):
 c.setFillColor(HexColor(col));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def photo(path,x,y,w,h):
 im=Image.open(path).convert('RGB')
 im.thumbnail((round(w*3),round(h*3)),Image.Resampling.LANCZOS)
 c.drawImage(ImageReader(im),x,H-y-h,w,h,preserveAspectRatio=True,anchor='c')
def target(x,y,w,h,dest):
 links.append(((x,H-y-h,x+w,H-y),dest))
def top(ind,label):
 rect(39,27,4,15,green)
 tx(52,39,'机械设计课程设计     /     题目 03      数据 01',11,mid,True)
 tx(920,39,label+'     /     '+ind,11,green,True,True)
 rule(39,921,55)
def begin():
 top('01','设计总览')
 photo(photos/'SW_open.png',521,68,400,280)
 tx(39,113,'带式运输机传动装置',34,ink,True)
 tx(40,145,'展开式二级斜齿圆柱齿轮减速器',16,green,True)
 tx(40,178,'工作拉力 2 000 N     /     带速 2.30 m/s     /     卷筒直径 330 mm',12,mid)
 rule(40,491,199)
 for x,lab,val in [(40,'电机额定功率','5.5 kW'),(187,'输出转速',f"{calc['power'][-1][0]:.2f} r/min"),(366,'带速偏差',f"{calc['err']:+.2f}%")]:
  tx(x,226,lab,11,mid)
  tx(x,257,val,20,green if x==366 else ink,True)
 rule(40,491,277)
 tx(40,302,'两级中心距为 120 mm 和 140 mm，总传动比为 10.7617。',12,ink)
 tx(40,324,'按电机满载转速回算，带速 2.312 m/s，符合 ±5% 的要求。',12,ink)
 tx(39,376,'彩色 CAD 图纸',16,ink,True)
 tx(921,375,'点击缩略图查看原幅图纸',11,mid,False,True)
 for i,(name,num) in enumerate([('减速器装配图','A0'),('下箱体','A1'),('中间轴','A2'),('低速大齿轮','A2')],1):
  x=39+(i-1)*224
  photo(next(prev.glob(f'{i:02d}-*.png')),x,392,210,149)
  tx(x,562,f'0{i}    '+name,11.8,ink,True);tx(x+210,562,num,11,mid,False,True)
  target(x,387,211,181,i+1)
 rule(39,921,582)
 for x,txt,key in [(39,'三维与工况','model'),(216,'计算说明书','report'),(390,'黑白打印图','print'),(565,'手绘草图底稿','sketch'),(747,'六向视图对照','views')]:
  tx(x,616,txt+'   →',12,green,True)
  target(x,590,163,39,key)
 c.showPage()
 top('02','结构与工况')
 tx(39,96,'传动路线与装配关系',23,ink,True)
 tx(40,125,'电动机经 LX3 联轴器驱动输入轴，再经两级斜齿轮减速，由输出轴通过 LX4 联轴器带动卷筒。',12,mid)
 photoset=[('closed','合盖外观','轴伸分列箱体两侧，底座设四个地脚孔。'),('open','沿剖分面开盖','三根平行轴依次布置，轴承由箱体支承。'),('mesh','两级齿轮啮合','高速级齿数为 25 与 91，低速级为 23 与 68。')]
 for i,(f,title,desc) in enumerate(photoset):
  x=39+i*300
  photo(photos/('SW_'+f+'.png'),x,143,282,198)
  tx(x,366,title,12.5,green,True);tx(x,388,desc,10.8,mid)
 rule(39,921,407)
 tx(39,437,'各轴的转速、功率与转矩',14,ink,True)
 tx(39,459,'按实际带速计算，功率与转矩均取各轴的输入值。',10.6,mid)
 cols=[48,251,374,500]
 rect(39,473,472,23,'#e7f0f1')
 for j,t in enumerate(['位置','转速 / (r/min)','功率 / kW','转矩 / (N·m)']):tx(cols[j],489,t,10.5,ink,True,j>0)
 for i,(a,row) in enumerate(zip(['电动机轴','Ⅰ  输入轴','Ⅱ  中间轴','Ⅲ  输出轴','卷筒轴'],calc['power'])):
  v,pi,po,ti,to=row
  yy=513+i*22
  for j,t in enumerate([a,f'{v:.2f}',f'{pi:.3f}',f'{ti:.2f}']):tx(cols[j],yy,t,10.7,ink,False,j>0)
  rule(39,511,yy+6)
 tx(548,437,'工况与校核范围',14,ink,True)
 for i,t in enumerate(['连续单向，轻微振动，空载起动。每年按 300 天、','单班 8 小时计，8 年累计 19 200 小时。','按实际带速所需功率 5.274 kW，额定余量约 4.29%。','卷筒端轴径暂取 55 mm，配装前需核实实际接口。','三维仅含减速器，零件按固定位置装配。齿根、轴承','与螺纹有所简化。齿轮每级抽查 8 个位置，连续运动','及受载变形仍需另行验证。']):
  tx(548,466+21*i,t,11.4,mid if i<4 else ink)
 rule(39,921,622)
 tx(39,644,'说明书和网格草图均为电子底稿，课程要求本人手写、手绘。',10.8,amber)
 tx(920,644,'装配截图取自本组 SolidWorks 2024 模型',10.3,mid,False,True)
 c.showPage();c.save()
begin()
with pdf.PdfDocument(buf.getvalue()) as pv:
 for i,n in enumerate(['整套总览','装配与工况']):
  pg=pv[i]
  pg.render(scale=1.5).to_pil().save(prev/(n+'.png'))

doc=next((root/'说明书').glob('*手写底稿.pdf'))
assert len(PdfReader(doc).pages)==21
src=PdfReader(doc)
writer=PdfWriter()
writer.add_metadata({'/Title':'题目 3 数据 1｜带式运输机传动装置设计｜整套预览','/Author':'机械设计师'})
writer.append(io.BytesIO(buf.getvalue()),outline_item='总览与目录',import_outline=False)
writer.add_outline_item('传动路线与装配关系',1)
dest={'model':1}
parts=[
 ('cad','彩色 CAD 图纸',root/'彩色CAD图册.pdf'),
 ('report','计算说明书 · 手写底稿',doc),
 ('print','黑白打印图',root/'四张图纸合订本.pdf'),
 ('sketch','A1 网格草图 · 手绘参考',next((root/'图纸').glob('05-*.pdf'))),
 ('views','六向投影与视图取舍',root/'六向投影与视图取舍.pdf')]
for key,title,p in parts:
 dest[key]=len(writer.pages)
 writer.append(str(p),outline_item=title,import_outline=key in ['cad','print','report'])
for bbox,loc in links:
 writer.add_annotation(page_number=0,annotation=Link(rect=bbox,target_page_index=dest.get(loc,loc),fit=Fit.fit()))
name=root/'整套预览.pdf'
writer.write(str(name))
writer.close()
q=PdfReader(name)
def indices(doc,n):
 ids={p.indirect_reference.idnum:i for i,p in enumerate(doc.pages)}
 return [ids[v.get_object()['/Dest'][0].idnum] for v in doc.pages[n].get('/Annots',[])]
assert indices(q,0)==[2,3,4,5,1,6,27,31,32]
assert indices(q,7)==[i+6 for i in indices(src,1)] and len(indices(q,7))==33
assert len(q.pages)==33
with pdf.PdfDocument(str(name)) as new:
 for key,_,fn in parts:
  with pdf.PdfDocument(str(fn)) as source:
   for i,pg in enumerate(source):
    copy=new[dest[key]+i]
    scale=570/pg.get_width()
    assert bytes(pg.render(scale=scale).buffer)==bytes(copy.render(scale=scale).buffer)
print(len(q.pages),'pages. Verified index, internal links and page images.',dest)
