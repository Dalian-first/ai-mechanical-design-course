"""BT31-02 下箱体（A1），从附带的基础图生成彩色可编辑图。仅需 ezdxf。

按 D15 §4.1、§4.2、§24.4.4 复核工作位主视、分箱面俯视、沿第三轴
的 C—C、右端 D 向、螺纹局部放大。保留原图视向与布局。纵切肋不填充。
本脚本针对随包基础图的几何顺序；换用其他设计时不得照搬索引。
"""
from pathlib import Path
from math import sqrt, isclose
from collections import Counter

import ezdxf
from ezdxf.render.hatching import hatch_entity

here = Path(__file__).resolve().parent
source = here / '基础图' / '02-下箱体.dxf'
dest = here.parent / '图纸' / source.name
doc = ezdxf.readfile(source)
m = doc.modelspace()
es = list(m)
assert len(es) == 1770 and es[64].dxf.text == 'BT31-02'
assert es[1319].dxf.text == 'C—C' and es[1654].dxf.text == 'D'
assert es[1473].dxf.text == '174' and es[1698].dxf.text == '145'

# ACI 颜色、线宽（0.01 mm），与中间轴样张共用分层方式。
layers = {
    '轮廓线': (7, 50), '中心线': (1, 25), '尺寸标注': (3, 25), '剖面线': (4, 18),
    '齿形细线': (7, 18), '形位公差': (2, 25), '表面结构': (2, 25), '视图符号': (4, 25),
    '剖切位置': (1, 50), '技术说明': (7, 25), '表格文字': (4, 25), '表格细线': (7, 18),
    '表格粗线': (7, 50), '图框': (7, 70), '图签': (7, 25), '虚线': (2, 25),
}
doc.linetypes.add('AXIS_ISO', pattern=[17, 12, -2, 1, -2], description='Long dash, short dash')
for name, (aci, lw) in layers.items():
    lt = {'中心线': 'AXIS_ISO', '虚线': 'DASHED'}.get(name, 'Continuous')
    doc.layers.add(name, color=aci, linetype=lt, lineweight=lw)


def classify(i, e):
    old, kind = e.dxf.layer, e.dxftype()
    if i <= 72:
        if old == 'B':
            return '图框'
        if kind == 'TEXT':
            return '图签'
        return '表格粗线' if old == 'V' else '表格细线'
    if 1716 <= i <= 1747 or i == 1753:
        if kind == 'TEXT':
            return '表格文字'
        return '表格粗线' if old == 'V' else '表格细线'
    if i >= 1748:
        return '技术说明'
    if 681 <= i <= 685 or 758 <= i <= 762 or 828 <= i <= 832 or 953 <= i <= 966:
        return '表面结构'
    if 967 <= i <= 1007:
        return '形位公差'
    if 1008 <= i <= 1021:
        return '剖切位置' if old == 'B' else '视图符号'
    if i in (637, 714, 784, 1499, 1500) or 1319 <= i <= 1321 or 1654 <= i <= 1656:
        return '视图符号'
    if (old == 'C' or 622 <= i <= 636 or 699 <= i <= 713 or 769 <= i <= 783
            or 1022 <= i <= 1041 or 1204 <= i <= 1209 or i == 1329
            or 1332 <= i <= 1335 or 1675 <= i <= 1680):
        # 原图用短实线衔接孔心、节圆交点，避免交点落在间隙上。
        if old == 'D':
            e.dxf.ltscale = 2.
        return '中心线'
    if old == 'D' and (i <= 609 or 1215 <= i <= 1274 or 1322 <= i <= 1464
                       or 1508 <= i <= 1650):
        # 螺纹细线、局部剖波浪线归入样张已有的细实线层。
        return '齿形细线'
    return {'H': '虚线', 'F': '剖面线', 'V': '轮廓线', 'T': '尺寸标注', 'D': '尺寸标注'}[old]


