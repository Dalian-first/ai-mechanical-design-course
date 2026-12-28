"""在专用工作目录启动新的 SW 进程，按零件、子装、减速器的顺序构建。"""
from common import *
import rebuild
from trysketch import prefs
from modules import buildmodules, modulepath, groups, asmname
def first_indices():
    names = set()
    for i in range(len(meta)):
        name = fn(i)
        if name not in names:
            names.add(name)
            yield i


def finish_cover(sw):
    """定版上箱盖先加工孔系，再按两侧空间分别修圆高速端承压台。"""
    import roof, envB, verify3
    from boltdata import JOINT
    cover = piece(98)
    ref = json.loads((dir/"baseline.json").read_text(encoding="utf-8"))["parts"][cover.name]["volume"]
    doc = load(sw, cover, 1, False)
    try:
        before = rebuild.vol(doc)
        if math.isclose(before,ref,rel_tol=1.e-9,abs_tol=0.0001):
            return
        doc.ActiveView.EnableGraphicsUpdate = False
        for x0, label, rad in ((55,"右",1.5),(-65,"左",1.0)):
            edges = [(x,h,y+(-1 if y<0 else 1)*(15-h*math.tan(envB.draft/2)))
                     for x,y,h in JOINT if x==x0]
            assert edges
            assert roof.fillet(doc, "高速端承压台外沿"+label, rad, edges, critical=True)
        doc.ActiveView.EnableGraphicsUpdate = True
        assert doc.ForceRebuild3(False)
        result = verify3.survey(doc,98)
        actual = rebuild.vol(doc)
        assert not result["errors"] and set(result["sketch"].values())=={3} and result["bodies"]==1
        assert actual<before and math.isclose(actual,ref,rel_tol=1.e-9,abs_tol=0.0001),(before,actual,ref)
        doc.ClearSelection2(True)
        view(doc,7)
        ee=iv();ww=iv()
        assert doc.Save3(1,ee,ww) and not ee.value
        say("上箱盖两处承压台修圆后体积 mm³",actual)
        target=dir/"gearcheck"/"g98-final.step"
        if not target.exists():
            save(doc,target)
    finally:
        close(sw,doc)


def create_set(mode):
    with session(True) as sw, prefs(sw):
        indices = list(first_indices())
        if mode == "parts":
            for i in indices:
                if not piece(i).is_file():
                    rebuild.build(sw, i)
                if not piece(i).is_file():
                    raise RuntimeError(f"零件未生成 {fn(i)}")
            finish_cover(sw)
            say("完成箱内零件", len(indices))
        elif mode == "modules":
            assert all(piece(i).is_file() for i in indices)
            buildmodules(sw)
            assert all(modulepath(k).exists() for k in groups)
            assert (stage / asmname).is_file()
            assert json.loads((dir/"assemblytest.json").read_text(encoding="utf-8")) == []
        else:
            raise ValueError(mode)


def outside():
    import extension
    import system
    with session(True) as sw, prefs(sw):
        for i in range(len(extension.PATH)):
            if not extension.fil(i).is_file():
                extension.create_ext(sw,i)
            assert extension.fil(i).is_file()
        system.positions(sw)
        assert (stage/system.assy.name).is_file()

def project():
    from bld import bld, model
    with session(False) as sw:
        for j in range(1,5):
            if not model(j).with_suffix(".SLDDRW").exists():
                bld(sw,j,"links")

if __name__ == "__main__":
    if sys.argv[1] == "external":
        outside()
    elif sys.argv[1] == "sheets":
        project()
    else:
        create_set(sys.argv[1])
