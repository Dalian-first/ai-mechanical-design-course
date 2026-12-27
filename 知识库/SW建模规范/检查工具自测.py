"""仅测试检查记录的逻辑。所有输入均为临时合成文本，不涉及任何真实课设结论。"""
import csv
import re
import sys
import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
from subprocess import run
import 逐项检查 as sw
import 箱体明细 as shell
import 装拆明细 as fit
import 专项明细 as extra
import 交付核验 as delivery
import zipfile
from 生成阅读页 import render


PARTS = "总装配置 实例路径 文件 零件配置 装拆单元 清单来源".split()
DETAILS = ["任务与组号", "对象与配置", "修订", *PARTS, "检查点", "状态", "实查结果", "证据文件", "整改与复验"]


def write_csv(path, headers, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        return reader.fieldnames, list(reader)


class CheckTests(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.work = Path(scratch.name)
        self.form = self.work / "合成测试.md"
        self.proof = self.work / "测试附件.txt"
        self.proof.write_text("仅作返回码测试，非实测数据", encoding="utf8")
        self.fields = dict(爆炸动画="全部", 任务与组号="仅测试", 对象与配置="合成数据", 修订="test01",
                           交付范围="模拟记录结构", 软件与环境="无SW的逻辑测试",
                           SW实机="已操作", 检查人="自测脚本", 检查日期="2000-01-01")
        self.raw = sw.template(self.fields)
        suffix = "| 通过 | 模拟的字段值，测试用 | 测试附件.txt#合成测试 |  |"
        self.good = self.raw.replace("| 待验证 |  |  |  |", suffix)
        self.row = next(r for r in self.good.splitlines() if r.startswith("| SW10.2 "))
        self.start = self.row.split("| 通过 |")[0]
        self.fit_row = next(r for r in self.good.splitlines() if r.startswith("| SW11.4 "))
        self.parts_path = self.work / "合成测试-装拆清单.csv"
        self.detail_path = self.work / "合成测试-逐件装拆.csv"
        (self.work / "合成清单来源.txt").write_text("模拟不同孔位及配置", encoding="utf8")
        # 同一文件在不同位置和配置出现时，必须逐个计入。
        self.parts = [
            dict(总装配置=config, 实例路径=f"箱盖-1/螺钉-{i}", 文件="螺钉.SLDPRT",
                 零件配置="M6x16", 装拆单元=f"螺钉-{i}", 清单来源=f"合成清单来源.txt#{config}-{i}")
            for config, i in [("默认", 1), ("默认", 2), ("备选", 1)]
        ]
        for cfg, name in [("默认", "上箱盖"), ("备选", "下箱座")]:
            self.parts.append(dict(总装配置=cfg, 实例路径=name+"-1", 文件=name+".SLDPRT", 零件配置="默认",
                                   装拆单元=name, 清单来源="合成清单来源.txt"))
        write_csv(self.parts_path, PARTS, self.parts)
        fit.expand(self.form, self.fields)
        headers, self.details = read_csv(self.detail_path)
        self.assertEqual(headers, DETAILS)
        self.assertEqual(len(self.details), 8 * len(self.parts))
        for row in self.details:
            self.assertEqual(row["状态"], "待验证")
            row.update(状态="通过", 实查结果=f"测试值 {row['总装配置']}/{row['实例路径']}/{row['检查点']}",
                       证据文件=f"测试附件.txt#{row['检查点']}", 整改与复验="")
        write_csv(self.detail_path, DETAILS, self.details)

        src,dst = shell.files(self.form)
        self.cast_path = dst
        self.cast = [dict(总装配置=cfg,文件=k+".SLDPRT",零件配置="默认",工艺="铸造",部位与范围依据="模拟两半",清单来源="测试附件.txt") for cfg,k in [("默认","上箱盖"),("备选","下箱座")]]
        write_csv(src,shell.LIST,self.cast)
        shell.expand(self.form, self.fields)
        hdr, self.castrows = read_csv(dst)
        self.assertEqual(hdr, list(shell.DETAIL))
        self.assertEqual(len(self.castrows),32)
        for row in self.castrows:
            self.assertEqual(row["状态"], "待验证")
            row.update(状态="通过",部位与判据="合成测试部位",实测结果或理由="合成测试值",证据文件="测试附件.txt")
        write_csv(dst,shell.DETAIL,self.castrows)

        self.scope, self.spec, self.stamp = extra.files(self.form)
        self.anim = [dict(总装配置=c, 类别="装配爆炸", 文件="示意.SLDASM", 对象配置=c,
                          范围与依据="模拟装配范围", 清单来源="合成清单来源.txt") for c in ("默认","备选")]
        # 仅合成测试文件头，真正的媒体解码另由独立测试覆盖。
        sample = {"毛坯.step": b"ISO-10303-21;\nmock 1\nEND-ISO-10303-21;",
                  "主体.step": b"ISO-10303-21;\nmock 2\nEND-ISO-10303-21;",
                  "组合.step": b"ISO-10303-21;\nmock 3\nEND-ISO-10303-21;",
                  "示意.SLDASM": b"dummy-assembly", "测量.csv": b"test\n1",
                  "预览.png": b"\x89PNG\r\n\x1a\nmock", "报告.pdf": b"%PDF-mock", "入口.html": b"<html></html>",
                  "演示.mp4": b"0000ftyp" + b"test"*8}
        for f,b in sample.items():
            (self.work/f).write_bytes(b)
        self.make_extra(self.anim)
        self.final_row = next(r for r in self.good.splitlines() if r.startswith("| SW13.4 "))

    def make_extra(self, subjects):
        for p in (self.spec, self.stamp):
            p.unlink(missing_ok=True)
        write_csv(self.scope, extra.LIST, subjects)
        extra.expand(self.form, self.fields)
        hdr, self.more = read_csv(self.spec)
        self.assertEqual(hdr, list(extra.DETAIL))
        for row in self.more:
            self.assertEqual(row["状态"], "待验证")
            tag = row["检查点"][:3]
            if row["类别"] in ("无箱体","机加工","单件无装配","焊接"):
                row.update(状态="不适用", 判据="任务范围说明", 实测结果或理由="单件无相应工序", 证据文件="测试附件.txt")
                continue
            need = {"M01":"毛坯.step", "M02":"主体.step|测量.csv", "M04":"组合.step|测量.csv",
                    "T05":"报告.pdf|测试附件.txt",
                    "E01":"示意.SLDASM|测量.csv", "E04":"演示.mp4", "E05":"入口.html|预览.png|测量.csv"}
            row.update(状态="通过", 判据="模拟判据", 实测结果或理由="合成测试值",
                       证据文件="测试附件.txt", 交付文件=need.get(tag, "测量.csv"))
        write_csv(self.spec,extra.DETAIL,self.more)
        extra.register(self.form,self.fields,sw.blank)

    def test_shell_missing(self):
        for bad in (self.castrows[16:], self.castrows[:5]+self.castrows[6:], self.castrows[:-1]+self.castrows[:1]):
            write_csv(self.cast_path,shell.DETAIL,bad)
            self.check(self.good,2,"漏检")

    def test_shell_criteria(self):
        for delta,hint in [(dict(证据文件=self.cast_path.name),"原始实测证据"), (dict(部位与判据=""),"缺部位"),
                           (dict(修订="旧版"),"错配"),(dict(状态="不适用"),"不可豁免"),(dict(状态="待验证"),"缺整改")]:
            rows = self.castrows.copy()
            rows[5] = dict(rows[5],**delta)
            write_csv(self.cast_path,shell.DETAIL,rows)
            self.check(self.good,2,hint)

    def test_shell_worst(self):
        line = next(x for x in self.good.splitlines() if x.startswith("| SW06.2 "))
        for state in ("不通过","待验证"):
            rows = self.castrows.copy()
            rows[22] = dict(rows[22],状态=state,整改与复验="合成复测")
            write_csv(self.cast_path,shell.DETAIL,rows)
            self.check(self.good,2,"最不利")
            self.check(self.good.replace(line,line.replace("通过",state)[:-2]+"复查 |"),1,"阶段稿")

    def test_shell_outside(self):
        other = dict(self.cast[0],工艺="无箱体", 文件="键.SLDPRT",部位与范围依据="任务仅含平键")
        write_csv(shell.files(self.form)[0],shell.LIST,[other])
        rows = [dict(r,**other,状态="不适用",实测结果或理由="仅平键") for r in self.castrows[:16]]
        write_csv(self.cast_path,shell.DETAIL,rows)
        data = "\n".join(x.replace("通过","不适用") if x.startswith("| SW06.") else x for x in self.good.splitlines())
        self.make_extra(self.anim)
        self.check(data,0,"不适用 4")

    def check(self, data, code, needle=""):
        self.form.write_text(data, encoding="utf8")
        actual, msg = sw.inspect_record(self.form)
        self.assertEqual(actual, code, msg)
        if needle:
            self.assertIn(needle, msg)
        self.assertEqual(len(re.findall(r"^\| SW\d{2} ", msg, re.M)), 13)
        return msg

    def test_sync(self):
        self.assertEqual(sw.template(), (sw.HERE / "检查表模板.md").read_text(encoding="utf-8-sig"))
        generated = render((sw.HERE / "README.md").read_text(encoding="utf-8-sig"))
        self.assertEqual(generated, (sw.HERE / "规范与检查表.html").read_text(encoding="utf-8-sig"))
        self.assertEqual(generated.count('class="check"'), 52)
        self.assertEqual(self.raw.count("| 待验证 |"), 52)
        self.assertEqual(len(extra.POINTS),17)
        self.assertEqual(generated.count('class="specialcheck"'),17)
        self.assertEqual(read_csv(sw.HERE/"专项清单模板.csv"),(list(extra.LIST),[]))
        headers, rows = read_csv(sw.HERE/"专项明细模板.csv")
        self.assertEqual(headers,list(extra.DETAIL))
        self.assertEqual([r["检查点"] for r in rows], list(extra.POINTS))
        self.assertTrue(all(r["状态"]=="待验证" for r in rows))
        self.check(self.raw, 2, "记录不完整")

    def test_valid_structure(self):
        self.check(self.good, 0, "记录齐备")

    def test_fit_per_instance_and_direction(self):
        for part in self.parts:
            matched = [r for r in self.details if all(r[k] == part[k] for k in PARTS)]
            steps = {r["检查点"] for r in matched}
            self.assertEqual(len(steps), 8)
            self.assertEqual(sum(s.startswith("装") for s in steps), 4)
            self.assertEqual(sum(s.startswith("拆") for s in steps), 4)
        for label, rows in [
            ("漏同件另一个孔位", [r for r in self.details if r["实例路径"] != "箱盖-1/螺钉-2"]),
            ("漏另一配置", [r for r in self.details if r["总装配置"] != "备选"]),
            ("漏拆卸", [r for r in self.details if not r["检查点"].startswith("拆")]),
            ("漏一项", self.details[1:]),
            ("总数不变但重复一项", self.details[1:] + [self.details[-1]]),
            ("重复行", self.details + [self.details[-1]]),
        ]:
            with self.subTest(label):
                write_csv(self.detail_path, DETAILS, rows)
                self.check(self.good, 2)
        self.detail_path.unlink()
        self.check(self.good, 2)

    def test_fit_manifest_mismatch(self):
        for rows in [[], self.parts[1:], self.parts + [self.parts[0]],
                     self.parts[:-1] + [dict(self.parts[-1], 清单来源="不存在.txt")]]:
            with self.subTest(rows=rows):
                write_csv(self.parts_path, PARTS, rows)
                self.check(self.good, 2)
        self.parts_path.unlink()
        self.check(self.good, 2)

    def test_fit_bad_context_and_proof(self):
        for key, value in [
            ("修订", "上次修订"), ("总装配置", "其他配置"), ("零件配置", "M6x22"),
            ("状态", "不适用"), ("状态", "跳过"), ("实查结果", ""),
            ("证据文件", ""), ("证据文件", "遗失.txt"),
            ("证据文件", self.form.name), ("证据文件", self.detail_path.name),
        ]:
            with self.subTest(key=key, value=value):
                changed = {**self.details[0], key: value}
                write_csv(self.detail_path, DETAILS, [changed, *self.details[1:]])
                self.check(self.good, 2)
        write_csv(self.detail_path, DETAILS, self.details)
        exempt = self.fit_row.split("| 通过 |")[0] + "| 不适用 | 本次只查单件接口 |  |  |"
        self.check(self.good.replace(self.fit_row, exempt), 2)

    def test_fit_worst_status(self):
        rows = [r.copy() for r in self.details]
        for i, state, why, fix in [
            (0, "待验证", "装入行程未确认", "补测装入净空"),
            (-1, "不通过", "拆卸工具被挡", "调整结构后复查"),
        ]:
            # 第二次保留前面的待验证，核对不通过优先。
            with self.subTest(state=state):
                rows[i].update(状态=state, 实查结果=why, 整改与复验=fix)
                text = self.fit_row.split("| 通过 |")[0] + f"| {state} | {why} | 测试附件.txt | {fix} |"
                main = self.good.replace(self.fit_row, text)
                write_csv(self.detail_path, DETAILS, rows)
                self.check(main, 1)
                self.check(self.good, 2)
                broken = rows.copy()
                broken[i] = dict(rows[i], 整改与复验="")
                write_csv(self.detail_path, DETAILS, broken)
                self.check(main, 2)

    def test_missing_duplicate_invalid_and_stale(self):
        for replacement, hint in [("", "缺行"), (self.row + "\n" + self.row, "重复"),
                                  (self.row.replace("通过", "跳过"), "无效状态"),
                                  (self.row.replace("SW10.2", "SW10.9"), "不匹配")]:
            with self.subTest(hint):
                self.check(self.good.replace(self.row, replacement), 2, hint)
        self.check(self.good.replace(sw.schema()[2], "旧版"), 2, "版本不一致")

    def test_evidence(self):
        self.check(self.good.replace("测试附件.txt", "遗失.txt", 1), 2, "不存在")
        self.check(self.good.replace("测试附件.txt#合成测试", "", 1), 2, "未附证据")
        self.check(self.good.replace("测试附件.txt", "合成测试.md", 1), 2, "本身")
        self.proof.write_bytes(b"")
        self.check(self.good, 2, "不存在或为空")

    def test_scope_and_machine(self):
        self.check(self.good.replace("已操作", "未操作"), 2, "没有本版 SW 实机")
        self.check(self.good.replace(self.row, self.start + "| 不适用 |  |  |  |"), 2, "范围理由")
        self.check(self.good.replace(self.row, self.start + "| 不适用 | 仅静态支座，无传动副 |  |  |"), 0, "记录齐备")
        self.check(self.good.replace("通过", "不适用"), 2, "不能整条豁免")

    def test_open_and_failed(self):
        deferred = self.start + "| 待验证 | 测试用待办 |  | 补测联动 |"
        self.check(self.good.replace(self.row, deferred), 1, "运动规范 | 待验证")
        failed = self.start + "| 不通过 | 测试缺陷 | 测试附件.txt | 修正并复测 |"
        self.check(self.good.replace(self.row, failed), 1, "运动规范 | 不通过")
        self.check(self.good.replace(self.row, failed.replace("修正并复测", "")), 2, "整改或验证")

    def test_extra_scope_and_coverage(self):
        self.assertEqual(len(self.more), 2*11+2*6)
        self.assertEqual({r["检查点"] for r in self.more}, set(extra.POINTS))
        for bad in (self.more[1:], self.more+self.more[:1],
                    [x for x in self.more if x["文件"]!="下箱座.SLDPRT"],
                    [x for x in self.more if not x["检查点"].startswith("E")]):
            write_csv(self.spec,extra.DETAIL,bad)
            self.check(self.good,2,"专项")
        write_csv(self.spec,extra.DETAIL,self.more)
        write_csv(self.scope,extra.LIST,self.anim[:1])
        self.check(self.good,2,"漏列专项演示范围")
        write_csv(self.scope,extra.LIST,self.anim+[self.anim[1]])
        self.check(self.good,2,"重复")
        write_csv(self.scope,extra.LIST,[dict(row,类别="单件无装配") for row in self.anim])
        self.check(self.good,2,"不能将装配")
        self.scope.unlink()
        self.check(self.good,2,"缺少")

    def change_extra(self, code, **kw):
        rows=[r.copy() for r in self.more]
        next(r for r in rows if r["检查点"].startswith(code)).update(kw)
        write_csv(self.spec,extra.DETAIL,rows)

    def test_extra_context_and_proofs(self):
        for key,bad,msg in [
            ("修订","旧版","不符"), ("文件","误列件","不符"), ("对象配置","错误配置","不符"),
            ("范围与依据","其他范围","不符"), ("证据文件","无","缺本版证据"),
            ("证据文件",self.stamp.name,"不可充当"), ("证据文件",self.spec.name,"不可充当"),
            ("证据文件",self.form.name,"不可充当"), ("证据文件","../包外.txt","越出"),
            ("证据文件",str(self.proof.resolve()),"相对文件"),("证据文件","https://invalid.invalid/","相对文件"),
            ("实测结果或理由","同上","缺判据"),("判据","通过","缺判据"),("状态","不适用","不可豁免")]:
            with self.subTest(key=key,bad=bad):
                self.change_extra("M02",**{key:bad})
                self.check(self.good,2,msg)

    def test_extra_products(self):
        for code,file,needle in [
            ("M01","主体.step","分别交付"),("M02","测量.csv","漏交"),
            ("M04","组合.step","漏交"),("T02","","漏交"),("T05","报告.pdf","漏交"),
            ("T05","测试附件.txt","漏交"),
            ("E01","毛坯.step|测量.csv","实际装配入口"),
            ("E04","","漏交"),("E04","缺失.mp4","不存在或为空"),
            ("E05","预览.png|入口.html","漏交"),("E05","测量.csv|入口.html","漏交"),
            ("E05","测量.csv|预览.png","漏交"),("E06","","漏交")]:
            with self.subTest(code=code,file=file):
                self.change_extra(code,交付文件=file)
                self.check(self.good,2,needle)
        write_csv(self.spec,extra.DETAIL,self.more)
        (self.work/"演示.mp4").write_bytes(b"mp4")
        self.check(self.good,2,"容器异常")

    def test_mold_data_and_assembly_movie(self):
        # 只有爆炸动画也能核包，且只对登记的这段视频调用解码工具。
        self.check(self.good,0,"记录齐备")
        self.assertFalse((self.work/"抽出.mp4").exists())
        with patch.object(delivery.shutil,"which",side_effect=lambda name:name), \
             patch.object(delivery,"verify_video",return_value="模拟验播成功") as play:
            status, report = sw.inspect_record(self.form,decode=True)
            self.assertEqual(status,0,report)
            play.assert_called_once_with((self.work/"演示.mp4").resolve(),"ffprobe","ffmpeg")

    def test_process_still_requires_real_evidence(self):
        self.assertEqual(len(extra.PROCESS_POINTS),11)
        self.assertEqual(len(extra.ASSEMBLY_POINTS),6)
        self.assertEqual(set(extra.NEED),{p[:3] for p in extra.POINTS})
        for point in extra.PROCESS_POINTS:
            with self.subTest(point=point):
                self.change_extra(point[:3],交付文件="演示.mp4|入口.html|预览.png")
                self.check(self.good,2,"漏交")

    def test_extra_status_and_retest(self):
        for status in ("待验证","不通过"):
            self.change_extra("M05",状态=status,整改与复验="换向重查")
            self.check(self.good,2,"H07 与工艺明细冲突")
            self.change_extra("E02",状态=status)
            self.check(self.good,2,"缺整改")
            self.change_extra("T05",状态=status,整改与复验="补全工位与复算数据的对应关系")
            self.check(self.good,2,"H07 与工艺明细冲突")
            self.change_extra("E06",状态=status,整改与复验="重做复装验播")
            self.check(self.good,2,"SW13.4 与专项")
            new=self.final_row.replace("| 通过 |",f"| {status} |")[:-2]+"补录轨迹 |"
            self.check(self.good.replace(self.final_row,new),1,"阶段稿")
        self.change_extra("E04",状态="不适用")
        self.check(self.good,2,"不可豁免")

    def test_extra_attachment_drift(self):
        self.assertRaises(FileExistsError, extra.register,self.form,self.fields,sw.blank)
        frm=self.work/"测量.csv"
        data=frm.read_bytes()
        frm.write_bytes(data[:-1]+b"2")  # 字节数相同的旧版替换
        self.check(self.good,2,"文件摘要不符")
        frm.write_bytes(data)
        self.stamp.unlink()
        self.check(self.good,2,"专项附件.csv")
        extra.register(self.form,self.fields,sw.blank)
        self.check(self.good,0,"专项附件")

    def test_other_process_and_single(self):
        other=dict(self.cast[0],工艺="无箱体",文件="单件.SLDPRT",部位与范围依据="无壳体的单件铸造支架")
        write_csv(shell.files(self.form)[0],shell.LIST,[other])
        rows=[dict(r,**other,状态="不适用",实测结果或理由="单件没有箱体") for r in self.castrows[:16]]
        write_csv(self.cast_path,shell.DETAIL,rows)
        part=dict(self.parts[0],实例路径="支架-1",文件="单件.SLDPRT",零件配置="默认",装拆单元="支架")
        write_csv(self.parts_path,PARTS,[part])
        detail=[dict(r,**part) for r in self.details[:8]]
        write_csv(self.detail_path,DETAILS,detail)
        single=dict(self.anim[0],类别="单件无装配",文件="单件.SLDPRT",范围与依据="本组仅有独立支架")
        casting=dict(single,类别="其他成形件")
        self.make_extra([single,casting])
        self.assertEqual(len(self.more),17)
        data="\n".join(x.replace("通过","不适用") if x.startswith("| SW06.") else x for x in self.good.splitlines())
        for f in ("演示.mp4","入口.html","预览.png"):
            (self.work/f).unlink()
        self.check(data,0,"专项明细 17/17")
        with patch.object(delivery.shutil,"which",side_effect=AssertionError("纯工艺件不要求验播")):
            status,report=sw.inspect_record(self.form,decode=True)
            self.assertEqual(status,0,report)
        self.change_extra("T05",状态="不适用")
        self.check(data,2,"不可豁免")
        self.make_extra([single])
        self.assertTrue(all(r["状态"]=="不适用" for r in self.more))
        self.check(data,0,"专项明细 17/17")
        self.change_extra("E02",实测结果或理由="")
        self.check(data,2,"缺判据")

    def test_default_no_animation(self):
        self.fields.pop("爆炸动画")
        self.make_extra([])
        self.assertEqual(len(self.more),22)
        self.assertTrue(all(r["检查点"][0] in "MT" for r in self.more))
        data = self.good.replace("**爆炸动画** 全部", "**爆炸动画** 不制作")
        self.check(data,0,"专项明细 22/22")
        with patch.object(delivery.shutil,"which",side_effect=AssertionError("不应调用视频依赖")):
            status, report = sw.inspect_record(self.form,base=self.work,decode=True)
        self.assertEqual(status,0,report)
        self.assertNotIn("爆炸视图与复装",report)
        self.change_extra("T03",交付文件="")
        self.check(data,2,"漏交")
        write_csv(self.spec,extra.DETAIL,self.more)
        write_csv(self.detail_path,DETAILS,self.details[:-1])
        self.check(data,2,"SW11.4")

    def test_stale_presentation_blocked(self):
        self.fields["爆炸动画"]="不制作"
        self.make_extra([])
        data = self.good.replace("**爆炸动画** 全部", "**爆炸动画** 不制作")
        self.form.write_text(data,encoding="utf8")
        for name,text in [("旧组-爆炸与复装.mp4","demo"),("交互爆炸与复装.html","demo"),
                          ("目录.html",'<a href="07-演示动画/旧版.mp4">旧片</a>'),
                          ("说明.md","[旧版](交互爆炸与复装.html)"), ("R动作时间码.csv","demo"),
                          ("07-演示动画/01.mp4","demo")]:
            p=self.work/name
            p.parent.mkdir(exist_ok=True)
            p.write_text(text,encoding="utf8")
            status,report=sw.inspect_record(self.form,base=self.work)
            self.assertEqual(status,2,report)
            self.assertIn("未登记的爆炸演示",report)
            p.unlink()
        for name in ["装配静态分解.png","转速实测.mp4","工作预览.html"]:
            (self.work/name).write_text("standalone",encoding="utf8")
        self.assertEqual(sw.inspect_record(self.form,base=self.work)[0],0)

    def test_animation_is_per_configuration(self):
        self.fields["爆炸动画"]="默认"
        self.make_extra(self.anim[:1])
        data=self.good.replace("**爆炸动画** 全部","**爆炸动画** 默认")
        self.check(data,0,"专项明细 28/28")
        self.change_extra("E04",交付文件="")
        self.check(data,2,"漏交")
        write_csv(self.spec,extra.DETAIL,self.more)
        write_csv(self.scope,extra.LIST,self.anim)
        self.check(data,2,"未启用爆炸动画")
        write_csv(self.scope,extra.LIST,[])
        self.check(data,2,"漏列专项演示范围")
        self.check(data.replace("**爆炸动画** 默认","**爆炸动画** 其他配置"),2,"未在装拆清单登记")

    def test_zip_checks(self):
        bundle = self.work/"交付";bundle.mkdir()
        (bundle/"记录.txt").write_bytes(b"ab")
        archive=self.work/"测试.zip"
        for prefix in ("","外层/"):
            with zipfile.ZipFile(archive,"w")as z:z.writestr(prefix+"记录.txt",b"ab")
            self.assertIn("逐文件比对通过",delivery.verify_zip(bundle,archive))
        (bundle/"记录.txt").write_bytes(b"cd")
        with self.assertRaisesRegex(ValueError,"摘要不符"):delivery.verify_zip(bundle,archive)
        for names in (["漏件.txt"],["../外部"],["a.txt","A.txt"]):
            with zipfile.ZipFile(archive,"w")as z:
                for n in names:z.writestr(n,b"ab")
            self.assertRaises(ValueError,delivery.verify_zip,bundle,archive)


    def test_cli(self):
        def cli(*args):
            return run([sys.executable, "-B", "-X", "utf8", str(sw.HERE / "逐项检查.py"), *args],
                       cwd=self.work, capture_output=True, encoding="utf8")
        args = ["新建", "新表.md", "--任务", "逻辑测试", "--对象", "模拟对象", "--版本", "01", "--范围", "测试"]
        self.assertEqual(cli(*args).returncode, 0)
        self.assertEqual(cli(*args).returncode, 2)
        src,dst = shell.files(self.work / "新表.md")
        self.assertEqual(cli("展开箱体","新表.md").returncode,2)
        write_csv(src,shell.LIST,self.cast)
        self.assertEqual(cli("展开箱体","新表.md").returncode,0)
        self.assertEqual(len(read_csv(dst)[1]),32)
        self.assertEqual(cli("展开箱体","新表.md").returncode,2)
        parts = self.work / "新表-装拆清单.csv"
        detail = self.work / "新表-逐件装拆.csv"
        self.assertEqual(read_csv(parts), (PARTS, []))
        self.assertEqual(cli("展开装拆", "新表.md").returncode, 2)
        self.assertFalse(detail.exists())
        write_csv(parts, PARTS, self.parts)
        result = cli("展开装拆", "新表.md")
        self.assertEqual(result.returncode, 0, result.stderr)
        headers, rows = read_csv(detail)
        self.assertEqual(headers, DETAILS)
        self.assertEqual(len(rows), 8 * len(self.parts))
        self.assertTrue(all(row["状态"] == "待验证" for row in rows))
        before = detail.read_bytes()
        self.assertEqual(cli("展开装拆", "新表.md").returncode, 2)
        self.assertEqual(before, detail.read_bytes())
        exsrc, exdst, digest = extra.files(self.work / "新表.md")
        self.assertEqual(read_csv(exsrc),(list(extra.LIST),[]))
        self.assertIn("**爆炸动画** 不制作", (self.work/"新表.md").read_text("utf8"))
        write_csv(exsrc, extra.LIST, self.anim)
        self.assertEqual(cli("展开专项","新表.md").returncode, 2)
        self.assertFalse(exdst.exists())
        write_csv(exsrc, extra.LIST, [])
        self.assertEqual(cli("展开专项","新表.md").returncode, 0)
        self.assertEqual(len(read_csv(exdst)[1]),22)
        for num, opt, expected in [(1,["默认"],28),(2,["默认","备选"],34),(3,["全部"],34)]:
            cliargs = args.copy()
            cliargs[1] = f"附加{num}.md"
            for key in opt:
                cliargs.extend(["--爆炸动画",key])
            self.assertEqual(cli(*cliargs).returncode,0)
            form = self.work / cliargs[1]
            write_csv(shell.files(form)[0],shell.LIST,self.cast)
            write_csv(fit.files(form)[0],fit.LIST,self.parts)
            self.assertEqual(cli("展开专项",cliargs[1]).returncode,2)
            write_csv(extra.files(form)[0],extra.LIST,self.anim[:1] if num==1 else self.anim)
            self.assertEqual(cli("展开专项",cliargs[1]).returncode,0)
            self.assertEqual(len(read_csv(extra.files(form)[1])[1]),expected)
        self.assertEqual(cli("展开专项","新表.md").returncode, 2)
        self.assertEqual(cli("登记附件","新表.md").returncode, 2)
        self.assertFalse(digest.exists())
        r = cli("复核", "新表.md", "--报告", "报告.md")
        self.assertEqual(r.returncode, 2)
        self.assertIn("待验证 52", (self.work / "报告.md").read_text(encoding="utf8"))
        self.assertEqual(cli("复核", "新表.md", "--报告", "报告.md").returncode, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
