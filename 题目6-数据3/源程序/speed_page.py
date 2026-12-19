"""用本题报告的相同字体、公式和表格格式生成独立附页。需 python-docx 和同目录下的 speed_check.py、复算结果.json。"""
from pathlib import Path
from docx import Document
from docx.shared import Pt, Mm, RGBColor
from docx.oxml import OxmlElement as E
from docx.oxml.ns import qn
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from speed_check import solve
def tag(k,**args):
 e=E(k)
 for a,b in args.items():e.set(qn(k.split(':')[0]+':'+a),str(b))
 return e
def fmt(r,z=12,b=False,face='宋体',latin='Times New Roman'):
 r.font.name=latin;r.font.size=Pt(z);r.font.bold=b;r.font.color.rgb=RGBColor(0,0,0)
 r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),face)
 return r
def doc(title,body=True):
 d=Document();s=d.sections[0];s.page_width=Mm(210);s.page_height=Mm(297)
 s.top_margin=Mm(25.4);s.bottom_margin=Mm(25.4);s.left_margin=Mm(31.75);s.right_margin=Mm(31.75)
 s.header_distance=Mm(15);s.footer_distance=Mm(17.5)
 for item in s._sectPr.findall(qn('w:docGrid')):s._sectPr.remove(item)
 st=d.styles['Normal'];st.font.name='Times New Roman';st.font.size=Pt(12);st.element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'宋体')
 f=st.paragraph_format;f.space_before=Pt(0);f.space_after=Pt(0);f.widow_control=False
 if body:
  s._sectPr.insert_element_before(tag('w:pgNumType',start=0),'w:cols')
  p=s.footer.paragraphs[0];p.style=st;p.alignment=2;field(p,'PAGE','0',9.5)
 d.core_properties.author='机械设计课程设计';d.core_properties.title=title;d.core_properties.subject='题目 6　数据编号 3'
 return d
def field(p,code,val,sz=12):
 fmt(p.add_run(),sz)._r.append(tag('w:fldChar',fldCharType='begin'))
 it=E('w:instrText');it.set(qn('xml:space'),'preserve');it.text=' '+code+' ';fmt(p.add_run(),sz)._r.append(it)
 fmt(p.add_run(),sz)._r.append(tag('w:fldChar',fldCharType='separate'));fmt(p.add_run(str(val)),sz)
 fmt(p.add_run(),sz)._r.append(tag('w:fldChar',fldCharType='end'))
def wrap(k,items):
 a=E('m:'+k)
 for it in items:a.append(it)
 return a
# 公式输入中 @ 是分式，# 是平方根，~ 是立方根，上下标用 ^ 和 _。
def formula(p,s,z):
 def mr(text):
  e=E('m:r')
  if text in ('cos','sin','arccos','tan','arctan','min','π','MPa','mm','N','Pa','kW','rad','HRC','HBW','h','m/s','r/min') or not text.isalpha() or any('\u4e00'<=k<='\u9fff' for k in text):
   e.append(wrap('rPr',[tag('m:sty',val='p')]))
  pr=E('w:rPr');pr.append(tag('w:rFonts',ascii='Cambria Math',hAnsi='Cambria Math',eastAsia='宋体'));pr.append(tag('w:sz',val=round(z*2)));e.append(pr)
  a=E('m:t');a.set(qn('xml:space'),'preserve');a.text=text;e.append(a);return e
 i=0
 def group():
  nonlocal i
  assert i<len(s),s
  if s[i]!='{':
   i+=1;return [mr(s[i-1])]
  i+=1;q=read();assert s[i]=='}',s;i+=1;return q
 def read():
  nonlocal i
  a=[]
  while i<len(s) and s[i]!='}':
   c=s[i];i+=1
   if c=='@':node=wrap('f',[wrap('num',group()),wrap('den',group())])
   elif c in '#~':
    node=wrap('rad',[wrap('radPr',[tag('m:degHide',val='1' if c=='#' else '0')]),wrap('deg',[] if c=='#' else [mr('3')]),wrap('e',group())])
   elif c=='{':
    i-=1;node=wrap('box',[wrap('e',group())])
   else:
    for token in ('arccos','arctan','r/min','MPa','m/s','cos','sin','tan','min','kW','mm'):
     if s.startswith(token,i-1):c=token;i+=len(token)-1;break
    node=mr(c)
   sub=sup=None
   while i<len(s) and s[i] in '_^':
    op=s[i];i+=1;g=group()
    if op=='_':sub=wrap('sub',g)
    else:sup=wrap('sup',g)
   if sub is not None or sup is not None:
    k='sSubSup' if sub is not None and sup is not None else ('sSub' if sub is not None else 'sSup')
    node=wrap(k,[wrap('e',[node])]+[v for v in [sub,sup] if v is not None])
   a.append(node)
  return a
 q=read();assert i==len(s),s
 p._p.append(wrap('oMath',q))
