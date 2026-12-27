"""按本目录规范建立和复核 SW 逐项检查记录。只查记录完整性，不能代替实机检查。"""
import argparse
import csv
import hashlib
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path
import 装拆明细 as fit
import 箱体明细 as shell
import 专项明细 as extra
import 交付核验 as delivery

HERE = Path(__file__).resolve().parent
CODES = [f"SW{i:02}" for i in range(1, 14)]
STATES = ("通过", "不通过", "待验证", "不适用")
FIELDS = ("任务与组号", "对象与配置", "修订", "交付范围", "爆炸动画", "软件与环境", "SW实机",
          "检查人", "检查日期", "规范标识")
TABLE = "| 编号 | 检查点 | 状态 | 对象、判据、实查结果或理由 | 证据文件 | 后续处理或复验 |"
DIVIDER = "|---|---|---|---|---|---|"
# 下列条款的通过结论须以本版实际操作为依据。
MACHINE = set(("SW02.4 SW03.4 SW08.3 SW09.4 SW10.2 SW10.3 SW10.4 "
               "SW11.1 SW11.2 SW11.4 SW12.1 SW12.4 SW13.2 SW13.3").split())
BLANK = {"", "-", "—", "/", "无", "略", "同上", "已检查", "已完成", "已核实", "符合",
         "待填写", "未填写", "待定", "未确认", "不涉及", "不需要", "无此项", "见附件",
         "无问题", "ok", "n/a", "na", "todo", "tbd", "示例", "未知", *STATES}


def schema():
    source = (HERE / "README.md").read_text(encoding="utf-8-sig")
    modules, checks = {}, {}
    active = None
    for line in source.splitlines():
        if line.startswith("## "):
            match = re.fullmatch(r"## (SW\d{2}) (.+)", line)
            active = match[1] if match else None
            if active:
                if active in modules:
                    raise ValueError("规范中重复的模块 " + active)
                modules[active] = match[2]
        if line.startswith("- **SW"):
            match = re.fullmatch(r"- \*\*(SW\d{2}\.\d+) (.+?)\*\* (.+)", line)
            if not match or match[1] in checks or match[1].split(".")[0] != active:
                raise ValueError("规范子项编号或所属模块异常 " + line[:30])
            checks[match[1]] = match[2]
    if list(modules) != CODES or list(checks) != [f"{c}.{j}" for c in CODES for j in range(1, 5)]:
        raise ValueError("规范需含 SW01～SW13，且每模块按顺序列 4 条")
    rules = (HERE / "逐件装拆审查.md").read_text(encoding="utf-8-sig")
    spec = "\n".join((source, rules, *fit.DETAIL, *fit.POINTS, shell.SPEC, *shell.DETAIL, *shell.METHODS,
                      extra.SPEC, *extra.POINTS, *extra.TYPES, *extra.LIST, *extra.DETAIL, *extra.HASH,
                      repr(extra.NEED)))
    return modules, checks, hashlib.sha256(spec.encode("utf-8")).hexdigest()[:16]


def blank(value):
    return re.sub(r"\s+", "", value.casefold()).strip("。.") in BLANK


def fresh(path, content):
    if path.suffix.lower() != ".md":
        raise ValueError("请指定 .md 文件")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(content.rstrip() + "\n")


def template(fields=None):
    modules, checks, tag = schema()
    meta = dict.fromkeys(FIELDS, "待填写")
    meta["爆炸动画"] = "不制作"
    meta.update(fields or {})
    meta["规范标识"] = tag
    if meta["SW实机"] == "待填写":
        meta["SW实机"] = "未确认"
    out = ["# SW 建模审查记录", "", "从本次工作开始填写。初始状态全部为待验证，空白项尚未检查。", ""]
    for name, value in meta.items():
        value = value.strip()
        if not value or "\n" in value or "\r" in value or "|" in value:
            raise ValueError("字段需要单行有效文字 " + name)
        out.append(f"- **{name}** {value}")
    out += ["", "每行选填通过、不通过、待验证或不适用。证据写相对此表的文件路径，可用 # 标明页码或位置。"
            "判据和结果写清具体对象、配置与测值。待验证写缺口与下一步，不适用写范围依据，不通过写问题与整改。"
            "实机栏填已操作、未操作或未确认。详见知识库/SW建模规范/记录工具.md。"]
    out += ["", "逐件装拆归入 SW11.4。核对同名装拆清单，运行“展开装拆”，按配置和实例分别记录装入四项与拆卸四项。"
            "主表取最不利结论。缺项、缺方向或缺证据均不可报通过。"]
    out += ["", "每次按 SW06 先填同名箱体清单，按配置运行“展开箱体”。每件 H01～H16 各留判据、测值和证据。无箱体列范围及理由。四条主项按明细最不利结果汇总。"]
    out += ["", "运行“展开专项”按对象查模具分块 M01～M06、脱模仿真 T01～T05。无附加对象时专项清单仅保留表头。"
            "工艺几何联查 H07，真实装拆联查 SW11.4。所有适用专项限制 SW13.4。交付前登记附件，独立解压复验。"]
    if meta["爆炸动画"] != "不制作":
        out += ["", "仅按主表指定的演示配置查 E01～E06。核对题号、组号、版本、总装入口与关键参数，解压后验播。"]
    for module, title in modules.items():
        out += ["", f"## {module} {title}", "", TABLE, DIVIDER]
        for i in range(1, 5):
            key = f"{module}.{i}"
            out.append(f"| {key} | {checks[key]} | 待验证 |  |  |  |")
    return "\n".join(out) + "\n"


