"""题目3 数据1 | 从同目录的基础图重建 BT31-00 与 BT31-S，用 Python 3 + ezdxf 运行。
保留原主视、水平剖视、B 向和件号位置。按 D15 图 2-3、2-26、2-77、8-2 及 §24.4.4 复核。
"""
from pathlib import Path
from math import sqrt, sin, pi, isclose
import json
from collections import Counter
import ezdxf
from ezdxf.math import Vec2
from ezdxf.render.hatching import hatch_entity

HERE = Path(__file__).resolve().parent
RULE = json.loads((HERE / 'CAD彩色分层与可编辑标注.json').read_text(encoding='utf-8-sig'))
OUT = HERE.parent / '图纸'


def paint(e, layer):
    e.dxf.layer = layer
    e.update_dxf_attribs(RULE['图元属性'])
    e.dxf.discard('true_color')


def setup(doc, sketch):
    for name, pattern in RULE['自定义线型'].items():
        doc.linetypes.add(name, pattern=pattern, description='Long dash, short dash')
    for row in RULE['图层']:
        doc.layers.add(row['name'], color=row['aci'], linetype=row['linetype'],
                       lineweight=round(100 * row['lineweight_mm']))
    doc.layers.add('断裂线', color=7, lineweight=18)
    if sketch:
        doc.layers.add('网格', color=8, lineweight=13)
    else:
        doc.layers.add('件号指引', color=4, lineweight=25)
    style = doc.dimstyles.duplicate_entry('EZDXF', 'GB-A1' if sketch else 'GB-A0')
    style.update_dxf_attribs(dict(dimtxsty='ISO_DIM', dimtxt=3.5, dimasz=3.5, dimclrd=256,
        dimclre=256, dimclrt=256, dimtad=1, dimdsep=46, dimscale=1, dimexo=0,
        dimexe=2, dimgap=1, dimtih=0, dimtoh=0, dimdec=0, dimlfac=2 if sketch else 1))
    doc.header['$CLAYER'] = '轮廓线'
    doc.header['$LTSCALE'] = 1.
    doc.header['$MEASUREMENT'] = 1
    doc.header['$INSUNITS'] = 4
    return style.dxf.name


def dimensions(doc, es, style, sketch):
    """从界线起点读取测量点，保留原箭头、分数配合与文字的显示块。"""
    m = doc.modelspace()
    scale = 2 if sketch else 1
    consumed, labels = set(), set()
    options = {str(k) for k in (175, 360, 479, 230, 523, 474, 70, 110, 274, 214)}
    options.update(('120 ±0.027', '140 ±0.030', '4×⌀22'))
    if not sketch:
        options.update(('⌀30 k6', '⌀55 k6', '262', '⌀50', '⌀65'))
    for i, e in enumerate(es):
        if e.dxftype() != 'TEXT' or e.dxf.text not in options:
            continue
        label = e.dxf.text
        fit = label in ('⌀50', '⌀65')
        if fit:
            records = es[i-6:i+4]
            p = records[0].dxf.end
            q = records[3].dxf.end
            tip = p
            template = r'%%c<> {\H0.72x;\SH7/m6;}'
            assert [t.dxf.text for t in records[-2:]] == ['H7', 'm6']
        elif sketch and label == '4×⌀22':
            records = es[i-9:i+1]
            p, q = records[0].dxf.start, records[4].dxf.start
            tip = records[1].dxf.end
            template = '4×%%c<>'
        else:
            records = es[i-8:i+1]
            assert [a.dxftype() for a in records] == [
                'LINE','LINE','LINE','SOLID','SOLID','LINE','SOLID','SOLID','TEXT']
            p, q = records[0].dxf.start, records[1].dxf.start
            tip = records[2].dxf.end
            template = ('4×%%c<>' if label == '4×⌀22' else
                        '%%c<> k6' if label.startswith('⌀') else '<>')
        vertical = abs(records[0].dxf.start.y-records[0].dxf.end.y) < 1e-6 and not fit
        amount = (abs(p.y-q.y) if vertical else abs(p.x-q.x))*scale
        expected = int(label.split()[0].split('⌀')[-1])
        assert isclose(amount, expected, abs_tol=1e-6), (label, amount)
        o = m.add_linear_dim(tip, p, q, angle=90 if vertical else 0, dimstyle=style,
            text=template, override={'dimlfac':scale, 'dimdec':0, 'dimzin':8,
                                    'dimtad':1,'dimdsep':46}, dxfattribs={'layer':'尺寸标注'})
        if '±' in label:
            tol = float(label.split('±')[1])
            o.set_tolerance(tol, tol, hfactor=1, align=1, dec=3, leading_zeros=True, trailing_zeros=True)
        o.commit()
        dim = o.dimension
        paint(dim, '尺寸标注')
        block = doc.blocks.new_anonymous_block('D')
        dim.dxf.geometry = block.name
        dim.dxf.text_midpoint = e.dxf.insert
        for a in records:
            assert a not in consumed
            consumed.add(a)
            paint(a, '尺寸标注')
            m.move_to_layout(a, block)
        labels.add(label)
    assert labels == options
    return consumed


