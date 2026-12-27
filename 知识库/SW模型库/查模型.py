"""在八组复验基准或明确指定的本地文件夹中检索，不调用 SOLIDWORKS。"""
from __future__ import annotations
import argparse
import hashlib
import json
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def normalized(s):
    return unicodedata.normalize("NFKC", s).casefold()


def records(directory=None):
    """按相对路径生成稳定的查阅编号。编号不代表型号或兼容性。"""
    if directory:
        folder = directory.expanduser().resolve(strict=True)
        if not folder.is_dir():
            raise NotADirectoryError(folder)
        supported = {".sldprt", ".sldasm", ".slddrw", ".step", ".stp", ".x_t", ".x_b"}
        for part in sorted(folder.rglob("*")):
            if (part.suffix.lower() not in supported or not part.is_file()
                or part.name.startswith("~") or part.is_symlink()
                or not part.resolve().is_relative_to(folder)):
                continue
            rel = part.relative_to(folder).as_posix()
            yield dict(组号="本地", 文件=rel, 来源="本地文件名", 字节=part.stat().st_size)
        return

    paths = sorted((ROOT / "R05").glob("T[0-9][0-9][0-9]/SW/baseline.json"))
    if not paths:
        raise FileNotFoundError("未找到 R05 复验基准。可用 --来源 指定你有权访问的本地模型目录。")
    for path in paths:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        for name in sorted(data["names"]):
            item = dict(组号=data["id"], 文件=name, 来源=path.relative_to(ROOT).as_posix())
            if name in data["parts"]:
                src = data["parts"][name]
                item.update(材料=src["material"], 密度kg每立方米=src["density"],
                            体积立方毫米=src["volume"])
            item["装配引用"] = {tag: sub["files"][name] for tag,sub in data["subsets"].items()
                               if name in sub["files"]}
            yield item


def query(words, directory=None, detail=None, group=None):
    for r in records(directory):
        r["ID"] = hashlib.sha256((r["组号"] + "/" + r["文件"]).encode("utf-8")).hexdigest()[:16]
        if detail and normalized(detail) != r["ID"]:
            continue
        if group and normalized(group) != normalized(r["组号"]):
            continue
        text = normalized(" ".join((r["组号"], r["文件"], r.get("材料", ""), r["ID"])))
        if all(normalized(w) in text for w in words):
            yield r


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("关键词", nargs="*")
    parser.add_argument("--来源", type=Path, help="在本机的模型目录按名称检索")
    parser.add_argument("--详情", metavar="ID")
    parser.add_argument("--组号", help="如 T301")
    parser.add_argument("--限额", type=int, default=16)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    items = list(query(args.关键词, args.来源, args.详情, args.组号))
    shown = items[:max(0, args.限额)]
    if args.json or args.详情:
        print(json.dumps({"总数":len(items), "结果":shown},ensure_ascii=False,indent=2))
        return
    for item in shown:
        print(item["ID"], item["组号"], item["文件"], item.get("材料",""), sep="\t")
    print(f"匹配 {len(items)} 项。使用 --详情 ID 核对来源，实际兼容性须在本机实查。")


if __name__ == "__main__":
    main()

