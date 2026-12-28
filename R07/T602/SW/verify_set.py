"""本机重建复核。与随包基准比对全部零件、两套装配和四张关联图。"""
from collections import Counter
from common import *
from finish import inter
from verify3 import feature_status, survey
from verifydraw import inspect
import math
import gc
import time

spec = json.loads((dir/"baseline.json").read_text(encoding="utf-8"))
result = {"id": spec["id"], "零件": {}, "装配": {}, "关联图": {}}


def parts(sw):
    for name, ref in spec["parts"].items():
        doc = load(sw, stage/name, 1, True)
        try:
            assert doc.ForceRebuild3(False), name
            x = survey(doc, 0)
            sketches = feature_status(doc)
            assert x["bodies"] == 1 and not x["errors"], (name, x["errors"])
            assert all(j["status"] == 3 and not j["over"] and not j["dangling"] for j in sketches.values()), name
            assert x["material"] == ref["material"], (name,x["material"],ref["material"])
            assert math.isclose(x["density"], ref["density"], abs_tol=0.001), name
            assert math.isclose(x["volume"], ref["volume"], abs_tol=0.001, rel_tol=0.000002), (name,x["volume"],ref["volume"])
            result["零件"][name] = dict(体积立方毫米=x["volume"], 质量千克=x["mass"], 草图数=len(sketches))
            say(name, round(x["volume"], 4), len(sketches))
        finally:
            close(sw, doc)


def check_assembly(sw, name, ref):
    doc = load(sw, stage/name, 2, True)
    try:
        assy = assydoc(doc)
        assy._FlagAsMethod("GetComponents", "ResolveAllLightWeightComponents")
        assy.ResolveAllLightWeightComponents(False)
        assert doc.ForceRebuild3(False), name
        used = Counter()
        for item in assy.GetComponents(False):
            path = Path(prop(item, "GetPathName"))
            assert path.parent.resolve() == stage.resolve() and path.is_file(), str(path)
            assert prop(item, "GetModelDoc2"), path.name
            used[path.name] += 1
        assert used == Counter(ref["files"]), (name,used-Counter(ref["files"]),Counter(ref["files"])-used)
        mass = prop(doc.Extension, "CreateMassProperty").Mass
        assert math.isclose(mass, ref["mass"], abs_tol=1e-5, rel_tol=2e-6), (name,mass,ref["mass"])
        hits = inter(assy)
        assert not hits, (name,hits)
        result["装配"][name] = dict(质量千克=mass, 引用数=sum(used.values()), 初始相交项=len(hits))
    finally:
        close(sw, doc)


def sheets(sw):
    for number, ref in spec["sheets"].items():
        doc = inspect(sw, int(number), stage)
        assert doc["ok"] and doc["model_ok"]
        assert doc["file"] == ref["file"]
        obs = doc["views"]
        assert len(obs) == len(ref["dimensions"])
        for v, target in zip(obs, ref["dimensions"]):
            actual = sorted(e["value_mm"] for e in v["dimensions"])
            assert len(actual) == len(target) and all(abs(a-b) < 0.0001 for a,b in zip(actual,target)), (number,actual,target)
            if v.get("actual"):
                assert Path(v["actual"]).resolve().parent == stage.resolve()
        result["关联图"][doc["file"]] = dict(
            模型视图数=len(obs)-1,
            读数合计=sum(len(v["dimensions"]) for v in obs),
            分视图读数毫米=[sorted(e["value_mm"] for e in v["dimensions"]) for v in obs[1:]],
        )


def isolated(label, inspect_group, *args):
    # 两套装配共享子装配文件。先关闭一个进程，再从磁盘解析另一个入口。
    say("独立检查", label)
    with session(True) as sw:
        pid = prop(sw, "GetProcessID")
        rev = prop(sw, "RevisionNumber")
        inspect_group(sw, *args)
        assert prop(sw, "GetDocumentCount") == 0, label
    del sw
    gc.collect()
    end = time.monotonic() + 30
    while pid in win32process.EnumProcesses() and time.monotonic() < end:
        time.sleep(0.25)
    if pid in win32process.EnumProcesses():
        raise RuntimeError(f"专用实例尚未正常退出，请检查 {label}。")
    result.setdefault("分进程核对", {})[label] = rev


if __name__ == "__main__":
    assert {p.name for p in stage.iterdir() if p.suffix.upper() in (".SLDASM",".SLDPRT",".SLDDRW") and not p.name.startswith("~")} == set(spec["names"])
    isolated("零件", parts)
    for name, ref in spec["subsets"].items():
        isolated(name, check_assembly, name, ref)
    isolated("关联图", sheets)
    (dir/"重建复验.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
