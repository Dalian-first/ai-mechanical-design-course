"""核对本题留存的投影、CAD 关键几何与 PDF，合订四张正式图。与绘图程序分开运行。"""
from pathlib import Path
import json, math
from pypdf import PdfWriter
import pypdfium2 as pdf
import ezdxf,collections
from ezdxf.render.hatching import hatch_entity
here=Path(__file__).resolve().parent
out=here.parent
sheets=out/'图纸'
def data(n):return json.loads((here/(n+'.json')).read_text('utf8'))
trials=data('view_trials')
assert len(trials)==4 and all(len(q)==6 for q in trials.values())
for dr in trials.values():
    assert len({tuple(v['observer']) for v in dr.values()})==6
    for v in dr.values():
        a,b,c=(tuple(v[k]) for k in ('observer','right','up'))
        assert all(sum(t*t for t in vec)==1 for vec in (a,b,c))
        assert (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])==c
        assert v['lengths']['V']>0
asm,box=data('assembly_views'),data('housing_views')
for src,ds,dest in [('装配外观',{'前':'front','右':'right'},asm),
                     ('下箱体',{'前':'front','上':'plan','右':'side'},box)]:
    for side,k in ds.items():
        curves=trials[src][side]['curves']
        if dest is asm:curves=[c for c in curves if c[0]=='V']
        assert {tuple(i) for i in curves}=={tuple(i) for i in dest[k]},(src,k)
assert all(['V','circle',-107,z,rad] in box['cut_back'] for z,rad in [(-94,12),(-145,8)])
def eq(a,b):return abs(a-b)<1e-4
def check_segment(x,y,x2,y2):
    assert any(all(eq(a,b) for a,b in zip((x,y,x2,y2),(*tuple(e.dxf.start)[:2],*tuple(e.dxf.end)[:2]))) for e in lines),(n,x,y,x2,y2)
def check_arc(x,y,r,kind='ARC'):
    assert any(eq(e.dxf.center.x,x) and eq(e.dxf.center.y,y) and eq(e.dxf.radius,r) for e in ms.query(kind)),(n,x,y,r)
def check_text(*words):
    for t in words:
        assert t in labels,(n,t)
def image_bytes(page):
    bitmap=page.render(scale=.70)
    return bytes(bitmap.buffer)
def check_size(page,w,h):
    assert eq(round(page.get_width()*25.4/72,2),w) and eq(round(page.get_height()*25.4/72,2),h)
def file(n,ext):
    matches=list(sheets.glob(f'{n:02d}-*.{ext}'))
    assert len(matches)==1
    return matches[0]
def report(t):
    print(t);log.append(t)