def parse(text, modules, checks):
    meta, rows, problems, seen = {}, {}, [], []
    active = ""
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("# ") or line in (TABLE, DIVIDER):
            continue
        if line.startswith("## "):
            active = line[3:].split(" ", 1)[0]
            if active not in modules or line != f"## {active} {modules[active]}":
                problems.append(f"第 {n} 行模块标题无效")
                active = ""
            else:
                seen.append(active)
            continue
        m = re.fullmatch(r"- \*\*([^*]+)\*\*\s*(.*)", line)
        if m:
            if m[1] in meta or m[1] not in FIELDS:
                problems.append(f"第 {n} 行元数据重复或无效")
            meta[m[1]] = m[2].strip()
            continue
        if not line.startswith("|"):
            if re.match(r"^SW\d", line):
                problems.append(f"第 {n} 行未按表格格式填写")
            continue
        cells = [c.strip() for c in line[1:-1].split("|")]
        if len(cells) != 6 or not line.endswith("|"):
            problems.append(f"第 {n} 行列数错误，请勿在单元格中使用竖线")
            continue
        key, title, *rest = cells
        if key not in checks or title != checks[key] or not key.startswith(active + "."):
            problems.append(f"第 {n} 行编号、名称或模块不匹配 {key}")
        elif key in rows:
            problems.append(f"{key} 重复")
        else:
            rows[key] = rest
    if seen != CODES:
        problems.append("模块标题有遗漏、重复或顺序错误")
    for name in FIELDS:
        if name != "SW实机" and blank(meta.get(name, "")):
            problems.append(f"请填写{name}")
    if meta.get("SW实机") not in ("已操作", "未操作", "未确认"):
        problems.append("SW实机须选择已操作、未操作或未确认")
    try:
        date.fromisoformat(meta.get("检查日期", ""))
    except ValueError:
        problems.append("检查日期须用 YYYY-MM-DD")
    return meta, rows, problems


def evidence_issue(cell, record):
    # 仅核对本地、非空的文件，不打开证据内容或解析外部链接。
    if blank(cell):
        return "未附证据文件"
    raw_path = cell.partition("#")[0].strip()
    if not raw_path or raw_path.startswith(("//", "\\\\")) or "://" in raw_path:
        return "证据须为本地文件"
    try:
        p = (record.parent / raw_path).resolve()
        if p == record.resolve() or p == (HERE / "检查表模板.md").resolve():
            return "不可用检查表本身作为证据"
        if not p.is_file() or p.stat().st_size == 0:
            return f"证据文件不存在或为空 {raw_path}"
    except (OSError, RuntimeError, ValueError):
        return "证据路径不可用"
    return ""


