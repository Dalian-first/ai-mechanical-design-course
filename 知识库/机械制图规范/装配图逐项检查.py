"""机械设计师装配图检查记录。仅校验记录完整性与净距，不判定画法。"""
import argparse,csv,math
from pathlib import Path
from collections import Counter

headers="图号 修订 配置 编号 对象 核对内容 结果 检查位置及证据说明 证据文件 PDF净距mm CAD试打净距mm".split()
criteria={
"V01":"组号、源模型、版本和传动边界",
"V02":"工作位置、方向比较、删图检验和剖切分工",
"V03":"图幅、同一主比例、版面间距和表格",
"V04":"长对正高平齐宽相等、箭头、剖名和伸出方向",
"G01":"齿轮副身份、模数、齿数、齿宽及节圆或节锥关系",
"G02":"对应投影的齿顶、遮挡、节线、齿根止剖及轮体",
"G03":"本轮型特有几何、轴向重合范围、大小端或非啮合区",
"G04":"设计顶隙与纸面净距分离，记录夸大范围及不变参数",
"G05":"交付 PDF 及 CAD 布局试打的齿顶与对轮齿根最小净白缝",
"L01":"原位局部剖的部位、保留外形、剖切目的和深度",
"L02":"波浪线止点、空腔、后方可见边、剖面范围和规定不剖",
"S01":"轴向定位、支承、键、轴肩、外伸、间隙与纵剖",
"P01":"公差、配合、安装外形、参数、件号指引和明细一致性",
"P02":"CAD 复开、彩色分层、实测值、原生填充及黑白图面",
"P03":"图号、配置、修订、交付内容和范围声明"}
objects={"G":"齿轮副","L":"局部剖","S":"轴"}
def rows(drawing,revision,gears=(),shafts=(),cuts=(),config="默认"):
    scope={"G":gears,"S":shafts,"L":cuts}
    for group,part in scope.items():
        if len(part)!=len(set(part)) or any(not x.strip() for x in part):
            raise ValueError(objects[group]+"对象重复或为空，请用位置区分")
    if not all(x.strip() for x in (drawing,revision,config)):
        raise ValueError("图号、版本、配置不可为空")
    records=[]
    for code,rule in criteria.items():
        group=code[0]
        for loc in scope.get(group,["全图"]) or ["无"+objects[group]]:
            records.append([drawing,revision,config,code,loc,rule,"待验证","","","",""])
    return records
def output(file,records):
    file=Path(file)
    file.parent.mkdir(parents=True,exist_ok=True)
    with file.open("x",encoding="utf-8-sig",newline="") as fw:
        w=csv.writer(fw)
        w.writerow(headers)
        w.writerows(records)
def check(file,expected):
    file=Path(file)
    with file.open(encoding="utf-8-sig",newline="") as fr:
        r=csv.reader(fr)
        if next(r,None)!=headers:return ["表头错误"]
        got=list(r)
    problems=[]
    def keys(items):return Counter(tuple(row[:6]) for row in items)
    for k in keys(expected)-keys(got):problems.append("漏项或变更 "+" ".join(k[:5]))
    for k in keys(got)-keys(expected):problems.append("多余、重复或错版 "+" ".join(k[:5]))
    for i,row in enumerate(got,2):
        if len(row)!=len(headers):
            problems.append(f"第{i}行列数不符")
            continue
        _,_,_,code,obj,_,state,desc,paths,*gaps=(x.strip() for x in row)
        def err(s):problems.append(f"第{i}行 {code} {obj} {s}")
        absent=code[:1] in objects and obj=="无"+objects[code[0]]
        if absent:
            if state!="不适用":err("未列对象须说明不适用原因")
        elif state!="通过":
            err(state or "未填写结果")
        if not desc or desc in {"已查","通过","无","-","待验证","同上"}:err("缺少实查说明或范围理由")
        if not paths and not absent:err("缺少证据文件")
        if paths:
            for q in paths.split("|"):
                p=(file.parent/q.strip())
                if not p.is_file() or p.resolve()==file.resolve() or not p.stat().st_size:err("证据无效 "+q)
        if code=="G05" and not absent:
            for fmt,s in zip(["PDF","CAD"],gaps):
                try:v=float(s)
                except ValueError:v=math.nan
                if not math.isfinite(v) or v<0.70:err(fmt+" 有效净距缺失或不足 0.70 mm")
    return problems
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("操作",choices=["新建","复核"])
    p.add_argument("文件",type=Path)
    p.add_argument("--图号",required=True)
    p.add_argument("--版本",required=True)
    p.add_argument("--配置",default="默认")
    for k in objects.values():p.add_argument("--"+k,nargs="+",default=[])
    a=p.parse_args()
    rec=rows(a.图号,a.版本,a.齿轮副,a.轴,a.局部剖,a.配置)
    if a.操作=="新建":
        if a.文件.exists():p.error("该记录已存在，请用本次新图号或修订命名")
        output(a.文件,rec)
        print("已创建",len(rec),"项待验证记录",a.文件)
    else:
        failures=check(a.文件,rec)
        if failures:
            print(*failures,sep="\n")
            return 1
        print(a.图号,a.版本,len(rec),"项记录完整。程序未判断图面，请另作实图复核。")
    return 0
if __name__=="__main__":raise SystemExit(main())

