"""本地检索，按 PDF 文件页码调出扫描原页。检索只需 Python 3。"""
import argparse
import csv
import json
from pathlib import Path
import unicodedata

ROOT = Path(__file__).resolve().parent
INDEX = ROOT / "索引"
BOOKS = json.loads((INDEX / "书目.json").read_text(encoding="utf-8"))


def norm(s):
    return "".join(unicodedata.normalize("NFKC", s).lower().split())


def entries(body):
    if body:
        with (INDEX / "正文.js").open(encoding="utf-8") as stream:
            for row in stream:
                if row.startswith("["):
                    book, page, text = json.loads(row.rstrip().rstrip(","))
                    yield book, page, "", text
    else:
        with (INDEX / "章节.tsv").open(encoding="utf-8", newline="") as stream:
            rows = csv.reader(stream, delimiter="\t")
            next(rows)
            for book, page, parent, title in rows:
                yield book, int(page), parent, title


def search(query, book="", body=False):
    terms = [norm(w) for w in query.split()]
    if not terms:
        raise ValueError("关键词不能为空")
    found = []
    for code, page, parent, label in entries(body):
        if not code.startswith(book):
            continue
        s = norm(label)
        haystack = norm(parent) + s
        if not all(term in haystack for term in terms):
            continue
        score = sum(min(12, s.count(term)) if body else int(term in s) for term in terms)
        if body:
            start = max(0, s.index(terms[0]) - 55)
            label = label[start:start+175]
        found.append((score, code, page, parent, label))
    return sorted(found, key=lambda hit: -hit[0])


def render(book, page, output):
    """导出原页图像。书本原件不在仓库里时给出明确提示。"""
    pdf_path = ROOT / BOOKS[book]["file"]
    if not pdf_path.exists():
        raise FileNotFoundError(
            f"未找到原书文件 {pdf_path}。仓库只带索引与 OCR 文本；"
            "请自行放入合法的原书 PDF 后再导出原页。"
        )
    import pypdfium2 as pdf
    if not 1 <= page <= BOOKS[book]["pages"]:
        raise ValueError("页码超出范围")
    if output.suffix.lower() != ".png":
        raise ValueError("输出请使用 PNG 格式")
    doc = pdf.PdfDocument(pdf_path)
    try:
        p = doc[page-1]
        bitmap = p.render(scale=2050 / p.get_width())
        with output.open("xb") as f:
            bitmap.to_pil().save(f, format="PNG")
    finally:
        doc.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("query", nargs="*", help="多个关键词以空格分开，要求全部匹配")
    ap.add_argument("--book", choices=["T", "H", *BOOKS], help="限定教材 T、手册 H 或单册编号")
    ap.add_argument("--text", action="store_true", help="查 OCR 正文，默认查目录")
    ap.add_argument("--limit", type=int, default=8)
    ap.add_argument("--page", type=int, help="导出指定 PDF 页的图像，需 pypdfium2、Pillow")
    ap.add_argument("--out", type=Path, help="原页图像保存路径，不覆盖既有文件")
    args = ap.parse_args()
    if args.page is not None:
        if args.book not in BOOKS or not args.out or args.query or args.text:
            ap.error("导出原页时请指定单册 --book 编号、--page 页码及 --out 文件.png")
        render(args.book, args.page, args.out)
        print(args.out.resolve())
    else:
        if not " ".join(args.query).strip() or args.limit < 1 or args.out:
            ap.error("请输入关键词并使用正数作为结果条数")
        hits = search(" ".join(args.query), args.book or "", args.text)
        print(f"匹配 {len(hits)} {'页，OCR 文字仅供定位' if args.text else '条目录'}")
        for _, code, page, parent, title in hits[:args.limit]:
            print(f"{code}  PDF {page}  {parent}  {title}")