def classify(es, consumed, sketch):
    # 标题栏的第一角投影符号为最后一个图签元素。
    end = next(i+1 for i,e in enumerate(es)
               if e.dxftype()=='LINE' and e.dxf.layer=='D' and
               isclose(e.dxf.start.y,10.8) and isclose(e.dxf.end.y,18.2))
    tags, ids = set(), set()
    if not sketch:
        for i,e in enumerate(es):
            if e in consumed or e.dxftype()!='TEXT' or not isclose(e.dxf.height,7):
                continue
            if e.dxf.text.isdigit() and 1<=int(e.dxf.text)<=29 and e.dxf.insert.x<999:
                ids.add(int(e.dxf.text))
                count = 4 if es[i-2].dxftype()=='SOLID' else 3
                assert es[i-1].dxftype()=='LINE' and isclose(es[i-1].dxf.start.distance(es[i-1].dxf.end),11.)
                tags.update(es[i-count:i+1])
        assert ids == set(range(1,30))
    # A 的投射箭头归剖切位置，B 的投射箭头归视图符号。
    arrows = {}
    for i,e in enumerate(es):
        if e.dxftype()=='TEXT' and e.dxf.text in ('A','B') and es[i-1].dxftype()=='SOLID':
            for a in es[i-3:i]:
                arrows[a]='剖切位置' if e.dxf.text=='A' else '视图符号'
    cut_lines = []
    for i, e in enumerate(es):
        if e in consumed:
            continue
        k, t = e.dxf.layer, e.dxftype()
        if i < end:
            layer = ('图框' if k=='B' or i<8 else '图签' if t=='TEXT' else
                     '表格粗线' if k=='V' else '表格细线')
        elif e in tags:
            layer = '件号指引'
        elif k=='G':
            layer='网格'
        elif k=='F':
            dx,dy,_ = e.dxf.end-e.dxf.start
            if isclose(abs(dx),abs(dy),abs_tol=1e-7):
                cut_lines.append(e)
                continue
            # 基础图已将细点画线按轴长均分。防止对单段再打断。
            layer = '中心线'
            e.dxf.ltscale = 3
        elif k=='C':
            layer = '中心线'
        elif k=='H':
            layer = '虚线'
        elif k=='B':
            layer = '剖切位置'
        elif t=='TEXT':
            x,y,_ = e.dxf.insert
            if not sketch and x>=999 and y<=385:
                layer = '表格文字'
            elif e.dxf.text in ('A','B','A—A','两轴伸断开绘制','I','II','III'):
                layer = '视图符号'
            else:
                layer = '技术说明'
        elif not sketch and t=='LINE' and min(e.dxf.start.x,e.dxf.end.x)>=999 and max(e.dxf.start.y,e.dxf.end.y)<=385:
            layer = '表格粗线' if k=='V' else '表格细线'
        elif k=='D':
            if t=='LINE' and (isclose(e.dxf.start.x,72) or isclose(e.dxf.start.x,74.5)) and e.dxf.start.y<350:
                layer='尺寸标注'
            elif e in arrows:
                layer = arrows[e]
            else:
                assert t=='LINE'
                layer = '断裂线'
        else:
            assert k=='V', (t,k)
            layer = '轮廓线'
        paint(e, layer)
    return cut_lines


