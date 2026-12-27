"""模具、脱模与爆炸动画的清单和证据检查。不会用文件名推断几何可行性。"""
from collections import Counter, defaultdict
from pathlib import Path, PureWindowsPath
import csv
import hashlib
import re

import 箱体明细 as shell
import 装拆明细 as fit

SPEC = Path(__file__).with_name("模具分块、脱模仿真与爆炸动画.md").read_text(encoding="utf-8-sig")
POINTS = tuple(re.findall(r"^- \*\*([MTE]\d{2} .+?)\*\*", SPEC, re.M))
if [p[:3] for p in POINTS] != [f"{g}{i:02}" for g,n in (("M", 6), ("T", 5), ("E", 6)) for i in range(1, n+1)]:
    raise ValueError("专项规范须依次列出 M01～M06、T01～T05 和 E01～E06")
PROCESS_POINTS = tuple(p for p in POINTS if p[0] in "MT")
ASSEMBLY_POINTS = tuple(p for p in POINTS if p[0] == "E")

LIST = ("总装配置", "类别", "文件", "对象配置", "范围与依据", "清单来源")
DETAIL = fit.META + LIST + ("检查点", "状态", "判据", "实测结果或理由", "证据文件", "交付文件", "整改与复验")
HASH = fit.META + ("包内相对路径", "字节数", "SHA256", "关联检查点")
TYPES = ("装配爆炸", "单件无装配", "其他成形件")
ORDER = shell.ORDER
STEP = ".step .stp"
DATA = ".csv .json"
PAGE = ".html .htm"
FILM = ".mp4"
# 同一元组的各类文件均须有实物。类内的扩展名互为备选。
NEED = {
    "M01": (STEP,), "M02": (STEP, DATA), "M03": (DATA,), "M04": (STEP, DATA),
    "M05": (DATA,), "M06": (DATA,),
    "T01": (DATA,), "T02": (DATA,), "T03": (DATA,), "T04": (DATA,),
    "T05": (".pdf", ".py .md .txt .swp .bas .ipynb"),
    "E01": (".sldasm .step .stp .x_t .x_b", DATA), "E02": (DATA,), "E03": (DATA,),
    "E04": (FILM,), "E05": (PAGE, ".png .jpg .jpeg", DATA), "E06": (DATA,),
}
TITLES = {"M": "模具分块", "T": "脱模仿真", "E": "爆炸视图与复装"}


def files(record):
    return tuple(record.with_name(record.stem + "-" + name + ".csv")
                 for name in ("专项清单", "专项明细", "专项附件"))


def points(item):
    return ASSEMBLY_POINTS if item[1] in TYPES[:2] else PROCESS_POINTS


def applicable(item):
    return item[1] in ("铸造", "其他成形件", "装配爆炸")


def animation_targets(meta, configs):
    """只有主表明确开启的配置才展开 E 项。旧记录按其原规范归档。"""
    selection = meta.get("爆炸动画", "不制作").strip()
    if selection == "不制作":
        return set()
    if selection == "全部":
        return set(configs)
    selected = [item.strip() for item in selection.split("、")]
    if (any(not item or item in ("全部", "不制作") for item in selected)
            or len(set(selected)) != len(selected)):
        raise ValueError("爆炸动画范围须为不制作、全部或不重复的总装配置")
    unknown = set(selected) - set(configs)
    if unknown:
        raise ValueError("爆炸动画所选配置未在装拆清单登记 " + "、".join(sorted(unknown)))
    return set(selected)