def put(p,s,z=12,b=False,face='宋体',latin='Times New Roman'):
 for j,chunk in enumerate(str(s).split('$')):
  if j%2:formula(p,chunk,z)
  elif chunk:fmt(p.add_run(chunk),z,b,face,latin)
def setp(p,L=0,I=0,a=0,bf=0,af=0,ht=20,exact=True):
 p.alignment=a;f=p.paragraph_format;f.left_indent=Mm(L);f.first_line_indent=Pt(I);f.space_before=Pt(bf);f.space_after=Pt(af)
 f.line_spacing=Pt(ht) if exact else ht
 for ty in ('autoSpaceDE','autoSpaceDN','snapToGrid'):p._p.get_or_add_pPr().append(tag('w:'+ty,val=0))
 return p
nextbreak=False;pg=0
def br(n):
 global nextbreak,pg
 nextbreak=True;pg=n
def line(s='',z=12,L=0,I=0,a=0,bf=0,af=0,ht=20,b=False,face='宋体',exact=True,latin='Times New Roman'):
 global nextbreak
 p=setp(d.add_paragraph(),L,I,a,bf,af,ht,exact)
 if nextbreak:p.paragraph_format.page_break_before=True;nextbreak=False
 put(p,s,z,b,face,latin)
 return p
def txt(s,L=11,I=24,z=12,ht=20,af=3):return line(s,z,L,I,3,0,af,ht)
def eq(s,L=18,z=12.5,bf=1,af=4):return line('$'+s+'$',z,L,0,0,bf,af,1.10,False,'宋体',False)
def note(s):return line(s,10.5,9,0,0,5,1,16)
def cap(s):return line(s,11,0,0,1,4,3,17)
def fig(path,w):
 p=line(a=1,ht=1.0,exact=False,bf=3,af=3)
 p.add_run().add_picture(str(path),width=Mm(w))
def table(data,widths=None,z=11,ht=16,margin=35,align0=1,ind=0):
 n=len(data[0]);widths=widths or [140/n]*n
 tb=d.add_table(rows=0,cols=n);tb.autofit=False;tb.alignment=WD_TABLE_ALIGNMENT.CENTER
 tp=tb._tbl.tblPr
 if ind:
  tb.alignment=WD_TABLE_ALIGNMENT.LEFT;tp.append(tag('w:tblInd',w=round(ind*56.69),type='dxa'))
 for c,w in zip(tb.columns,widths):c.width=Mm(w)
 edges=E('w:tblBorders')
 for name in ('top','bottom','left','right','insideH','insideV'):edges.append(tag('w:'+name,val='single',sz=4,color='000000'))
 tp.append(edges);m=E('w:tblCellMar')
 for name in ('top','bottom','left','right'):m.append(tag('w:'+name,w=margin if name in ('top','bottom') else 58,type='dxa'))
 tp.append(m)
 for j,vals in enumerate(data):
  assert len(vals)==n,vals
  rw=tb.add_row();rw._tr.get_or_add_trPr().append(E('w:cantSplit'))
  for k,(cell,t,w) in enumerate(zip(rw.cells,vals,widths)):
   cell.width=Mm(w);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   p=setp(cell.paragraphs[0],a=align0 if k==0 and j else 1,ht=ht)
   put(p,t,z)
 return tb