def inspect_record(record, base=None, archive=None, decode=False):
    modules, checks, tag = schema()
    meta, rows, problems = parse(record.read_text(encoding="utf-8-sig"), modules, checks)
    if meta.get("规范标识") != tag:
        problems.append("记录与当前规范版本不一致，请保留旧表并按新版重新核对")
    states, todo = {}, []
    for key, label in checks.items():
        if key not in rows:
            problems.append(f"{key} 缺行")
            states[key] = "待验证"
            continue
        state, finding, proof, action = rows[key]
        errors = []
        if state not in STATES:
            errors.append("无效状态")
        if blank(finding):
            errors.append("缺对象与实查结果、缺口或范围理由")
        if state in ("通过", "不通过") or not blank(proof):
            err = evidence_issue(proof, record)
            if err:
                errors.append(err)
        if state in ("不通过", "待验证") and blank(action):
            errors.append("请写整改或验证步骤")
        if state == "通过" and key in MACHINE and meta.get("SW实机") != "已操作":
            errors.append("没有本版 SW 实机操作记录")
        if state == "不适用" and key in ("SW01.1", "SW11.4", "SW13.4"):
            errors.append("任务范围、逐件装拆和最终核对不能整条豁免")
        if errors:
            problems.append(f"{key} {'、'.join(errors)}")
        states[key] = state if not errors or state == "不通过" else "待验证"
        if state in ("待验证", "不通过") and not blank(action):
            todo.append(f"{key} {label} · {finding} → {action}")
    shell_state, issues, actions, shell_summary = shell.review(record, meta, rows, blank, evidence_issue)
    if issues:
        problems.extend("SW06 " + issue for issue in issues)
        for k in shell.MAIN:
            states[k] = "不通过" if "不通过" in (states[k], shell_state[k]) else "待验证"
    todo.extend("SW06 " + action for action in actions)
    claimed = rows.get("SW11.4", ["待验证"])[0]
    fit_state, issues, actions, summary = fit.review(record, meta, claimed, blank, evidence_issue)
    if issues:
        problems.extend("SW11.4 " + issue for issue in issues)
        states["SW11.4"] = "不通过" if "不通过" in (fit_state, claimed) else "待验证"
    todo.extend("SW11.4 " + action for action in actions)
    special, issues, actions, extra_summary, movies = extra.review(record, meta, rows, blank, base)
    problems.extend("专项 " + issue for issue in issues)
    todo.extend("专项 " + action for action in actions)
    if any("H07 与工艺明细冲突" in issue for issue in issues):
        states["SW06.2"] = extra.worst((states["SW06.2"], special))
    if issues or special in ("不通过", "待验证"):
        states["SW13.4"] = extra.worst((states["SW13.4"], special))
    delivery_summary = []
    requested = meta.get("爆炸动画", "不制作") != "不制作"
    if base or archive or record.parent.name == "04-复核":
        try:
            delivery.check_presentation_files(extra.package_root(record, base), requested, movies)
        except (ValueError, OSError, RuntimeError) as exc:
            problems.append("交付范围 " + str(exc))
            states["SW13.4"] = extra.worst((states["SW13.4"], "待验证"))
    if archive or decode:
        delivery_summary, issues, actions = delivery.review(extra.package_root(record, base), archive, movies, decode)
        problems.extend(issues)
        todo.extend(actions)
        if issues or actions:
            states["SW13.4"] = extra.worst((states["SW13.4"], "待验证"))
    result = ["# SolidWorks 逐项复核汇总", "",
              "记录文件 " + record.name, ""]
    result += [f"- **{k}** {meta.get(k, '未填写')}" for k in FIELDS]
    result += ["", "| 模块 | 结论 | 通过 | 不通过 | 待验证 | 不适用 |",
               "|---|---|---:|---:|---:|---:|"]
    for code, name in modules.items():
        stats = Counter(v for k, v in states.items() if k.startswith(code + "."))
        status = next(v for v in ("不通过", "待验证", "通过", "不适用") if stats[v])
        result.append(f"| {code} {name} | {status} | " + " | ".join(str(stats[v]) for v in STATES) + " |")
    counts = Counter(states.values())
    if not counts["通过"] and not counts["不通过"] and not counts["待验证"]:
        problems.append("不可整份豁免")
    result += ["", "共 52 条　" + "　".join(f"{v} {counts[v]}" for v in STATES)]
    if problems:
        code = 2
        verdict = "记录不完整或有冲突，须补查。"
    elif counts["不通过"] or counts["待验证"] or meta["SW实机"] != "已操作":
        code = 1
        verdict = "阶段稿。存在未决项或尚无本版实机核验。"
    else:
        code = 0
        verdict = "记录齐备，适用项均填报通过。仍须结合本版实际证据确认结果。"
    result += ["", "**" + verdict + "**", "", "复核覆盖记录、状态、证据路径和专项附件摘要。仅在列出结果时执行 ZIP 比对。工具不运行 SW，几何和工艺另据实测判定。"]
    special_title = "模具分块、脱模仿真与爆炸动画" if requested else "模具分块与脱模仿真"
    package_title = "解压与验播" if requested else "解压与核包"
    for title, notes in [("SW06 箱体结构与铸造", shell_summary), ("SW11.4 逐件装拆", summary),
                         (special_title, extra_summary), (package_title, delivery_summary),
                         ("记录问题", problems), ("整改与待验证", todo)]:
        if notes:
            result += ["", "## " + title, ""] + ["- " + item for item in notes]
    return code, "\n".join(result) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    cmds = ap.add_subparsers(dest="op", required=True)
    new = cmds.add_parser("新建", help="新建一份逐项检查记录，拒绝覆盖")
    new.add_argument("记录", type=Path)
    for key in ["任务", "对象", "版本", "范围"]:
        new.add_argument("--" + key, required=True)
    new.add_argument("--环境", default="待填写")
    new.add_argument("--检查人", default="待填写")
    new.add_argument("--爆炸动画", metavar="总装配置", action="append",
                     help="默认不制作。仅按用户要求指定总装配置，可重复指定，或填全部")
    expand = cmds.add_parser("展开装拆", help="从装拆清单建立每个配置位置的双向八项明细")
    expand.add_argument("记录", type=Path)
    shells = cmds.add_parser("展开箱体", help="每个箱体配置建立 H01～H16 明细")
    shells.add_argument("记录", type=Path)
    more = cmds.add_parser("展开专项", help="按三张清单生成工艺明细。仅启用指定演示时增加 E 项")
    more.add_argument("记录", type=Path)
    files = cmds.add_parser("登记附件", help="核查并登记专项证据和交付文件摘要，拒绝覆盖")
    files.add_argument("记录", type=Path)
    files.add_argument("--交付根", type=Path)
    check = cmds.add_parser("复核", help="检查记录，返回 0 齐备、1 阶段稿、2 记录问题")
    check.add_argument("记录", type=Path)
    check.add_argument("--报告", type=Path)
    check.add_argument("--交付根", type=Path, help="解压后包含所有交付文件的根目录")
    check.add_argument("--压缩包", type=Path, help="与独立解压目录逐文件比对，仅对已启用的演示解码")
    check.add_argument("--验视频", action="store_true", help="解码爆炸与复装 MP4，需 ffprobe 和 ffmpeg")
    a = ap.parse_args()
    try:
        if a.op == "新建":
            targets = [v.strip() for v in a.爆炸动画 or []]
            if (len(set(targets)) != len(targets) or any(not v or "、" in v for v in targets)
                    or len(targets) > 1 and {"全部", "不制作"}.intersection(targets)):
                raise ValueError("每个 --爆炸动画 仅填一个配置，全部或不制作须单独使用")
            fields = dict(爆炸动画="、".join(targets) if targets else "不制作", 任务与组号=a.任务, 对象与配置=a.对象, 修订=a.版本, 交付范围=a.范围,
                          软件与环境=a.环境, 检查人=a.检查人, 检查日期=date.today().isoformat())
            source, detail = fit.files(a.记录)
            if any(p.exists() for p in (source, detail, *shell.files(a.记录), *extra.files(a.记录))):
                raise ValueError("已有同名装拆、箱体或专项附件，请保留原件并另选记录名")
            fresh(a.记录, template(fields))
            fit.write_new(source, fit.LIST, [])
            fit.write_new(shell.files(a.记录)[0], shell.LIST, [])
            fit.write_new(extra.files(a.记录)[0], extra.LIST, [])
            print("已新建", a.记录, "，52 条均待验证。按本次范围填写清单，依次运行“展开箱体”“展开装拆”“展开专项”。")
            print("爆炸动画范围", fields["爆炸动画"])
            return 0
        if a.op in ("展开装拆", "展开箱体", "展开专项", "登记附件"):
            modules, checks, tag = schema()
            meta, _, issues = parse(a.记录.read_text(encoding="utf-8-sig"), modules, checks)
            if meta.get("规范标识") != tag or blank(meta.get("爆炸动画", "")) or any("元数据重复" in s for s in issues):
                raise ValueError("请检查主表规范标识和元数据")
            if a.op == "展开专项":
                n, count, path = extra.expand(a.记录, meta)
                print(f"已生成 {path}，{n} 个对象，共 {count} 项均待验证。")
                return 0
            if a.op == "登记附件":
                n, path = extra.register(a.记录, meta, blank, a.交付根)
                print(f"已登记 {n} 份包内附件 {path}。请另行运行复核并查验实际证据。")
                return 0
            if a.op == "展开箱体":
                n, path = shell.expand(a.记录, meta)
                print(f"已生成 {path}，{n} 个对象，共 {n * len(shell.POINTS)} 项均待验证。")
                return 0
            n, path = fit.expand(a.记录, meta)
            print(f"已生成 {path}，{n} 个配置位置，{n * len(fit.POINTS)} 项均待验证。")
            return 0
        if a.压缩包:
            if not a.交付根:
                raise ValueError("核包时请用 --交付根 指定完整解压后的交付根目录")
            if a.报告 and a.报告.resolve().is_relative_to(a.交付根.resolve()):
                raise ValueError("最终核包报告另存到交付根外，避免改变解压件")
        status, report = inspect_record(a.记录, a.交付根, a.压缩包, a.验视频)
        if a.报告:
            fresh(a.报告, report)
        print(report, end="")
        return status
    except (OSError, ValueError, RuntimeError, csv.Error) as exc:
        print(f"操作未完成，请检查路径、规范或记录格式。已有文件将保留。{exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