def inventory(record, meta=None):
    """工艺对象按实物登记。默认没有演示对象，可只保留专项清单表头。"""
    housings = shell.inventory(shell.files(record)[0])
    parts = fit.inventory(fit.files(record)[0])
    by_config = defaultdict(list)
    for config, _, name, cfg, *_ in parts.values():
        by_config[config].append((name, cfg))
    objects = {}
    targets = animation_targets(meta or {}, by_config)
    covered = set()
    for line, item in fit.read_rows(files(record)[0], LIST):
        config, kind, name, cfg, why, src = item
        key = item[:4]
        if kind not in TYPES or not all(item) or key in objects:
            raise ValueError(f"专项清单第 {line} 行有重复、空字段或未知类别")
        if config not in by_config:
            raise ValueError(f"专项清单第 {line} 行的总装配置未在装拆清单登记")
        if kind == "其他成形件":
            if (config, name, cfg) in housings and housings[config, name, cfg][3] == "铸造":
                raise ValueError(f"专项清单第 {line} 行重复登记了铸造箱体")
            if (name, cfg) not in by_config[config]:
                raise ValueError(f"专项清单第 {line} 行成形件与装拆位置不符")
        else:
            if config not in targets:
                raise ValueError(f"专项清单第 {line} 行未启用爆炸动画 {config}，清除旧演示行并核对本次范围")
            if kind == "单件无装配" and (by_config[config] != [(name, cfg)]
                                       or name.lower().endswith(".sldasm")):
                raise ValueError(f"专项清单第 {line} 行不能将装配或多个位置列为单件")
            covered.add(config)
        objects[key] = item
    missing = targets - covered
    if missing:
        raise ValueError("漏列专项演示范围 " + "、".join(sorted(missing)))
    extra = {item[0] for item in objects.values() if item[1] == "其他成形件"}
    for (config, name, cfg), row in housings.items():
        method, why, src = row[3:]
        if method == "无箱体":
            # 只在没有任何开模对象的配置保留一组范围说明。
            for c in sorted(by_config.keys() - extra):
                item = (c, method, name, cfg, why, src)
                objects[item[:4]] = item
            continue
        if (name, cfg) not in by_config.get(config, ()):
            raise ValueError(f"箱体 {config}/{name}/{cfg} 缺少对应装拆位置")
        if (config, "其他成形件", name, cfg) in objects:
            if method != "其他":
                raise ValueError("成形件工艺与箱体清单不一致 " + name)
            continue
        item = (config, method, name, cfg, why, src)
        objects[item[:4]] = item
    # 在有箱体与无箱体配置并存时，也必须对未列的配置说明工艺边界。
    unexplained = set(by_config) - {i[0] for i in objects.values() if i[1] not in TYPES[:2]}
    if unexplained:
        raise ValueError("缺工艺范围 " + "、".join(sorted(unexplained)))
    return sorted(objects.values())


def expand(record, meta):
    items = inventory(record, meta)
    base = tuple(meta[k] for k in fit.META)
    if any(not v or v == "待填写" for v in base):
        raise ValueError("先填写主表任务、对象和修订")
    dest = files(record)[1]
    entries = [base + item + (p, "待验证", "", "", "", "", "")
               for item in items for p in points(item)]
    fit.write_new(dest, DETAIL, entries)
    return len(items), len(entries), dest


def package_root(record, base=None):
    directory = record.resolve().parent
    if base is None:
        base = directory.parent if directory.name == "04-复核" else directory
    base = Path(base).resolve()
    if not base.is_dir() or not record.resolve().is_relative_to(base):
        raise ValueError("交付根必须是包含主表的实际目录")
    return base


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def signature(p):
    """只筛除明显的后缀伪装或无效容器。播放及实体读回另查。"""
    ext = p.suffix.lower()
    with p.open("rb") as stream:
        head = stream.read(2048)
        if ext in (".step", ".stp"):
            stream.seek(max(p.stat().st_size - 1024, 0))
            return head.lstrip().startswith(b"ISO-10303-21;") and b"END-ISO-10303-21;" in stream.read()
        if ext == ".mp4":
            return head[4:8] == b"ftyp" and p.stat().st_size > 32
        if ext == ".pdf":
            return b"%PDF-" in head[:1024]
        if ext in (".htm", ".html"):
            return b"<html" in head.lower() or b"<!doctype html" in head.lower()
        if ext == ".png":
            return head.startswith(b"\x89PNG\r\n\x1a\n")
        if ext in (".jpg", ".jpeg"):
            return head.startswith(b"\xff\xd8")
    return True


