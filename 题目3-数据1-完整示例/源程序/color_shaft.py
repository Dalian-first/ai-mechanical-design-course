"""BT31-03 专用。读取既有的视图审查版，分层及建立可编辑标注。"""
from pathlib import Path
from math import *
import ezdxf
from ezdxf.render.hatching import hatch_entity
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
import pypdfium2 as pdf
import collections,io
root=Path(__file__).resolve().parent
origin=next((root/'基础图').glob('03-*.dxf'))
dest=root.parent/'图纸'/origin.name
doc=ezdxf.readfile(origin)
m=doc.modelspace();es=list(m)
assert len(es)==632 and es[180].dxf.text=='239 ±0.20' and es[409].get_measurement()==89
# ACI / 线宽 0.01mm
layers={
'轮廓线':(7,50),'中心线':(1,25),'尺寸标注':(3,25),'剖面线':(4,18),
'齿形细线':(7,18),'形位公差':(2,25),'表面结构':(2,25),'视图符号':(4,25),
'剖切位置':(1,50),'技术说明':(7,25),'表格文字':(4,25),'表格细线':(7,18),
'表格粗线':(7,50),'图框':(7,70),'图签':(7,25),'虚线':(2,25)}
doc.linetypes.add('AXIS_ISO',pattern=[17,12,-2,1,-2],description='Long dash, short dash')
for name,(aci,w) in layers.items():
 doc.layers.add(name,color=aci,linetype={'中心线':'AXIS_ISO','虚线':'DASHED'}.get(name,'Continuous'),lineweight=w)
def layer(i,e):
 t=e.dxftype();l=e.dxf.layer
 if i<74:
  return '图框' if l=='B' else '图签' if t=='TEXT' else '表格粗线' if l=='V' else '表格细线'
 if 480<=i<=500 or 511<=i<=620:
  return '表格文字' if t=='TEXT' else '表格粗线' if l=='V' else '表格细线'
 if i>=621 or i==501:return '技术说明'
 if 236<=i<=255 or 502<=i<=510:return '表面结构'
 if 218<=i<=235 or 277<=i<=306 or 410<=i<=424 or 434<=i<=442:return '形位公差'
 if 121<=i<=130:return '剖切位置' if l=='V' else '视图符号'
 if 117<=i<=120 or 307<=i<=314 or 361<=i<=363 or 450<=i<=452:return '视图符号'
 return {'V':'轮廓线','C':'中心线','D':'尺寸标注','F':'齿形细线','T':'尺寸标注'}[l]
def paint(e,n):
 e.dxf.layer=n;e.dxf.color=256;e.dxf.linetype='BYLAYER';e.dxf.lineweight=-1
for i,e in enumerate(es):
 paint(e,layer(i,e))
 if e.dxftype()=='DIMENSION':
  for rec in doc.blocks.get(e.dxf.geometry):paint(rec,'尺寸标注')
# 尺寸块保留原附图的字形、箭头和定位；原生 DIMENSION 保留实测点、比例和上下偏差。
style=doc.dimstyles.duplicate_entry('EZDXF','GB-A2')
style.dxf.dimtxsty='ISO_DIM'
style.dxf.dimtxt=3.5;style.dxf.dimasz=3.5
style.dxf.dimclrd=256;style.dxf.dimclre=256;style.dxf.dimclrt=256
style.dxf.dimtad=1;style.dxf.dimdsep=46;style.dxf.dimscale=1
style.dxf.dimexo=0;style.dxf.dimexe=2;style.dxf.dimgap=1
style.dxf.dimtih=0;style.dxf.dimtoh=0
for e in m.query('DIMENSION'):e.dxf.dimstyle='GB-A2'
def dim(ids,p,q,loc,vert=False,ratio=1,text='<>',prec=0,tol=None):
 pos=(loc,p[1]) if vert else (p[0],loc)
 ov={'dimlfac':1/ratio,'dimdec':prec,'dimzin':8,'dimtad':1,'dimdsep':46}
 o=m.add_linear_dim(pos,p,q,angle=90 if vert else 0,dimstyle='GB-A2',text=text,override=ov,dxfattribs={'layer':'尺寸标注'})
 if tol is not None:o.set_tolerance(tol,tol,hfactor=1,align=1,dec=2,leading_zeros=True,trailing_zeros=True)
 o.commit();e=o.dimension;blk=doc.blocks.new_anonymous_block('D');e.dxf.geometry=blk.name
 for i in ids:
  rec=es[i];assert rec.is_alive and rec.dxf.layer=='尺寸标注',i
  if rec.dxftype()=='TEXT':e.dxf.text_midpoint=rec.dxf.insert
  m.move_to_layout(rec,blk)
 return e
