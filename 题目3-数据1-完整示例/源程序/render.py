"""由最终 DXF 的模型空间和匿名尺寸块生成分层彩色预览与黑白工程图。"""
from pathlib import Path
import ezdxf,sys,io,math
from ezdxf.render.hatching import hatch_entity
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
import pypdfium2 as pdf
from pypdf import PdfWriter
root=Path(__file__).resolve().parent.parent
out=root/'图纸'
prev=root/'预览'
prev.mkdir(exist_ok=True)
sizes=[(1189,841),(841,594),(594,420),(594,420),(841,594)]
pdfmetrics.registerFont(TTFont('cn','C:/Windows/Fonts/hyswlongfangsong.ttf'))
pdfmetrics.registerFont(TTFont('iso','C:/Windows/Fonts/isocpeui.ttf'))
colors={1:'#ff4145',2:'#ffe462',3:'#3dfa6c',4:'#48e6fd',7:'#f5f6fa',8:'#414c58'}
def render(z,name,W,H,dark):
 ms=z.modelspace()
 stream=io.BytesIO()
 c=Canvas(stream,pagesize=(W*mm,H*mm),pageCompression=1)
 c.setAuthor('机械设计师')
 c.setTitle(name)
 c.scale(mm,mm)
 if dark:
  c.setFillColor(HexColor('#171f29'));c.rect(0,0,W,H,fill=1,stroke=0)
 def draw(e):
  t=e.dxftype();l=z.layers.get(e.dxf.layer)
  col=HexColor(colors[l.color] if dark else '#cbcbcb' if l.color==8 else '#000000')
  c.setFillColor(col);c.setStrokeColor(col)
  lw=l.dxf.lineweight/100
  c.setLineWidth(max(.23,lw)*1.18 if dark else lw)
  lt=l.dxf.linetype.upper()
  c.setDash([f*e.dxf.ltscale for f in {'AXIS_ISO':[12,2,1,2],'DASHED':[4,2]}.get(lt,[])])
  if t=='DIMENSION':
   for v in z.blocks.get(e.dxf.geometry):draw(v)
  elif t=='LINE':
   a,b=e.dxf.start,e.dxf.end;c.line(a.x,a.y,b.x,b.y)
  elif t=='CIRCLE':
   a=e.dxf.center;c.circle(a.x,a.y,e.dxf.radius)
  elif t=='ARC':
   x,y,_=e.dxf.center;r=e.dxf.radius
   c.arc(x-r,y-r,x+r,y+r,e.dxf.start_angle,(e.dxf.end_angle-e.dxf.start_angle)%360)
  elif t=='TEXT':
   p=e.dxf.insert;h=e.dxf.height
   cn=e.dxf.style=='ZH'
   hh=h*1024/715 if cn else h*2048/1320
   c.saveState();c.translate(p.x,p.y);c.rotate(e.dxf.rotation)
   c.setFont('cn' if cn else 'iso',hh)
   fn={0:c.drawString,1:c.drawCentredString,2:c.drawRightString}[e.dxf.halign]
   fn(0,-.305*hh if cn else -.5*h,e.dxf.text);c.restoreState()
  elif t=='SOLID':
   a,b,d=e.dxf.vtx0,e.dxf.vtx1,e.dxf.vtx2
   p=c.beginPath();p.moveTo(a.x,a.y);p.lineTo(b.x,b.y);p.lineTo(d.x,d.y);p.close()
   c.drawPath(p,fill=1,stroke=0)
  elif t=='HATCH':
   for a,b in hatch_entity(e,jiggle_origin=False):c.line(a.x,a.y,b.x,b.y)
  elif t=='LWPOLYLINE':
   a,b=e.get_points()
   assert a[4]==1 and b[4]==1
   c.circle((a[0]+b[0])/2,(a[1]+b[1])/2,(math.dist(a[:2],b[:2])+e.dxf.const_width)/2,stroke=0,fill=1)
  else:raise ValueError(t)
 for e in ms:draw(e)
 c.showPage();c.save()
 return stream.getvalue()
def create(nums):
 writer=PdfWriter()
 writer.add_metadata({'/Title':'带式运输机传动装置｜彩色 CAD 图册','/Author':'机械设计师'})
 for n in nums:
  p=next(out.glob(f'{n:02d}-*.dxf'))
  z=ezdxf.readfile(p)
  assert '中心线' in z.layers
  W,H=sizes[n-1]
  p.with_suffix('.pdf').write_bytes(render(z,p.stem,W,H,False))
  dark=render(z,p.stem,W,H,True)
  if n<5: writer.append(io.BytesIO(dark),outline_item=p.stem,import_outline=False)
  with pdf.PdfDocument(dark) as pv:
   pg=pv[0];w=[4756,3785,2970,2970,3364][n-1]
   im=pg.render(scale=w/pg.get_width()).to_pil().convert('RGB')
   im.save(prev/(p.stem+'.png'))
  print('PDF / PNG',p.stem)
 if nums==[1,2,3,4,5]:
  writer.write(str(root/'彩色CAD图册.pdf'))
 writer.close()
if __name__=='__main__':create(list(map(int,sys.argv[1:])) or list(range(1,6)))