def checked_path(cell, record, root, blocked):
    raw = cell.partition("#")[0].strip()
    if not raw or PureWindowsPath(raw).anchor or "://" in raw or ":" in raw or "\0" in raw:
        raise ValueError("专项证据须为包内相对文件 " + raw[:90])
    p = (record.parent / raw).resolve()
    if p in blocked:
        raise ValueError("专项清单、明细、附件表或其他审查表不可充当原始证据")
    if not p.is_relative_to(root):
        raise ValueError("专项路径越出交付根 " + raw)
    if not p.is_file() or p.stat().st_size == 0:
        raise ValueError("专项文件不存在或为空 " + raw)
    return p


class Attachments:
    def __init__(self, record, base):
        self.record = record
        self.root = package_root(record, base)
        self.blocked = {f.resolve() for f in (record, *files(record), *shell.files(record), *fit.files(record))}
        self.by_path = defaultdict(set)
        self.videos = set()
        self.inputs = {}

    def add(self, ref, code, product=False):
        if ref not in self.inputs:
            p = checked_path(ref, self.record, self.root, self.blocked)
            if not signature(p):
                raise ValueError("文件头或容器异常 " + p.name)
            self.inputs[ref] = p
        p = self.inputs[ref]
        self.by_path[p].add(code)
        # 只验播登记的实际视频，工艺记录本身不触发视频要求。
        if product and p.suffix.lower() == FILM:
            self.videos.add(p)
        return p

    def snapshots(self, prefix):
        entries = []
        for p in sorted(self.by_path):
            codes = self.by_path[p]
            sha = digest(p)
            entries.append(prefix + (p.relative_to(self.root).as_posix(), str(p.stat().st_size),
                                     sha, " ".join(sorted(codes))))
        return entries


def worst(states):
    return next((s for s in ORDER if s in states), "待验证")