def fill_sections(m, original, sketch):
    """A—A 的实体截面、端盖及底脚局部剖面。间距和相位均取自基础图。"""
    f = .5 if sketch else 1.
    x0,y0 = (130,161) if sketch else (183,105)
    point = lambda x,y: (x0+f*x,y0+f*y)

    def pattern(base,gap,flip=False):
        h=m.add_hatch(color=256, dxfattribs={'layer':'剖面线'})
        h.set_pattern_fill('ANSI31',color=256,angle=0 if flip else 90,scale=gap/sqrt(2)/3.175)
        paint(h, '剖面线')
        h.pattern.lines[0].base_point = Vec2(base)
        return h

    def box(x,y,w,b,flip=False,gap=4.7):
        pts = [point(x,y), point(x+w,y), point(x+w,y+b), point(x,y+b)]
        pat=pattern(pts[int(flip)],2.7 if sketch else gap,flip)
        pat.paths.add_polyline_path(pts,is_closed=True)

    # 封闭切面中的螺栓、圆锥销。
    for x,y,r in [(-75,45,4),(408,169,4)]+[(u,v,6) for u in (-65,55,182,357) for v in (-7,221)]:
        g=4.5 if sketch else 3.7
        p=pattern(point(x,y+g/2),f*g).paths.add_edge_path()
        p.add_arc(point(x,y),f*r,0,360)
    for x,d,D,w,co in [(0,35,80,21,104),(120,45,100,25,122),(260,60,130,31,152)]:
        r,R=d/2,D/2
        for sign in (-1,1):
            y=0 if sign<0 else 214
            for side in (-1,1):
                def sym(a,b,c,e,flip=True,gap=4.7):
                    box(x+side*(a if side>0 else b),y+sign*(c if sign>0 else e),b-a,e-c,flip,gap)
                if side<0:
                    # 内、外圈剖面分别以滚道截线和钢球圆弧为界。
                    mid = x-(r+R)/2
                    rb=(R-r)/4
                    gap = 5.4 if sketch else 4.1
                    for lr in (-1,1):
                        ph=pattern(point(mid, y+.28*gap),f*gap).paths.add_edge_path()
                        u,v=mid+lr*(R-r)/2,mid+lr*rb/2
                        dy=rb*sqrt(3)/2
                        a,b,c,e,g,j=(point(u,y-w/2),point(v,y-w/2),point(v,y-dy),
                                     point(v,y+dy),point(v,y+w/2),point(u,y+w/2))
                        ph.add_line(a,b)
                        ph.add_line(b,c)
                        if lr>0:
                            ph.add_arc(point(mid,y),rb*f,300,60)
                        else:
                            ph.add_arc(point(mid,y),rb*f,120,240,ccw=False)
                        ph.add_line(e,g)
                        ph.add_line(g,j)
                        ph.add_line(j,a)
                sym(R-4,R,w/2,24)
                thru=(x==0 and sign<0) or (x==260 and sign>0)
                if thru:
                    sym(r+6,co/2,24,34)
                    # 唇形密封的双向剖面线。
                    for flip in (False,True):
                        sym(r,r+6,24,34,flip,4)
                elif side>0:
                    box(x-co/2,y+(24 if sign>0 else -34),co,10,True)
                rad=({0:20.5,120:29,260:36} if sign<0 else {0:20,120:27,260:36})[x]
                sym(rad,R+1.5,-23,-20.3,False)
        for side in (-1,1):
            for a,b,r,ri in {0:[(10.5,35.5,20.5,17.5)],120:[(12.5,38,29,22.5)],
                                  260:[(15.5,35,36,30),(175,198.5,36,30)]}[x]:
                box(x+(ri if side>0 else -r),a,r-ri,b-a,True)
    # 两个大齿轮的齿根圆半径、孔半径、齿宽均为实际尺寸。
    for x,y,rf,r,b in ((120,62,(2*91/(116/120)-5)/2,25,48),
                       (260,140,(3*68/.975-7.5)/2,32.5,70)):
        for side in (-1,1):
            box(x+(r if side>0 else -rf),y-b/2,rf-r,b,x!=120,5.8)
    # 地脚孔两侧为分离的区域。内侧边界取波浪线的原始顶点。
    u,v,z = (130,460,463) if sketch else (183,620,780)
    lo,hi = v-175*f,v-155*f
    for c,side in ((u-73*f,-1),(u+406*f,1),(z-8*f,-1),(z+222*f,1)):
        a,b=c+11*f*side,c+22*f*side
        wave=[(c-side*f*(26+1.65*sin(2*pi*i/24)),lo+(hi-lo)*i/24) for i in range(25)]
        for pts in [[(a,lo),(b,lo),(b,hi),(a,hi)],[(2*c-a,lo),*wave,(2*c-a,hi)]]:
            h=pattern((0.,0.),3.5 if sketch else 4.8)
            h.paths.add_polyline_path(pts,is_closed=True)
    for e in original:
        m.delete_entity(e)