log=[]
rules=data('CAD彩色分层与可编辑标注')
summaries=[]
ref=data('复算结果')
assert abs(60*ref['task']['v_mps']/(math.pi*.33)-ref['nw'])<1e-7
assert abs(ref['power'][-1][0]*.33*math.pi/60-ref['speed'])<1e-7
assert ref['h']['a']==120 and ref['l']['a']==140
report('单位 mm。核对源程序复算表、参考投影、模型空间、尺寸块及实际图幅。')
report('核对了四个对象的 24 个观察方向。装配正面和右侧、下箱体正面和俯视及右侧的投影缓存与候选消隐结果相符。')
wri=PdfWriter()
wri.add_metadata({'/Title':'题目3 数据1 | 带式运输机传动装置 | 黑白打印图','/Author':'机械设计师'})
sizes=[(1189,841),(841,594),(594,420),(594,420),(841,594)]
codes=['BT31-00','BT31-02','BT31-03','BT31-04','BT31-S']
for n,((w,h),code) in enumerate(zip(sizes,codes),1):
    p=file(n,'pdf')
    with pdf.PdfDocument(str(p)) as part:
        assert len(part)==1
        check_size(part[0],w,h)
        assert code in part[0].get_textpage().get_text_bounded()
    if n<=4:wri.append(str(p),outline_item=p.stem[3:],import_outline=False)
    doc=ezdxf.readfile(str(file(n,'dxf')))
    assert doc.units==4
    result=doc.audit()
    assert not result.errors and not result.fixes
    ms=doc.modelspace()
    for rule in rules['图层']:
        l=doc.layers.get(rule['name'])
        assert l.color==rule['aci'] and l.dxf.linetype.upper()==rule['linetype'].upper() and l.dxf.lineweight==round(rule['lineweight_mm']*100)
    entities=list(ms)
    for e in ms.query('DIMENSION'):
        assert e.dxf.layer=='尺寸标注'
        block=doc.blocks.get(e.dxf.geometry)
        assert len(block)>0
        entities.extend(list(block))
    labels=[e.dxf.text for e in entities if e.dxftype()=='TEXT']
    lines=[e for e in entities if e.dxftype()=='LINE']
    old=ezdxf.readfile(here/'基础图'/file(n,'dxf').name)
    oldms=old.modelspace()
    oldentities=list(oldms)
    for e in oldms.query('DIMENSION'):oldentities.extend(list(old.blocks.get(e.dxf.geometry)))
    def positions(items):
        return collections.Counter((e.dxf.text,round(e.dxf.insert.x,4),round(e.dxf.insert.y,4)) for e in items if e.dxftype()=='TEXT')
    assert positions(entities)==positions(oldentities), (code,positions(oldentities)-positions(entities))
    for e in entities:
        assert e.dxf.layer in doc.layers and e.dxf.color==256 and e.dxf.lineweight==-1 and e.dxf.linetype.upper()=='BYLAYER',(code,e.dxfattribs())
    fills=[len(list(hatch_entity(e,jiggle_origin=False))) for e in ms.query('HATCH')]
    assert min(fills,default=1)>0
    assert all(25<e.dxf.insert.x<w-10 and 10<e.dxf.insert.y<h-10 for e in ms.query('TEXT'))
    check_text(code,'1:2' if n==5 else '1:1')
    assert all('4-R13' not in t for t in labels)
    if n in (1,5):
        x,y,b,k=(183,620,780,1) if n==1 else (130,460,463,.5)
        check_text('B','A—A','4×⌀22','479','230','523','474','120 ±0.027','140 ±0.030')
        for a,ra in ((0,52),(120,61),(260,76)):check_arc(x+k*a,y,k*ra,'CIRCLE')
        for dz,ra in ((94,17),(145,9.5)):check_arc(b+107*k,y-dz*k,ra*k,'CIRCLE')
        dx=627 if n==1 else 361
        check_segment(dx+11,y+k*80,dx-11,y+k*80)
        if n==1:
            assert all(labels.count(str(j))>=2 for j in range(1,30))
            check_segment(74,620,74,609)
            check_segment(627,620,627,609)
    elif n==2:
        check_text('C—C','D','4×⌀22','R13','4×⌀16','479','230','523','3×M6-7H-L','120±0.027','140±0.030')
        for a,ra in ((170,40),(290,50),(430,65)):check_arc(a,532,ra)
        for yy in (544,345):check_segment(430,yy,442,yy)
        check_segment(596,423,570,423)
        for z in (539,392):
            for dz,ra in ((94,12),(145,8)):check_arc(713.5,z-dz*.5,ra*.5)
        for a in (648,670,757,779):check_segment(a,506.5,a,539)
        for a,b in box['pins']:check_arc(170+a,78+b,4,'CIRCLE')
    elif n==3:
        check_text('A—A','14 N9','(0.5)','2 : 1','5 : 1','10 : 1')
        for yy in (247,317):check_segment(148,yy,156,yy)
        check_arc(148,106,50)
        for yy in (92.6,119.4):check_arc(187.6,yy,.6)
        check_segment(132,275,177,275)
    else:
        check_text('B—B','18 JS9','⌀65 H7','70 ±0.10','10 : 1')
        R=3*68/(2*.975)+3
        check_arc(279,252,R,'CIRCLE')
        for yy in (252+R+12,252-R-12):check_segment(279,yy,270,yy)
        for xx in (270.3,287.7):check_arc(xx,288.6,.30)
        check_arc(195,361,3)
    dimensions=[]
    for e in ms.query('DIMENSION'):
        ov=e.override()
        real=round(e.get_measurement()*ov.get('dimlfac',1),3)
        assert 0<real<1200
        dimensions.append((real,ov.get('dimtp',0.),-ov.get('dimtm',0.)))
    expected={1:[(120,.027,-.027),(140,.030,-.03)],2:[(120,.027,-.027),(140,.030,-.030),(80,.030,0),(100,.035,0),(130,.040,0)],3:[(45,.62,0),(44.5,0,-.20),(239,.2,-.2)],4:[(69.4,.20,0),(70,.10,-.10)],5:[(120,.027,-.027),(140,.03,-.03)]}[n]
    for test in expected:assert test in dimensions,(code,test,dimensions)
    if n in (1,5): assert {120,140,479,230,523,474}<=set(t[0] for t in dimensions)
    if n==3:assert round(ref['l']['da'][0],3) in [t[0] for t in dimensions]
    if n==4:assert round(ref['l']['da'][1],3) in [t[0] for t in dimensions]
    summaries.append(dict(code=code,dims=len(dimensions),hatches=len(fills),measurements=dimensions,layers=dict(collections.Counter(e.dxf.layer for e in ms))))
    report(f'{code}   {w} × {h} mm    模型空间 {len(ms)} 个对象    DIMENSION {len(dimensions)}    HATCH {len(fills)}    审计 0 错误、0 修复')
merged=out/'四张图纸合订本.pdf'
with merged.open('wb') as dest:wri.write(dest)
wri.close()
with pdf.PdfDocument(str(merged)) as combined:
    assert len(combined)==4
    for n in range(1,5):
        with pdf.PdfDocument(str(file(n,'pdf'))) as part:
            assert image_bytes(part[0])==image_bytes(combined[n-1])
with pdf.PdfDocument(str(out/'六向投影与视图取舍.pdf')) as comparison:
    check_size(comparison[0],420,297)
report('原生公差尺寸按 CAD 测量比例还原为轴槽长 45、轴槽量高 44.5、毂槽量高 69.4 mm，上下偏差核对相符。')
report('合订本四页与单张 PDF 逐页渲染像素一致。网格草图另附。此程序只检验列明的项目，不能代替逐图审阅或实物检验。')
report('16 个约定图层的色号、线型和线宽符合分层表，实体颜色、线型和线宽随层。基础图和交付图的文字及锚点一致。')
report('明细表的 measurements 依次为按比例换算的尺寸值、上偏差和下偏差，未写数值偏差时后两项为 0。配合代号见图和公差表。')
(out/'核对记录'/'图纸回读明细.json').write_text(json.dumps(summaries,ensure_ascii=False,indent=2),'utf8')
(out/'核对记录'/'图纸回读结果.txt').write_text('\n'.join(log)+'\n','utf-8-sig')
