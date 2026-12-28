r"""从这一题的计算结果和特征定义，在本机独立创建 SOLIDWORKS 2024 文件。

python -X utf8 rebuild_sw.py check
python -X utf8 rebuild_sw.py build --out ..\result
python -X utf8 rebuild_sw.py verify --out ..\result
"""
from __future__ import annotations
import argparse
import csv
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys

SRC = Path(__file__).resolve().parent
SPEC = json.loads((SRC / "baseline.json").read_text(encoding="utf-8-sig"))
TAG = SPEC["id"]
if not __debug__:
    raise RuntimeError("请用常规 Python 模式执行，需保留几何断言。")


def info(message):
    print(f"[{TAG}] {message}", flush=True)


def inspect_inputs():
    if TAG != "T101":
        raise ValueError(TAG)
    data = json.loads((SRC / "components.json").read_text(encoding="utf-8-sig"))
    assert len(data)==158 and all(len(x)==4 for x in data)
    assert all(n.startswith(TAG + "_") and Path(n).name == n for n in SPEC["names"])
    assert len(set(SPEC["names"])) == len(SPEC["names"])
    parts = [p for p in SPEC["names"] if p.endswith(".SLDPRT")]
    assert set(parts) == set(SPEC["parts"])
    assert len([n for n in SPEC["names"] if n.endswith(".SLDDRW")]) == 4
    assert all(v["volume"] > 0 and v["density"] > 0 for v in SPEC["parts"].values())
    for source in SRC.glob("*.py"):
        compile(source.read_text(encoding="utf-8-sig"), str(source), "exec")
    info(f"已核对输入与源码，共 {len(parts)} 种零件，目标文件 {len(SPEC['names'])} 个。")


def stage_inputs(destination):
    if os.name != "nt":
        raise RuntimeError("原生重建需 Windows、SOLIDWORKS 2024 与中文 GB 模板。检查输入可直接用 check。")
    import numpy
    import pythoncom
    import PIL
    import win32com.client
    tpl = Path(r"C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2024\templates")
    for name in ("gb_part.prtdot", "gb_assembly.asmdot", "gb_a0.drwdot", "gb_a1.drwdot", "gb_a2.drwdot"):
        if not (tpl / name).is_file():
            raise FileNotFoundError(tpl / name)
    dest = destination.resolve() / TAG
    if dest == SRC or SRC in dest.parents:
        raise ValueError("请把输出目录放在源码目录外。")
    marker = dest / "prepared.json"
    if dest.exists() and (not marker.is_file() or marker.read_bytes() != (SRC/"baseline.json").read_bytes()):
        raise RuntimeError("该位置已有其他版本，请用 --out 另选空目录。")
    dest.mkdir(parents=True, exist_ok=True)
    for item in ("pack/审查", "pack/预览", "raw", "parts", "gearcheck", "build", "logs", "ext"):
        (dest / item).mkdir(parents=True, exist_ok=True)
    for source in sorted(SRC.iterdir()):
        if source.suffix.lower() not in (".py", ".json", ".sldmat"):
            continue
        parent = dest / "build" if source.suffix.lower() == ".sldmat" else dest
        copy = parent / source.name
        if copy.exists() and copy.read_bytes() != source.read_bytes():
            raise RuntimeError(f"{source.name} 存在不同版本，请另选输出目录。")
        if not copy.exists():
            shutil.copyfile(source, copy)
    if not marker.is_file():
        shutil.copyfile(SRC/"baseline.json", marker)
    return dest


def run_step(dest, label, *cmd):
    log = dest / "logs" / (label + ".log")
    info(f"{label}　日志 {log.name}")
    with log.open("wb") as handle:
        rc = subprocess.call(
            [sys.executable, "-B", "-X", "utf8", "-u", *cmd],
            stdin=subprocess.DEVNULL, stdout=handle, stderr=subprocess.STDOUT, cwd=dest
        )
    if rc:
        print(log.read_text(encoding="utf-8", errors="replace")[-1500:])
        raise RuntimeError(f"{label} 未完成，请核对 {log}")


def rebuild(dest):
    folder = dest / "build"
    if not (folder / SPEC["reducer"]).is_file():
        run_step(dest, "01-箱内零件", "create_set.py", "parts")
        run_step(dest, "02-减速器", "create_set.py", "modules")
    if not (folder / SPEC["assembly"]).is_file():
        run_step(dest, "03-外部传动", "create_set.py", "external")
    if len(list(folder.glob("*.SLDDRW"))) != 4:
        run_step(dest, "04-投影关联", "create_set.py", "sheets")
    missing = sorted(name for name in SPEC["names"] if not (folder/name).is_file())
    if missing:
        raise RuntimeError("缺少文件　" + "、".join(missing))


def main():
    parser = argparse.ArgumentParser(description="T101 原生三维重建与核对")
    parser.add_argument("command", choices=("check", "build", "verify"))
    parser.add_argument("--out", type=Path, default=SRC.parent / "生成结果")
    ns = parser.parse_args()
    inspect_inputs()
    if ns.command == "check":
        return
    dest = stage_inputs(ns.out)
    if ns.command == "build":
        rebuild(dest)
    run_step(dest, "05-独立重开", "verify_set.py")
    info(f"模型目录 {dest / 'build'}")
    info(f"本次复核数据 {dest / '重建复验.json'}")


if __name__ == "__main__":
    main()