def convert(n):
    sketch = n==5
    source, = (HERE/'基础图').glob(f'{n:02d}-*.dxf')
    doc = ezdxf.readfile(source)
    style = setup(doc,sketch)
    m = doc.modelspace()
    es = list(m)
    consumed = dimensions(doc, es, style, sketch)
    segments = classify(es,consumed,sketch)
    reference = [(e.dxf.start, e.dxf.end) for e in segments]
    fill_sections(m,segments,sketch)
    for name in ('V','H','C','D','F','B','T','G'):
        doc.layers.remove(name)
    OUT.mkdir(exist_ok=True)
    dest = OUT/source.name
    doc.saveas(dest)

    got=ezdxf.readfile(dest)
    audit=got.audit()
    assert not audit.errors and not audit.fixes,(audit.errors,audit.fixes)
    ms=got.modelspace()
    measured=[]
    for dim in ms.query('DIMENSION'):
        measured.append(round(dim.get_measurement()*dim.override().get('dimlfac',1),6))
        for a in got.blocks[dim.dxf.geometry]:
            assert a.dxf.layer=='尺寸标注' and a.dxf.color==256
    expected=[175,360,479,230,22,523,474,70,110,120,140,274,214]+([] if sketch else [30,55,262,50,65])
    assert sorted(measured)==sorted(expected), measured
    assert all(e.dxf.color==256 and e.dxf.linetype.upper()=='BYLAYER' and e.dxf.lineweight==-1 for e in ms)
    rebuilt = [(a,b) for h in ms.query('HATCH') for a,b in hatch_entity(h,jiggle_origin=False)]
    # 曲线求交会有浮点差，A1 在两处滚道追加不足 1 mm 的短画。
    assert len(ms.query('HATCH'))==82 and all(next(hatch_entity(h,jiggle_origin=False),None)
            for h in ms.query('HATCH'))
    assert abs(sum(a.distance(b) for a,b in reference)-sum(a.distance(b) for a,b in rebuilt)) < 2.0
    print(dest.name,len(measured),'DIMENSION',len(ms.query('HATCH')),'HATCH')
    print('剖面线段数',len(reference),len(rebuilt),'总长度',sum(a.distance(b) for a,b in reference),sum(a.distance(b) for a,b in rebuilt))
    print(Counter(a.dxf.layer for a in ms))


if __name__=='__main__':
    for num in (1,5):
        convert(num)