s=solve()
d=doc('曳引链平均速度与瞬时速度校核',body=False)
p=d.sections[0].footer.paragraphs[0]
p.alignment=2
fmt(p.add_run('题目 6　数据编号 3　　手写底稿　　补 1'),9.5)
def heading(t):
    line(t,12,0,0,0,6,2,18,True,'黑体')
def prose(t):
    line(t,11.5,0,23,3,0,2,17.5)
def eqn(t,sz=12):
    line('$'+t+'$',sz,0,0,1,1,2,1.05,False,'宋体',False)
line('曳引链平均速度与瞬时速度校核',16,0,0,1,0,4,25,True,'黑体')
line('题目 6　数据编号 3　　第一章及第九章补充计算',11,0,0,1,0,5,16)
prose('曳引链的规定速度为 0.40 m/s，允许偏差为 ±5%，即 0.380～0.420 m/s。题图未注明按平均值还是瞬时值考核。正文按稳态平均值计算。')
heading('1　按每转送链长度计算平均速度')
prose('电动机满载转速取 960 r/min。两级齿轮和箱外滚子链依次减速，Ⅳ轴上的 8 齿曳引链轮每转送链 8 × 80 = 640 mm。按文献 [1] 式（9-1）得')
eqn('n_{Ⅳ}=960×@{19}{51}×@{22}{69}×@{19}{58}=37.35544 r/min')
eqn('v_{平}=@{8×80×37.35544}{60000}=0.398458 m/s，　δ=−0.3855%')
prose('平均速度符合要求。箱外 19 齿小链轮驱动的是节距 25.4 mm 的双排链，其平均速度为 0.91720 m/s，不能用于验算曳引链速度。')
heading('2　计入两处链传动的多边形效应')
prose('按文献 [1] 式（9-3），链速等于节圆线速度沿链条方向的分量。先令Ⅳ轴匀速，曳引链轮的节圆半径为 0.104525 m，链速为')
eqn('v_8=@{2πn_{Ⅳ}}{60}×@{0.080}{2sin(π/8)}cosθ，　|θ|≤π/8')
prose('由式（9-6），以 β、γ 表示箱外主、从动链轮的瞬时偏角。Ⅳ轴瞬时转速与平均转速之比为 k。各偏角的绝对值上限分别为 π/19、π/58。')
eqn('k=@{58sin(π/58)}{19sin(π/19)}×@{cosβ}{cosγ}，　0.990386≤k≤1.005555')
prose('电机匀速、链条刚性且无滑动时，曳引链瞬时速度为 $k v_8$。各偏角独立取极值，所得区间为理论包络，实际相位未必同时达到边界。')
table([['计算工况','电机转速（r/min）','链速区间（m/s）','与限值比较'],
       ['Ⅳ轴匀速','960','0.37776～0.40889','低于下限'],
       ['计入两处波动','960','0.37413～0.41116','低于下限'],
       ['带载稳速示例','978 ± 1','0.38076～0.41930','理论范围内']],[36,37,43,30],10.5,15,36)
heading('3　瞬时速度受限时的调速条件')
prose('在 960 r/min 下，即使曳引链轮处于最低速相位时 k 取最大值，链速也仅为 0.377762 × 1.005555 ≈ 0.37986 m/s，故仅靠调相仍会低于下限。')
prose('按包络与电机转速成正比反算，带载转速控制在约 975.06～980.65 r/min 内可使理论包络落入限值。可试取 978 ± 1 r/min，仍须带载实测链速并核对调速器精度。此工况仅作比较，正文与图纸均保留原方案。')
line('[1]　《机械设计》第十一版，第 9 章第 4 节，第 184～185 页，式（9-1）、（9-3）、（9-6）。',9.5,0,0,0,6,0,14)
d.save(Path(__file__).resolve().parent.parent/'题目6数据3-链速校核补充页.docx')
