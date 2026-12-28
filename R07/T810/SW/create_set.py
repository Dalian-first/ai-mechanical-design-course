"""在专用工作目录启动新的 SW 进程，按零件、子装、减速器的顺序构建。"""
from common import *
import rebuild
from trysketch import prefs
from layoutW import isA
if isA:
    from modules import buildmodules, modulepath, groups, asmname
else:
    from mate8 import buildmodules, modulepath, groups, asmname


def first_indices():
    names = set()
    for i in range(len(meta)):
        name = fn(i)
        if name not in names:
            names.add(name)
            yield i


def create_set(mode):
    with session(True) as sw, prefs(sw):
        indices = list(first_indices())
        if mode == "parts":
            for i in indices:
                if not piece(i).is_file():
                    rebuild.build(sw, i)
                if not piece(i).is_file():
                    raise RuntimeError(f"零件未生成 {fn(i)}")
            say("完成箱内零件", len(indices))
        elif mode == "modules":
            assert all(piece(i).is_file() for i in indices)
            buildmodules(sw)
            assert all(modulepath(k).exists() for k in groups)
            assert (stage / asmname).is_file()
            assert json.loads((dir/"assemblytest.json").read_text(encoding="utf-8")) == []
        else:
            raise ValueError(mode)


if __name__ == "__main__":
    create_set(sys.argv[1])
