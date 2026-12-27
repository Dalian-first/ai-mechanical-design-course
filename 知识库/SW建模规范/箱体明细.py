"""SW06 分件记录。读取项目正文中的检查点，校验清单、主表与证据之间的对应关系。"""
import csv
import re
from collections import Counter
from pathlib import Path
import 装拆明细 as fit

SPEC = Path(__file__).with_name("箱体结构与铸造审查.md").read_text(encoding="utf-8-sig")
POINTS = tuple(re.findall(r"^- \*\*(H\d{2} .+?)\*\*", SPEC, re.M))
if [p[:3] for p in POINTS] != [f"H{i:02}" for i in range(1, 17)]:
    raise ValueError("请核对箱体规范 H01～H16 的编号与顺序")
PARENT = {p: f"SW06.{i//4 + 1}" for i, p in enumerate(POINTS)}
MAIN = tuple(dict.fromkeys(PARENT.values()))
LIST = ("总装配置", "文件", "零件配置", "工艺", "部位与范围依据", "清单来源")
DETAIL = fit.META + LIST + ("主项", "检查点", "状态", "部位与判据", "实测结果或理由", "证据文件", "整改与复验")
METHODS = ("铸造", "焊接", "机加工", "其他", "无箱体")
ORDER = ("不通过", "待验证", "通过", "不适用")
MANDATORY = {"H01", "H02", "H04", "H09", "H15", "H16"}


def files(record):
    return tuple(record.with_name(record.stem + "-" + name + ".csv") for name in ("箱体清单", "箱体审查"))


def inventory(path):
    items = {}
    for line, row in fit.read_rows(path, LIST):
        key = row[:3]
        if key in items or not all(row) or row[3] not in METHODS:
            raise ValueError(f"箱体清单第 {line} 行有重复对象、空字段或未知工艺")
        items[key] = row
    if not items:
        raise ValueError("须先填写箱体清单。无箱体也要列出对象和范围依据")
    if len(items) > 1 and any(row[3] == "无箱体" for row in items.values()):
        raise ValueError("无箱体只能用于整份任务均无箱体的情形")
    return items


def expand(record, meta):
    source, dest = files(record)
    items = inventory(source)
    base = tuple(meta[k] for k in fit.META)
    if any(not value or value == "待填写" for value in base):
        raise ValueError("先填写主表任务、对象和修订")
    fit.write_new(dest, DETAIL, (base + item + (PARENT[p], p, "待验证", "", "", "", "")
                                 for item in items.values() for p in POINTS))
    return len(items), dest


def review(record, meta, rows, blank, evidence_issue):
    source, dest = files(record)
    base = tuple(meta.get(k, "") for k in fit.META)
    seen, errors, todo, notes = set(), [], [], []
    levels = {k: Counter() for k in MAIN}
    blocked = {p.resolve() for p in (*files(record), *fit.files(record))}
    def check_proof(raw):
        issue = evidence_issue(raw, record)
        if not issue and (record.parent / raw.partition("#")[0].strip()).resolve() in blocked:
            return "清单和检查表不能充当原始实测证据"
        return issue

    try:
        items = inventory(source)
        for key, item in items.items():
            issue = check_proof(item[-1])
            if issue or any(blank(x) for x in item[:3] + item[4:5]):
                errors.append(f"{' / '.join(key)} 清单依据或对象无效 {issue}")
        for line, row in fit.read_rows(dest, DETAIL):
            key = row[3:6]
            main, p, state, target, value, proof, action = row[-7:]
            label = f"第 {line} 行 {key[1]} {p}"
            if row[:3] != base or items.get(key) != row[3:-7]:
                errors.append(label + " 存在对象、修订或清单错配")
                continue
            if main != PARENT.get(p) or state not in ORDER or (key, p) in seen:
                errors.append(label + " 编号、归属、状态错误或重复")
                continue
            seen.add((key, p))
            levels[main][state] += 1
            method = items[key][3]
            must = p[:3] in MANDATORY or (method == "铸造" and p[:3] in {"H05", "H06", "H07", "H08"})
            if method == "无箱体" and state != "不适用":
                errors.append(label + " 无箱体应逐条说明不适用理由")
            elif method != "无箱体" and must and state == "不适用":
                errors.append(label + " 本工艺的必要检查不可豁免")
            if state == "通过" and p[:3] in {"H15", "H16"} and meta.get("SW实机") != "已操作":
                errors.append(label + " 没有本版 SW 实机记录")
            if blank(target) or blank(value):
                errors.append(label + " 缺部位、判据、实测结果或适用性理由")
            if state in ("通过", "不通过") or proof:
                issue = check_proof(proof)
                if issue:
                    errors.append(label + " " + issue)
            if state in ("不通过", "待验证"):
                if blank(action):
                    errors.append(label + " 缺整改与复验")
                else:
                    todo.append(f"{label} · {state} · {value} → {action}")
        for key in items:
            miss = [p[:3] for p in POINTS if (key, p) not in seen]
            if miss:
                errors.append(" / ".join(key) + " 漏检 " + "、".join(miss))
        notes.append(f"覆盖 {len(items)} 个对象或范围声明，明细 {len(seen)}/{len(items)*len(POINTS)} 行。")
    except (OSError, ValueError, csv.Error, RuntimeError) as exc:
        errors.append(str(exc))
    results = {}
    for k,c in levels.items():
        results[k] = next((s for s in ORDER if c[s]), "待验证")
        if results[k] != rows.get(k, ["待验证"])[0]:
            errors.append(k + " 主表和明细最不利状态不一致，明细为" + results[k])
        notes.append(k + "　" + "　".join(f"{s} {c[s]}" for s in ORDER))
    return results, errors, todo, notes