def paint(e, layer):
    e.dxf.layer = layer
    e.dxf.color = 256
    e.dxf.linetype = 'BYLAYER'
    e.dxf.lineweight = -1


for idx, ent in enumerate(es):
    paint(ent, classify(idx, ent))

style = doc.dimstyles.duplicate_entry('EZDXF', 'GB-A1')
style.update_dxf_attribs(dict(dimtxsty='ISO_DIM', dimtxt=3.5, dimasz=3.5, dimclrd=256,
                              dimclre=256, dimclrt=256, dimtad=1, dimdsep=46, dimscale=1,
                              dimexo=0, dimexe=2, dimgap=1, dimtih=0, dimtoh=0))
expected = []


def options(text='<>', factor=1, digits=0):
    return dict(dimstyle='GB-A1', text=text, dxfattribs={'layer': '尺寸标注'},
                override={'dimlfac': factor, 'dimdec': digits, 'dimzin': 8, 'dimdsep': 46})


def bind(o, first, last, shown, nominal, tol=None):
    """保持原排版和上下偏差，以真实定义点和比例创建原生标注。"""
    if tol is not None:
        up, down, digits = tol
        o.set_tolerance(up, down, hfactor=1 if up == down else .7, align=1, dec=digits,
                        leading_zeros=True, trailing_zeros=True)
    o.commit()
    e = o.dimension
    paint(e, '尺寸标注')
    blk = doc.blocks.new_anonymous_block('D')
    e.dxf.geometry = blk.name
    e.dxf.text_midpoint = es[shown].dxf.insert
    for j in range(first, last + 1):
        item = es[j]
        assert item.is_alive and item.dxf.layer == '尺寸标注', j
        m.move_to_layout(item, blk)
    expected.append(nominal)


# 直接用尺寸界线起点、箭头线及原文字校验线性标注。C—C、D 向均为 1:2。
for last in [855, 864, 873, 882, 891, 900, 909, 919, 952, *range(1066, 1193, 9),
             1303, 1473, 1482, 1665, 1674, 1689, 1698]:
    first = last - 8
    a, b, c = [e.dxf.start for e in es[first:first + 3]]
    v = es[first].dxf.end - a
    vertical = abs(v.y) < 1e-8
    label = es[last].dxf.text
    nominal = float(label.split('±')[0].strip('()').split('⌀')[-1])
    text = {1192: '(<>)', 1303: '4×%%c<>'}.get(last, '<>')
    tol = {864: (.027, .027, 3), 873: (.030, .030, 3), 891: (.10, .10, 2)}.get(last)
    obj = m.add_linear_dim(c, a, b, angle=90 if vertical else 0,
                           **options(text, 2 if last >= 1473 else 1))
    bind(obj, first, last, last, nominal, tol)

# 窄位外箭头分别使用两侧落点。18 和 10 同属 C—C，4×12 属 D 向。
for first, last, shown, right, factor, text, nominal in [
        (611, 618, 618, 614, 1, '<>', 10), (692, 698, 698, 695, 1, '6×<>', 8),
        (1483, 1490, 1489, 1486, 2, '<>', 18), (1491, 1498, 1498, 1495, 2, '<>', 10),
        (1709, 1715, 1715, 1712, 2, '4×<>', 12)]:
    a, b = es[first].dxf.end, es[right].dxf.end
    obj = m.add_linear_dim(a, a, b, **options(text, factor))
    bind(obj, first, last, shown, nominal)

# 半径、直径的引线落点均在实际轮廓，保留 H7 和原图上下偏差。
for first, centre, radius in [(687, (170, 532), 55), (764, (290, 532), 65),
                              (834, (430, 532), 80), (925, (580, 485), 13),
                              (1304, (582, 307), 9), (1309, (87, 310), 12),
                              (1314, (547, 264), 8)]:
    obj = m.add_radius_dim(centre, mpoint=es[first].dxf.end, **options('R<>'))
    bind(obj, first, first + 4, first + 4, radius)
