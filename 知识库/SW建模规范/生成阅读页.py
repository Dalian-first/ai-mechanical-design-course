"""将本目录 SW 规范转换为自包含阅读页，印刷时保留空白核对栏。"""
from html import escape
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
MODULE = re.compile(r"^##\s+(SW\d{2})\s+(.+)$")
CHECK = re.compile(r"^-\s+\*\*((SW\d{2})\.\d+)\s+(.+?)\*\*\s*(.*)$")
TICK = chr(96)
INLINE = re.compile(
    rf"{TICK}([^{TICK}]+){TICK}|\*\*(.+?)\*\*|\[([^\]]+)\]\(([^()]+(?:\([^()]*\)[^()]*)*)\)"
)


def inline(line):
    """转换文档约定的行内语法，原始 HTML 仅作为文字显示。"""
    items = []
    cursor = 0
    for match in INLINE.finditer(line):
        items.append(escape(line[cursor:match.start()]))
        code, bold, text, url = match.groups()
        if code:
            items.append(f"<code>{escape(code)}</code>")
        elif bold:
            items.append(f"<strong>{inline(bold)}</strong>")
        elif re.match(r"(?i)^(?:https?://|[.]{1,2}/|#|[^:/\\\s]+(?:/|$))", url):
            items.append(f'<a href="{escape(url)}">{escape(text)}</a>')
        else:
            items.append(escape(text))
        cursor = match.end()
    return "".join(items) + escape(line[cursor:])


def read_sections(markdown):
    title = ""
    groups = []
    modules = {}
    checks = set()
    for raw in markdown.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("# "):
            if title:
                raise ValueError("请只保留一个主标题")
            title = line[2:].strip()
            continue
        if line.startswith("## "):
            head = MODULE.match(line)
            if head:
                key, name = head.groups()
                if key in modules:
                    raise ValueError(f"模块编号重复 {key}")
                modules[key] = name
            else:
                key, name = "", line[3:].strip()
            groups.append((key, name, []))
            continue
        if not groups:
            groups.append(("", "", []))
        key, _, body = groups[-1]
        check = CHECK.match(line)
        if check:
            ident, prefix, label, detail = check.groups()
            if prefix != key or ident in checks:
                raise ValueError(f"核对项编号重复或归属有误 {ident}")
            checks.add(ident)
            body.append(
                f'<li class="check" id="{ident}"><span class="box" aria-hidden="true"></span>'
                f'<strong><span class="id">{ident}</span>{inline(label)}</strong> '
                f'{inline(detail)}</li>'
            )
        elif re.match(r"^-\s+\*\*SW\d+\.", line):
            raise ValueError(f"核对项格式有误 {line[:30]}")
        elif line.startswith("- "):
            body.append(f"<li>{inline(line[2:])}</li>")
        elif line.startswith("### "):
            body.append(f"<h3>{inline(line[4:])}</h3>")
        else:
            body.append(f"<p>{inline(line)}</p>")
    if not title or list(modules) != [f"SW{n:02}" for n in range(1, 14)]:
        raise ValueError("请检查主标题与 SW01～SW13 的编号和顺序")
    if set(modules) != {code.partition(".")[0] for code in checks}:
        raise ValueError("每个模块均应有可核对的子项")
    return title, groups, modules, len(checks)


def section(key, name, body):
    pieces = [f'<section id="{key}">' if key else '<section class="notes">']
    if key:
        pieces.append(f'<h2><span>{key}</span>{inline(name)}<a href="#index">目录 ↑</a></h2>')
    elif name:
        pieces.append(f'<h2>{inline(name)}</h2>')
    if key == "SW06":
        text = (HERE / "箱体结构与铸造审查.md").read_text(encoding="utf-8-sig")
        points = [inline(line[2:]) for line in text.splitlines() if re.match(r"^- [*][*]H[0-9]{2} ", line)]
        if len(points) != 16:
            raise ValueError("箱体检查点数量异常")
        body = body + ["<h3>逐件核对 · 每件 16 项</h3>"] + ['<li class="subcheck"><span class="box"></span>'+p+'</li>' for p in points]
    in_list = False
    for item in body:
        if item.startswith("<li") != in_list:
            in_list = not in_list
            pieces.append("<ul>" if in_list else "</ul>")
        pieces.append(item)
    if in_list:
        pieces.append("</ul>")
    return "\n".join(pieces) + "\n</section>"


