"""从 R05 目录的独立副本复算所有题组。可选比对下载目录的 SHA256SUMS.txt。"""
from __future__ import annotations
from pathlib import Path
import argparse
import csv
import hashlib
import json
from math import isclose
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
TAGS = ("T301", "T401", "T403", "T504", "T602", "T603", "T802", "T810")


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def load(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def rerun(tag, table, tmp):
    src = ROOT / tag
    dst = tmp / tag
    shutil.copytree(src / "计算", dst)
    for script in ((dst / "一键复算.py",), (src / "SW" / "rebuild_sw.py", "check")):
        subprocess.run(
            [sys.executable, "-B", "-X", "utf8", *map(str, script)],
            cwd=dst, check=True, capture_output=False
        )
    for name in ("复算结果.json", "补充结果.json"):
        require(load(dst/name) == load(src/"计算"/name), f"{tag} {name} 与定版不同")
    spec = load(src/"SW"/"baseline.json")
    r = load(dst/"复算结果.json")
    require(tag == spec["id"], tag)
    require(set(spec["names"]) == set(Path(n).name for n in spec["names"]), tag)
    require(all(k.startswith(tag + "_") for k in spec["names"]), tag)
    require(set(spec["parts"]) == {k for k in spec["names"] if k.endswith(".SLDPRT")}, tag)
    for sub in spec["subsets"].values():
        require(set(sub["files"]) <= set(spec["names"]), tag)
    require(isclose(float(table["总传动比"]), r["it"], abs_tol=2e-7), tag + " 总传动比")
    observed = float(table["计算速度"])
    goal = float(table["目标速度"])
    err = (observed/goal - 1) * 100
    require(abs(err) <= 5 and isclose(err, float(table["偏差%"]), abs_tol=2e-6), tag + " 速度偏差")
    return len(spec["names"]), len(spec["parts"]), err


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()


def check_downloads(folder):
    entries = (folder/"SHA256SUMS.txt").read_text(encoding="utf-8-sig").splitlines()
    seen = 0
    for record in entries:
        expected, name = record.split("  ", 1)
        require(Path(name).name == name and len(expected)==64, "校验清单格式异常")
        path = folder/name
        if not path.is_file():
            continue
        require(expected == digest(path), name+" 下载内容不完整")
        if path.suffix.lower() == ".zip":
            with zipfile.ZipFile(path) as z:
                require(z.testzip() is None, name+" ZIP 校验失败")
        seen += 1
        print("已比对", name)
    require(seen, "目录内没有与公开版清单匹配的文件")
    print(f"比对了本地 {seen} 个下载文件。未下载的项目未检查。")


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--下载目录", type=Path)
    ns = args.parse_args()
    with (ROOT/"设计参数.csv").open(encoding="utf-8-sig", newline="") as f:
        table = {r["组号"]: r for r in csv.DictReader(f)}
    require(tuple(table)==TAGS, "题号错位")
    with tempfile.TemporaryDirectory(prefix="course-r05-") as td:
        rows = [rerun(tag, table[tag], Path(td)) for tag in TAGS]
    print("题组       原生目标文件    零件文件    名义速度偏差")
    for tag, (total, count, percent) in zip(TAGS, rows):
        print(f"{tag}           {total:3d}           {count:3d}          {percent:+.3f}%")
    print("已复算八组并检查重建输入。实机核对需用各组 SW 程序的 build 和 verify 命令。")
    if ns.下载目录:
        check_downloads(ns.下载目录)


if __name__ == "__main__":
    main()