for first, centre, diameter, qty, dev in [
        (638, (170, 532), 80, '', .030), (715, (290, 532), 100, '', .035),
        (785, (430, 532), 130, '', .040), (920, (580, 485), 16, '4×', 0),
        (1199, (352, 299), 13.5, '8×', 0)]:
    text = qty + '%%c<>' + (' H7' if dev else '')
    obj = m.add_diameter_dim(centre, mpoint=es[first].dxf.end,
                             **options(text, digits=int(diameter == 13.5)))
    bind(obj, first, first + (42 if dev else 4), first + 4, diameter,
         (dev, 0., 3) if dev else None)


def chain(start, stop):
    seq = es[start:stop]
    assert all(e.dxftype() == 'LINE' for e in seq)
    assert all(a.dxf.end.isclose(b.dxf.start) for a, b in zip(seq, seq[1:]))
    return [tuple(e.dxf.start)[:2] for e in seq] + [tuple(seq[-1].dxf.end)[:2]]


def hatch(points):
    if points[0] == points[-1]:
        points = points[:-1]
    h = m.add_hatch(color=256, dxfattribs={'layer': '剖面线'})
    # 原剖面线 y=x+k，k 间隔 3.25，折算为线间法向距。
    h.set_pattern_fill('ANSI31', color=256, angle=0, scale=3.25 / sqrt(2) / 3.175)
    paint(h, '剖面线')
    h.paths.add_polyline_path(points, is_closed=True)


# 油孔、地脚孔两侧局部剖、C—C、螺孔放大，沿实际波浪线及钻尖轮廓闭合。
hatch(chain(409, 449) + chain(589, 592)[1:])
hatch(chain(549, 589)[::-1] + chain(599, 602)[1:])
hatch(chain(1215, 1275) + [(565, 357), (565, 377)])
hatch([(587, 357), (598, 357), (598, 377), (587, 377)])
section = chain(1336, 1362)
# 从左右外壁回退至内侧肋根，排除纵切肋。
hatch([({656.: 665., 771.: 762.}.get(x, x), y) for x, y in section])
hatch(chain(1501, 1616))
for e in es:
    if e.dxf.layer == '剖面线':
        assert e.dxftype() == 'LINE'
        m.delete_entity(e)

for key in ('B', 'V', 'D', 'T', 'C', 'F', 'H', 'G'):
    if key in doc.layers:
        doc.layers.remove(key)
doc.header['$CLAYER'] = '轮廓线'
doc.header['$DIMSTYLE'] = 'GB-A1'
doc.header['$LWDISPLAY'] = 1
doc.header['$LTSCALE'] = 1.
doc.header['$MEASUREMENT'] = 1
doc.header['$EXTMIN'], doc.header['$EXTMAX'] = (0, 0, 0), (841, 594, 0)
doc.set_modelspace_vport(640, center=(420.5, 297))
dest.parent.mkdir(exist_ok=True)
doc.saveas(dest)

check = ezdxf.readfile(dest)
report = check.audit()
assert not report.errors and not report.fixes and check.units == 4
ms = check.modelspace()
dims = ms.query('DIMENSION')
assert len(dims) == len(expected)
for obj, target in zip(dims, expected):
    measured = obj.get_measurement() * obj.override().get('dimlfac', 1.)
    assert isclose(measured, target, abs_tol=1e-6), (measured, target)
    assert all(e.dxf.layer == '尺寸标注' and e.dxf.color == 256 for e in check.blocks[obj.dxf.geometry])
assert all(e.dxf.layer in layers and e.dxf.color == 256 and e.dxf.linetype == 'BYLAYER'
           and e.dxf.lineweight == -1 for e in ms)
counts = [len(list(hatch_entity(h, jiggle_origin=False))) for h in ms.query('HATCH')]
assert len(counts) == 6 and min(counts) > 0
print(dest.name, 'DIMENSION', len(dims), 'HATCH', counts, Counter(e.dxf.layer for e in ms))