STYLE = """
*{box-sizing:border-box}
:root{--ink:#142f3d;--teal:#00665c;--line:#d7e2e5;--slate:#506674}
body{margin:0;color:var(--ink);background:#f3f6f7;font:16px/1.82 "Microsoft YaHei UI","PingFang SC",sans-serif}
a{color:var(--teal);text-underline-offset:4px;text-decoration-thickness:1px}
a:focus-visible{outline:3px solid #d79422;outline-offset:3px}
a:hover{color:#187d71}
.wrap{max-width:1210px;margin:auto;padding-inline:28px}
header{background:#122e3b;color:white;padding:20px 0 25px}
.top,.top nav,.brand,.sub{display:flex;gap:8px 20px;align-items:center;flex-wrap:wrap}
.top{justify-content:space-between}.brand{font-weight:700;gap:10px;letter-spacing:1px}
.brand span,.sub{color:#92d6c9}.sub{font-size:14px;gap:5px 14px}
.top a{font-size:14px;color:#dcf1ed;text-decoration:none}
.top a:hover{color:white;text-decoration:underline}
h1,h2,h3,p,ul{margin:0}h1{font-size:clamp(23px,3vw,31px);line-height:1.4;margin:21px 0 9px}
.layout{display:grid;grid-template-columns:230px minmax(0,1fr);align-items:start;gap:24px;padding-block:24px}
aside,section{background:white;border:1px solid var(--line);border-radius:10px}
aside{position:sticky;top:16px;max-height:calc(100vh - 32px);overflow:auto;padding:15px}
aside h2{font-size:15px;margin:2px 8px 10px}
#index nav{display:grid}
#index a{font-size:14px;color:#234451;display:flex;gap:11px;align-items:baseline;text-decoration:none;padding:6px 8px;border-radius:5px}
#index a:hover,#index a:focus-visible{background:#eaf6f3}
#index b,.id{font:600 14px/1.5 Consolas,monospace;color:var(--teal);white-space:nowrap}
section{margin-bottom:16px;padding:22px 26px;scroll-margin:16px;overflow-wrap:anywhere}
section:target{border-color:#1b8c7c;box-shadow:0 0 0 1px #1b8c7c}
section h2{display:flex;align-items:center;gap:14px;font-size:21px;line-height:1.5;padding-bottom:12px;border-bottom:1px solid var(--line)}
section h2 span{font:600 16px/1.5 Consolas,monospace;color:var(--teal);background:#e2f4ee;padding:3px 8px;border-radius:5px}
section h2 a{margin-left:auto;font-size:13px;font-weight:400;color:var(--slate);white-space:nowrap}
section.notes{background:#fbfdfd}section.notes h2{font-size:18px}
section h3{font-size:17px;margin-top:14px}
section p,ul{margin-top:11px}section p:first-child,ul:first-child{margin-top:0}
ul{padding:0}li{margin-left:1.4em}li+li{margin-top:8px}
li.check,li.subcheck,li.specialcheck{list-style:none;position:relative;margin:0;padding:12px 0 12px 29px;scroll-margin:20px}
.check+.check,.subcheck+.subcheck,.specialcheck+.specialcheck{border-top:1px dashed var(--line)}.check:last-child{padding-bottom:0}
.id{display:inline-block;margin-right:12px}
.box{position:absolute;left:0;top:1.15em;border:1.5px solid #51817a;width:16px;height:16px;border-radius:3px}
code{background:#eaf2f3;border-radius:4px;color:#1e505b;padding:.06em .32em;font: .92em/1.5 Consolas,"Microsoft YaHei",monospace;white-space:pre-wrap}
.paper{display:none}footer{padding:8px 0 18px;text-align:center}
@media(max-width:850px){
 .wrap{padding-inline:16px}.layout{display:block;padding-block:16px}
 aside{position:static;max-height:none;margin-bottom:16px;padding:10px}
 #index nav{grid-template-columns:repeat(auto-fit,minmax(min(100%,170px),1fr))}
 #index a{padding:5px;gap:7px;font-size:13px}#index b{font-size:13px}
 section{padding:17px}section h2{font-size:19px;gap:9px}
 .top nav{gap:7px 14px}.top a{font-size:13px}header{padding:15px 0 18px}
}
@media(max-width:480px){
 .wrap{padding-inline:10px}.layout{padding-top:10px}
 body{font-size:15px}section{padding:14px}section h2{font-size:17px}
 .box{width:14px;height:14px}li.check,li.subcheck,li.specialcheck{padding-left:23px}
 #index nav{grid-template-columns:repeat(2,minmax(0,1fr))}
 #index a{padding:5px 3px;line-height:1.55}
}
@page{size:A4;margin:15mm 16mm}
@media print{
 *,*:before,*:after{color:black!important;background:transparent!important;box-shadow:none!important}
 body{font-size:10.5pt;line-height:1.55}.wrap,header,.layout,section{display:block;padding:0;margin:0;max-width:none;border:0}
 aside,.top,.sub,section h2 a,footer{display:none}
 h1{font-size:16pt;margin:0 0 3mm}.paper{display:block;font-size:10pt;margin:0 0 3mm}
 .paper div{display:flex;gap:3mm;margin-bottom:3mm}
 .paper i{flex:1;border-bottom:1px solid #555}
 h1,h2,h3{break-after:avoid}section h2,section.notes h2{display:block;font-size:12pt;padding:0 0 1mm;margin-top:4mm;border-color:#444}
 section h2 span,.id{padding:0;margin-right:3mm;font-size:10.5pt}section p,ul{margin-top:1.5mm}
 li,section p{break-inside:avoid}li+li{margin-top:1mm}li.check,li.subcheck,li.specialcheck{padding:1.7mm 0 1.7mm 6mm}
 .box{width:3.5mm;height:3.5mm;top:2.8mm;border:1px solid black;border-radius:0}
 .check+.check,.subcheck+.subcheck,.specialcheck+.specialcheck{border:0}a{text-decoration:none}code{padding:0}
}
"""