def examine(record, meta, blank, base):
    """检查按对象展开的行和交付物，保留最不利结论。"""
    prefix = tuple(meta.get(k, "") for k in fit.META)
    refs = Attachments(record, base)
    expected = {}
    for item in inventory(record, meta):
        if any(blank(c) for c in item):
            raise ValueError("专项清单缺配置、范围依据或来源 " + "/".join(item[:4]))
        refs.add(item[-1], "范围")
        for point in points(item):
            expected[item[:4], point] = item
    errors, actions, notes = [], [], []
    counts = defaultdict(Counter)
    seen = set()
    molds = defaultdict(list)
    levels = []
    step_sets = defaultdict(dict)
    for line, row in fit.read_rows(files(record)[1], DETAIL):
        item = row[3:9]
        config, kind, name, cfg = item[:4]
        point, status, criteria, value, source, deliverables, action = row[9:]
        key = (item[:4], point)
        label = f"第 {line} 行 {config}/{name}/{cfg} {point}"
        if key in seen:
            errors.append(label + " 重复")
            continue
        if row[:3] != prefix or expected.get(key) != item:
            errors.append(label + " 与主表、配置、专项清单或检查点不符")
            continue
        seen.add(key)
        code = point[:3]
        before = len(errors)
        if status not in ORDER:
            errors.append(label + " 状态无效")
        if applicable(item) and status == "不适用":
            errors.append(label + " 该对象不可豁免专项")
        if not applicable(item) and status == "通过":
            errors.append(label + " 无开模或装配对象应逐项说明不适用，不能报实测通过")
        if blank(criteria) or blank(value):
            errors.append(label + " 缺判据、实测结果或范围理由")
        if status in ("不通过", "待验证"):
            if blank(action):
                errors.append(label + " 缺整改或验证步骤")
            else:
                actions.append(label + f" · {status} · {value} → {action}")
        if status != "待验证" or source:
            try:
                if blank(source):
                    raise ValueError("缺本版证据或范围依据")
                refs.add(source, code)
            except (ValueError, RuntimeError, OSError) as exc:
                errors.append(label + " " + str(exc))
        paths = set()
        if deliverables:
            for ref in deliverables.split("|"):
                try:
                    paths.add(refs.add(ref.strip(), code, product=code == "E04"))
                except (ValueError, RuntimeError, OSError) as exc:
                    errors.append(label + " " + str(exc))
        if status == "通过":
            suffixes = {p.suffix.lower() for p in paths}
            for group in NEED[code]:
                if not suffixes.intersection(group.split()):
                    errors.append(label + " 漏交 " + " 或 ".join(group.split()))
            if code in ("M01", "M02", "M04"):
                step_sets[item][code] = {p for p in paths if p.suffix.lower() in STEP.split()}
            if code == "E01" and not any(p.name.casefold() == name.casefold() for p in paths):
                errors.append(label + " 缺少专项清单中指定的实际装配入口")
        state = status if len(errors) == before or status == "不通过" else "待验证"
        counts[code[0]][state] += 1
        levels.append(state)
        if kind == "铸造":
            molds[config, name, cfg].append(state)
    for (key, p) in expected.keys() - seen:
        errors.append("/".join(key) + " 漏检 " + p)
        levels.append("待验证")
    for item, by_code in step_sets.items():
        paths = list(by_code.values())
        if any(a & b for i, a in enumerate(paths) for b in paths[:i]):
            errors.append(item[2] + " 毛坯、独立分块和组合状态需分别交付 STEP")
    # H07 比较成形几何和运动，装配演示归入 SW13.4。
    if molds:
        h07 = {r[3:6]: r[11] for _, r in fit.read_rows(shell.files(record)[1], shell.DETAIL)
               if r[10].startswith("H07 ")}
        for key, found in molds.items():
            bound = worst(found)
            claimed = h07.get(key, "")
            if claimed not in ORDER or ORDER.index(claimed) > ORDER.index(bound):
                errors.append("/".join(key) + f" H07 与工艺明细冲突，最不利状态为{bound}")
    notes.append(f"专项明细 {len(seen)}/{len(expected)} 行。")
    for g, title in TITLES.items():
        n = len({k for k, p in expected if p.startswith(g)})
        if g == "E" and not n:
            continue
        notes.append(f"{g}　{title}　{n} 个对象　" + "　".join(f"{s} {counts[g][s]}" for s in ORDER))
    return refs, prefix, worst(levels), errors, actions, notes


def register(record, meta, blank, base=None):
    refs, prefix, state, errors, _, _ = examine(record, meta, blank, base)
    if errors:
        raise ValueError("专项明细有缺口，先复核。" + errors[0])
    if state not in ("通过", "不适用"):
        raise ValueError("先完成专项逐项检查，再登记附件")
    entries = refs.snapshots(prefix)
    dest = files(record)[2]
    fit.write_new(dest, HASH, entries)
    return len(entries), dest


def review(record, meta, rows, blank, base=None):
    errors, actions, notes = [], [], []
    state, movies = "待验证", set()
    try:
        refs, prefix, state, errors, actions, notes = examine(record, meta, blank, base)
        movies = refs.videos
        manifest = files(record)[2]
        if state in ("通过", "不适用") or manifest.exists():
            actual = refs.snapshots(prefix)
            stored = [r for _, r in fit.read_rows(manifest, HASH)]
            if sorted(actual) != sorted(stored):
                changed = sorted({r[3] for r in set(actual) ^ set(stored)})
                errors.append("专项附件与登记时的范围、修订或文件摘要不符 " + "、".join(changed[:5]))
            else:
                notes.append(f"包内专项附件 {len(actual)} 份，版本、大小与 SHA-256 一致。")
        final = rows.get("SW13.4", ["待验证"])[0]
        if final not in ORDER or (state in ("待验证", "不通过") and ORDER.index(final) > ORDER.index(state)):
            errors.append(f"SW13.4 与专项最不利状态冲突，专项为{state}")
    except (OSError, RuntimeError, ValueError, csv.Error) as exc:
        errors.append(str(exc))
    if errors and state != "不通过":
        state = "待验证"
    return state, errors, actions, notes, movies