a=3*23/.975/2+3
for j,(x,u,x1,u1,z,extras,t) in enumerate([
 (131.5,178.5,307,310,345,[132,133],None),(178.5,188.5,310,308,345,[134],None),
 (195,270,282+a,282+a,345,[136],None),(294,319,309,304.5,345,[137],None),
 (80,195,304.5,282+a,364,[135],.1),(80,319,304.5,304.5,383,[131,138],.2)]):
 dim(extras+list(range(139+7*j,146+7*j)),(x,x1),(u,u1),z,tol=t)
dim(range(182,191),(80,259.5),(132,275),210,tol=.10)
for i,xc,x2,r,z,tag,ratio in [(191,80,80,22.5,56,' k6',1),(200,319,319,22.5,355,' k6',1),(209,269,269,a,396,' h9',1),(268,285,285,27,285,'',1),(425,148,148,50,83,' m6',2)]:
 yc=106 if i==425 else 282
 dim(range(i,i+9),(xc,yc-r),(x2,yc+r),z,True,ratio,'%%c<>'+tag,3 if i==209 else 0)
dim(range(318,328),(48.5,es[319].dxf.start.y),(53.5,es[318].dxf.start.y),83,False,10,'(<>)',1)
dim(range(466,475),(340,135),(372.5,135),159,False,5,'<>×%%c52',1)
# 槽宽标注附带形位框，沿用现有相接标记。断面以实际的槽底圆角及轴外径构成边界。
for i in range(334,359):
 assert es[i].dxf.layer=='齿形细线'
 m.delete_entity(es[i])
h=m.add_hatch(color=256,dxfattribs={'layer':'剖面线'})
h.set_pattern_fill('ANSI31',color=256,angle=0,scale=4.25/3.175)
paint(h,'剖面线')
path=h.paths.add_edge_path()
ang=degrees(asin(14/50))
path.add_arc((148,106),50,ang,360-ang)
path.add_line((196,92),(187.6,92))
path.add_arc((187.6,92.6),.6,180,270,ccw=False)
path.add_line((187,92.6),(187,119.4))
path.add_arc((187.6,119.4),.6,90,180,ccw=False)
path.add_line((187.6,120),(196,120))
for nm in ('V','D','B','C','T','G','F','H'):
 if nm in doc.layers:doc.layers.remove(nm)
doc.header['$CLAYER']='轮廓线'
doc.header['$DIMSTYLE']='GB-A2'
doc.header['$LWDISPLAY']=1
doc.header['$LTSCALE']=1.
doc.header['$MEASUREMENT']=1
doc.header['$EXTMIN']=(0,0,0);doc.header['$EXTMAX']=(594,420,0)
doc.set_modelspace_vport(450,center=(297,210))
doc.saveas(dest)
z=ezdxf.readfile(dest);qa=z.audit();ms=z.modelspace()
print('audit',len(qa.errors),len(qa.fixes))
assert not qa.errors and not qa.fixes
assert z.units==4 and z.layers.get('中心线').color==1 and z.layers.get('尺寸标注').color==3
assert all(e.dxf.color==256 and e.dxf.layer in layers for e in ms)
dims=sorted(round(e.get_measurement()*e.override().get('dimlfac',1),3) for e in ms.query('DIMENSION'))
print('dim',dims,'layer counts',collections.Counter(e.dxf.layer for e in ms))
assert dims==sorted([45,44.5,47,10,75,25,115,239,52,45,45,76.769,54,50,.5,6.5])
print('hatch',len(list(hatch_entity(ms.query('HATCH')[0],jiggle_origin=False))))