def special_section():
    lines = (HERE / "模具分块、脱模仿真与爆炸动画.md").read_text(encoding="utf-8-sig").splitlines()
    body = ['<section id="special"><h2>模具分块、脱模仿真与可选动画<a href="#index">目录 ↑</a></h2>',
            '<p><a href="专项清单模板.csv">专项清单</a>　<a href="专项明细模板.csv">专项明细</a>　'
            '<a href="记录工具.md">建表与核包</a>　<a href="案例-C1分块脱模与爆炸复装.md">C1 实例</a></p>']
    found = []
    opened = False
    for line in lines:
        if not line or line.startswith(("# ", "机械设计师 ·")):
            continue
        entry = line.startswith("- ")
        if entry != opened:
            body.append("<ul>" if entry else "</ul>")
            opened = entry
        m = re.fullmatch(r"- \*\*([MTE]\d\d) (.+?)\*\* (.+)",line)
        if m:
            code, title, note = m.groups()
            found.append(code)
            body.append(f'<li class="specialcheck" id="{code}"><span class="box" aria-hidden="true"></span>'
                        f'<strong><span class="id">{code}</span>{inline(title)}</strong> {inline(note)}</li>')
        elif entry:
            body.append(f"<li>{inline(line[2:])}</li>")
        elif line.startswith("## "):
            body.append(f"<h3>{inline(line[3:])}</h3>")
        else:
            body.append(f"<p>{inline(line)}</p>")
    if found != [f"{g}{i:02}" for g, n in (("M",6),("T",5),("E",6)) for i in range(1,n+1)]:
        raise ValueError("专项检查点编号不全或顺序不符")
    if opened:
        body.append("</ul>")
    return "\n".join(body + ["</section>"])


def render(markdown):
    title, groups, modules, count = read_sections(markdown)
    toc = "\n".join(f'<a href="#{key}"><b>{key}</b>{escape(name)}</a>' for key, name in modules.items())
    toc += '<a href="#special"><b>专项</b>分块、脱模与可选动画</a>'
    article = "\n".join(section(*group) for group in groups) + "\n" + special_section()
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>{escape(title)} · 机械设计师</title>
<style>{STYLE}</style>
</head>
<body id="top">
<header><div class="wrap">
<div class="top">
<div class="brand">
<svg width="25" height="25" viewBox="0 0 32 32" fill="none" stroke="#7bd7c8" stroke-width="2" aria-hidden="true">
<path d="M16 2 29 9V23L16 30 3 23V9ZM3 9 16 16 29 9M16 16V30M9.5 5.5 22.5 12.5V20"/></svg>
机械设计师 <span>/ 本地知识库</span></div>
<nav aria-label="相关材料"><a href="检查表模板.md">检查表模板</a><a href="../SW模型库/README.md">查 SW 模型</a><a href="../检索.html">查教材与手册</a></nav></div>
<h1>{escape(title)}</h1>
<div class="sub"><span>13 个模块 · {count} 条主项 · 11 条工艺明细 · 6 条动画明细仅按需启用</span><span>按 Ctrl+P 打印空白核对清单，检查结果另填记录。</span></div>
<div class="paper"><div>任务与对象<i></i>配置与版本<i></i>检查人与日期<i></i></div>
方框仅标记已核对的项目。各项结论、证据和未完成原因请另填检查记录。</div>
</div></header>
<div class="wrap layout">
<aside id="index"><h2>按模块查阅</h2><nav aria-label="规范目录">{toc}</nav></aside>
<main>{article}<footer><a href="#top">返回页首 ↑</a></footer></main>
</div></body></html>
"""


if __name__ == "__main__":
    source = (HERE / "README.md").read_text(encoding="utf-8-sig")
    page = HERE / "规范与检查表.html"
    page.write_text(render(source), encoding="utf-8", newline="\n")
    print(page)
