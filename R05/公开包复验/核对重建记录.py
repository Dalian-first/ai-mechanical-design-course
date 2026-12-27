"""核对随 R05 发布的原生模型复验记录。也可读取用户自己的 SW 重建结果。"""
from __future__ import annotations

from argparse import ArgumentParser
from hashlib import sha256
from json import loads
from math import isclose, isfinite
from pathlib import Path

DIR = Path(__file__).resolve().parent
CASES = ("T301", "T401", "T403", "T504", "T602", "T603", "T802", "T810")


def require(ok, *context):
    if not ok:
        raise ValueError("核对未通过　" + "　".join(map(str, context)))


def load(path):
    return loads(path.read_text(encoding="utf-8-sig"))


def source_code(path):
    """按文件名顺序核算。仅文本换行归一化，保留材料库二进制。"""
    h = sha256()
    for file in sorted(path.iterdir(), key=lambda f: f.name):
        if file.suffix.lower() not in (".json", ".py", ".sldmat", ".txt"):
            continue
        data = file.read_bytes()
        if file.suffix.lower() != ".sldmat":
            data = data.replace(b"\r\n", b"\n")
        h.update(file.name.encode("utf-8") + b"\0" + sha256(data).digest())
    return h.hexdigest()


def inspect_one(tag, report, base):
    require(tag == report["id"] == base["id"], tag, "记录编号")
    specs = base["parts"]
    obs = report["零件"]
    sets = report["装配"]
    sheets = report["关联图"]
    require(set(obs) == set(specs), tag, "零件清单")
    require(set(sets) == {base["assembly"], base["reducer"]} == set(base["subsets"]), tag, "总装清单")
    require(len(sheets) == 4 and set(sheets) == {s["file"] for s in base["sheets"].values()}, tag, "工程图清单")
    runs = report["分进程核对"]
    require(set(runs) == {"零件", base["assembly"], base["reducer"], "关联图"}, tag, "独立进程")
    require(all(runs.values()), tag, "软件版本")
    names = base["names"]
    require(len(names) == len(set(names)) and all(n.startswith(tag + "_") for n in names), tag, "组号")
    require(set(obs) == {n for n in names if n.endswith(".SLDPRT")}, tag, "目标零件")
    require(set(sheets) == {n for n in names if n.endswith(".SLDDRW")}, tag, "目标工程图")
    asm_names = [n for n in names if n.endswith(".SLDASM")]
    require(len(asm_names) + len(sheets) + len(obs) == len(names), tag, "文件类型")
    d_volume = 0
    sketches = 0
    for name, ref in specs.items():
        rec = obs[name]
        vol = rec["体积立方毫米"]
        kg = rec["质量千克"]
        require(isfinite(vol) and isfinite(kg) and vol > 0 and kg > 0, name, "物性")
        require(isclose(vol, ref["volume"], abs_tol=0.001, rel_tol=2e-6), name, "体积")
        require(isclose(kg, vol * ref["density"] * 1e-9, abs_tol=1e-7, rel_tol=2e-6), name, "密度与质量")
        count = rec["草图数"]
        require(isinstance(count, int) and count >= 0, name, "草图数")
        sketches += count
        d_volume = max(d_volume, abs(vol - ref["volume"]))
    refs = 0
    d_mass = 0
    for name, ref in base["subsets"].items():
        rec = sets[name]
        require(set(ref["files"]) <= set(names), name, "引用越界")
        require(sum(ref["files"].values()) == rec["引用数"], name, "引用数")
        require(rec["初始相交项"] == 0, name, "初始位置干涉")
        require(isclose(rec["质量千克"], ref["mass"], abs_tol=1e-5, rel_tol=2e-6), name, "质量")
        refs += rec["引用数"]
        d_mass = max(d_mass, abs(rec["质量千克"] - ref["mass"]))
    n_views = 0
    n_dims = 0
    for ref in base["sheets"].values():
        name = ref["file"]
        rec = sheets[name]
        dims = ref["dimensions"]
        require(rec["模型视图数"] == len(dims) - 1, name, "关联视图数")
        require(rec["读数合计"] == sum(map(len, dims)), name, "关联读数合计")
        readings = rec["分视图读数毫米"]
        require(len(readings) == len(dims)-1, name, "读数视图数")
        for expected, values in zip(dims[1:], readings):
            require(len(values) == len(expected) and all(abs(a-b)<0.0001 for a,b in zip(values, expected)), name, "分视图尺寸")
        n_views += rec["模型视图数"]
        n_dims += rec["读数合计"]
    return dict(count=len(names), parts=len(obs), sketches=sketches, assemblies=len(asm_names),
                sheets=len(sheets), views=n_views, dimensions=n_dims, references=refs,
                volume_delta=d_volume, mass_delta=d_mass)


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--目录", type=Path, help="如 D:/course，其中按 T301 等组号存放重建结果。省略则检查发布记录。")
    cli.add_argument("--组号", nargs="+", choices=CASES, default=CASES)
    args = cli.parse_args()
    total = 0
    stamps = load(DIR / "重建输入摘要.json")
    for tag in dict.fromkeys(args.组号):
        src = DIR.parent / tag / "SW"
        info = stamps[tag]
        require(source_code(src) == info["源码及输入"], tag, "SW 程序、材料或参数有变化")
        if args.目录 is None:
            file = DIR / (tag + "-重建复验.json")
            require(sha256(file.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == info["复验结果"], tag, "记录摘要")
        else:
            file = args.目录 / tag / "重建复验.json"
        data = inspect_one(tag, load(file), load(src / "baseline.json"))
        print(f"{tag}　{data['parts']} 零件　{data['assemblies']} 装配　{data['sheets']} 关联图　{data['dimensions']} 个尺寸读数")
        total += data["count"]
    print(f"记录核对通过，覆盖 {total} 个目标文件。直接核验原生几何请运行相应组的 rebuild_sw.py verify。")


if __name__ == "__main__":
    main()
