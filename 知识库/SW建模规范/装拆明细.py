"""SW11.4 的逐配置、逐位置双向装拆记录。仅核文档，不推断机械可行性。"""
import csv
from collections import Counter

META = ("任务与组号", "对象与配置", "修订")
LIST = ("总装配置", "实例路径", "文件", "零件配置", "装拆单元", "清单来源")
DETAIL = META + LIST + ("检查点", "状态", "实查结果", "证据文件", "整改与复验")
POINTS = ("装1 装入次序", "装2 装入通道", "装3 定位与传力", "装4 安装工具",
          "拆1 拆卸次序", "拆2 退出通道", "拆3 拆卸工具", "拆4 防损与复装")
WORST = ("不通过", "待验证", "通过")


def files(record):
    return (record.with_name(record.stem + "-装拆清单.csv"),
            record.with_name(record.stem + "-逐件装拆.csv"))


def write_new(path, columns, rows):
    with path.open("x", encoding="utf-8-sig", newline="") as fp:
        writer = csv.writer(fp)
        writer.writerow(columns)
        writer.writerows(rows)


def read_rows(path, fields):
    if not path.is_file():
        raise ValueError("缺少 " + path.name)
    with path.open(encoding="utf-8-sig", newline="") as fp:
        rows = csv.reader(fp, strict=True)
        if tuple(next(rows, ())) != fields:
            raise ValueError(path.name + " 表头与模板不符")
        for row in rows:
            if not row:
                continue
            if len(row) != len(fields):
                raise ValueError(f"{path.name} 第 {rows.line_num} 行列数错误")
            yield rows.line_num, tuple(cell.strip() for cell in row)


def inventory(path):
    # 位置键取总装配置及完整实例路径。同名不同孔位必须各有一行。
    items = {}
    for line, row in read_rows(path, LIST):
        key = row[:2]
        if key in items:
            raise ValueError(f"清单第 {line} 行重复位置 {' / '.join(key)}")
        if any(not cell for cell in row):
            raise ValueError(f"清单第 {line} 行有空字段")
        items[key] = row
    if not items:
        raise ValueError("装拆清单为空，请先列出各配置和安装位置")
    return items


def expand(record, meta):
    source, dest = files(record)
    items = inventory(source)
    base = tuple(meta[k] for k in META)
    if any(not value or value == "待填写" for value in base):
        raise ValueError("先填写主表任务、对象和修订")
    write_new(dest, DETAIL, (base + item + (point, "待验证", "", "", "")
                             for item in items.values() for point in POINTS))
    return len(items), dest


def review(record, meta, state, blank, evidence_issue):
    source, dest = files(record)
    errors, todo, summary = [], [], []
    prefix = tuple(meta.get(k, "") for k in META)
    seen = set()
    counts = {"装": Counter(), "拆": Counter()}
    evidence = {}

    def proof_issue(cell):
        raw = cell.partition("#")[0].strip()
        if raw not in evidence:
            issue = evidence_issue(cell, record)
            if not issue and (record.parent / raw).resolve() in (source.resolve(), dest.resolve()):
                issue = "装拆表不能作为自身证据"
            evidence[raw] = issue
        return evidence[raw]

    try:
        items = inventory(source)
        for row in items.values():
            issue = proof_issue(row[-1])
            if issue or any(blank(x) for x in row[:-1]):
                errors.append(f"{row[0]} / {row[1]} 清单来源或对象无效 {issue}")
        for line, row in read_rows(dest, DETAIL):
            point, status, finding, proof, action = row[-5:]
            key = row[3:5]
            label = f"明细第 {line} 行 {key[0]} / {key[1]} {point}"
            if row[:3] != prefix or items.get(key) != row[3:-5]:
                errors.append(label + " 与主表或装拆清单不符")
                continue
            if point not in POINTS or status not in WORST:
                errors.append(label + " 检查点或状态无效，逐件装拆不得豁免")
                continue
            if (key, point) in seen:
                errors.append(label + " 重复")
                continue
            seen.add((key, point))
            counts[point[0]][status] += 1
            if blank(finding):
                errors.append(label + " 缺实查结果或缺口")
            if status != "待验证" or proof:
                issue = proof_issue(proof)
                if issue:
                    errors.append(label + " " + issue)
            if status != "通过":
                if blank(action):
                    errors.append(label + " 缺整改与复验")
                else:
                    todo.append(f"{label} · {status} · {finding} → {action}")
        for key in items:
            missing = [p for p in POINTS if (key, p) not in seen]
            if missing:
                errors.append(" / ".join(key) + " 漏检 " + "、".join(missing))
        expected = len(items) * len(POINTS)
        summary.append(f"按清单核对 {len(items)} 个配置位置，明细 {len(seen)}/{expected} 行。")
        for direction, cnt in counts.items():
            summary.append(("装入" if direction == "装" else "拆卸") + "　" +
                           "　".join(f"{k} {cnt[k]}" for k in WORST))
        result = next((v for v in WORST if any(c[v] for c in counts.values())), "待验证")
        if state != result:
            errors.append(f"主表与明细最不利状态不一致，明细为{result}")
        if errors and result == "通过":
            result = "待验证"
    except (ValueError, OSError, csv.Error, RuntimeError) as exc:
        errors.append(str(exc))
        result = "待验证"
    return result, errors, todo, summary

