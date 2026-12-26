"""BT31-04 专用。读取既有的视图审查版，分层及建立可编辑标注。"""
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
origin=next((root/'基础图').glob('04-*.dxf'))
dest=root.parent/'图纸'/origin.name
doc=ezdxf.readfile(origin)
m=doc.modelspace();es=list(m)
assert len(es)==462 and es[153].dxf.text=='⌀215.231 h9' and es[246].dxftype()=='DIMENSION'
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
 if i<73:
  return '图框' if l=='B' else '图签' if t=='TEXT' else '表格粗线' if l=='V' else '表格细线'
 if 312<=i<=421 or 436<=i:
  return '表格文字' if t=='TEXT' else '表格粗线' if l=='V' else '表格细线'
 if 422<=i<=435:return '技术说明'
 if 168<=i<=182 or 303<=i<=311:return '表面结构'
 if 209<=i<=217 or 247<=i<=260 or 272<=i<=302:return '形位公差'
 if 261<=i<=271:return '剖切位置' if l=='V' else '视图符号'
 if 226<=i<=228:return '视图符号'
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
R=68*3/1.95+3
dim(range(145,154),(74.5,252-R),(74.5,252+R),43,True,1,'%%c<> h9',3)
dim(range(154,163),(73,252+R-1.5),(143,252+R-1.5),389,tol=.10)
dim(range(200,209),(246.5,252),(311.5,252),194,text='%%c<> H7')
dim(range(239,246),(270,292.2),(288,289.9),312,text='<> JS9')
for i in range(92,145):
 assert es[i].dxf.layer=='齿形细线'
 m.delete_entity(es[i])
rf=68*3/1.95-3.75
for points in [[(73,288.9),(143,288.9),(143,252+rf),(73,252+rf)],
               [(73,252-rf),(143,252-rf),(143,218.5),(142,219.5),(74,219.5),(73,218.5)]]:
 h=m.add_hatch(color=256,dxfattribs={'layer':'剖面线'})
 h.set_pattern_fill('ANSI31',color=256,angle=90,scale=5/sqrt(2)/3.175)
 paint(h,'剖面线')
 h.paths.add_polyline_path(points,is_closed=True)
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
assert dims==[18,65,69.4,70,215.231]
print('hatch',len(list(hatch_entity(ms.query('HATCH')[0],jiggle_origin=False))))
