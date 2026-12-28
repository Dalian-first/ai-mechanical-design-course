"""核对单页黑白 PDF 中两条可见粗实线的纸面净距。输入、输出均用 mm。

输入 JSON 见同目录《装配图专项审查》。依赖 numpy、pypdfium2、Pillow。
仅适用于平行或按同一方向收缩的直线段。弧线、虚线和遮挡关系另查。
"""
from pathlib import Path
import argparse
import hashlib
import json
import math
import numpy as np
import pypdfium2 as pdf


def require(test, message):
    if not test:
        raise ValueError(message)


def sample(page, section, ppm=64):
    a, b = np.asarray(section["起点"], dtype=float)
    c, d = np.asarray(section["终点"], dtype=float)
    pts = np.array([a, b, c, d])
    require(pts.shape == (4, 2) and np.isfinite(pts).all(), "纸面坐标无效")
    gap0, gap1 = np.linalg.norm(b-a), np.linalg.norm(d-c)
    require(min(gap0, gap1) > 0 and max(gap0, gap1) < 30, "两边界距离不合理")
    normal = (b-a)/gap0
    require(np.linalg.norm((d-c)-normal*gap1) < .003, "两端须按同一法向成对取点")
    axis_len = abs((c-a) @ np.array([-normal[1], normal[0]]))
    trim = float(section["避端毫米"])
    widths = np.array(section["线宽毫米"], dtype=float)
    require(widths.shape == (2,) and (widths >= .13).all() and (widths <= 2).all(), "粗线宽度无效")
    require(.5*max(widths) <= trim <= .15*axis_len and axis_len > 2*trim, "避端过多或不足")
    n = 1 + math.ceil((axis_len-2*trim)*ppm)
    s = np.linspace(trim/axis_len, 1-trim/axis_len, n)
    start = a[None, :]+s[:, None]*(c-a)[None, :]
    sep = (1-s)*gap0+s*gap1
    ideal = min(gap0, gap1)-sum(widths)*.5
    require(ideal > .25, "预估两实线重叠或间隔不足")
    # 按段落裁剪，斜线也只读取狭长局部。白色背景不能代替一对线。
    factor = 72/25.4
    pw, ph = page.get_size()
    samples, dark_centers, errors = [], 0, []
    max_w = max(widths)
    outside = max_w/2+.25
    offsets = np.arange(-math.ceil(outside*ppm), math.ceil((max(sep)+outside)*ppm)+1)/ppm
    for j in range(0, n, 1024):
        center = start[j:j+1024]
        right = sep[j:j+1024, None]
        coords = center[:, None, :]+normal[None, None, :]*offsets[None, :, None]
        l, bot = coords.min((0, 1))-.075
        r, top = coords.max((0, 1))+.075
        require(l >= 0 and bot >= 0 and r*factor < pw and top*factor < ph, "测量区超出页面")
        bmp = page.render(scale=ppm/factor, crop=(l*factor, bot*factor, pw-r*factor, ph-top*factor))
        arr = np.asarray(bmp.to_pil().convert("L"))[::-1]
        bins = np.floor(coords*ppm).astype(int)-np.rint([l*ppm,bot*ppm]).astype(int)
        grey = arr[bins[:, :, 1], bins[:, :, 0]]
        bmp.close()
        left_edge, right_edge = offsets[None, :], right-offsets[None, :]
        band1 = (grey < 128) & (np.abs(left_edge) < widths[0]/2+.105)
        band2 = (grey < 128) & (np.abs(right_edge) < widths[1]/2+.105)
        require(band1.any(axis=1).all() and band2.any(axis=1).all(), "找不到预期的两条连续实线")
        require((band1.sum(1)/ppm > widths[0]*.60).all() and
                (band2.sum(1)/ppm > widths[1]*.60).all(), "坐标或线宽不符，需检查试打")
        u = np.where(band1, left_edge, -np.inf).max(axis=1)
        v = np.where(band2, left_edge, np.inf).min(axis=1)
        white = v-u-1/ppm
        core = (left_edge > u[:, None]+.045) & (left_edge < v[:, None]-.045)
        dark_centers += int(((grey < 206) & core).any(axis=1).sum())
        errors.extend(abs(white-right[:, 0]+sum(widths)/2))
        samples.extend(white)
    least = min(samples)
    error = max(errors)
    # 判据独立列出，不允许用平均值掩盖某处断缝或计量误差。
    ok = least >= .70 and ideal >= .70 and not dark_centers and error < .08
    return {"对象":section["对象"], "采样线数":n, "像素每毫米":ppm, "两端各避开毫米":trim,
            "端部最小预估毫米":round(float(ideal),6), "最小净距毫米":round(float(least),6),
            "最大净距毫米":round(float(max(samples)),6), "中间被穿越次数":dark_centers,
            "与图面预估最大差毫米":round(float(error),6), "数值检查": "通过" if ok else "复查"}


def measure(config):
    config = Path(config)
    info = json.loads(config.read_text(encoding="utf-8-sig"))
    require(info["图号"].strip() and info["修订"].strip(), "缺少图号或修订")
    rows = info["区段"]
    require(rows and len(set(item["对象"] for item in rows)) == len(rows)
            and all(item["对象"].strip() for item in rows), "对象不可缺失或重复")
    report = {"图号":info["图号"],"修订":info["修订"]}
    for kind in ("交付PDF","CAD试打"):
        name = info[kind]
        path = config.parent/name
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        if kind == "CAD试打":
            require(sha != report["交付PDF"]["SHA256"],"请分别提供交付文件和 CAD 实际试打")
        with pdf.PdfDocument(path) as doc:
            require(len(doc)==1,"使用本张单页文件")
            page=doc[0]
            size=np.array(page.get_size())*25.4/72
            require(np.max(abs(size-info["图幅毫米"])) < .20, "图幅与输入不符，检查打印比例")
            report[kind]={"文件":name, "SHA256":sha, "图幅毫米":[round(float(x),4) for x in size],
                           "区段":[sample(page, row) for row in rows]}
    return report


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("坐标文件",type=Path)
    cli.add_argument("实测报告",type=Path)
    args=cli.parse_args()
    result=measure(args.坐标文件)
    with args.实测报告.open("x",encoding="utf-8") as out:
        json.dump(result,out,ensure_ascii=False,indent=2)
    if any(row["数值检查"]!="通过" for key in ("交付PDF","CAD试打") for row in result[key]["区段"]):
        raise SystemExit("存在不连续、净距不足或轨迹偏离预期的区段，打开原图复查。")
    print(result["图号"], "数值检查通过。虚实、齿根、端部收口与剖面仍须另核。")
