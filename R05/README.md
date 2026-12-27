# 传动装置课程设计 · R05

[下载八组公开合包](https://github.com/Dalian-first/ai-mechanical-design-course/releases/download/course-r05/R05-8-sets.zip)　·　[八组速览](https://github.com/Dalian-first/ai-mechanical-design-course/releases/download/course-r05/R05-overview.pdf)　·　[32 张正式图纸](https://github.com/Dalian-first/ai-mechanical-design-course/releases/download/course-r05/R05-drawings.pdf)　·　[192 页说明书](https://github.com/Dalian-first/ai-mechanical-design-course/releases/download/course-r05/R05-reports.pdf)　·　[发布页](https://github.com/Dalian-first/ai-mechanical-design-course/releases/tag/course-r05)

本版重做八个指定的数据组。题目 1 数据 1 保留原版。每组可单独下载，完整解压后打开「00-打开本组.html」。需要快速比较时，按下表点击图纸或说明书即可在仓库内查看。

| 题号 · 数据 | 装置 | 题给载荷 | 目标速度 | 计算速度 | 偏差 | 在线预览 | 整组 ZIP |
|---|---|---|---:|---:|---:|---|---|
| [3 · 1](T301/README.md) | 带式运输机 | 2000 N | 2.3 m/s | 2.3120 | +0.523% | [图纸](T301/四张正式图纸.pdf) · [说明书](T301/计算说明书.pdf) | [下载](https://github.com/Dalian-first/ai-mechanical-design-course/releases/download/course-r05/T3-D1-R05.zip) |
| [4 · 1](T401/README.md) | 带式运输机 | 1000 N·m | 0.7 m/s | 0.7116 | +1.658% | [图纸](T401/四张正式图纸.pdf) · [说明书](T401/计算说明书.pdf) | [下载](https://github.com/Dalian-first/ai-mechanical-design-course/releases/download/course-r05/T4-D1-R05.zip) |
| [4 · 3](T403/README.md) | 带式运输机 | 1100 N·m | 0.8 m/s | 0.8006 | +0.069% | [图纸](T403/四张正式图纸.pdf) · [说明书](T403/计算说明书.pdf) | [下载](https://github.com/Dalian-first/ai-mechanical-design-course/releases/download/course-r05/T4-D3-R05.zip) |
| [5 · 4](T504/README.md) | 带式运输机 | 2200 N | 1.7 m/s | 1.6718 | -1.659% | [图纸](T504/四张正式图纸.pdf) · [说明书](T504/计算说明书.pdf) | [下载](https://github.com/Dalian-first/ai-mechanical-design-course/releases/download/course-r05/T5-D4-R05.zip) |
| [6 · 2](T602/README.md) | 链式运输机 | 9.5 kN | 0.42 m/s | 0.4265 | +1.550% | [图纸](T602/四张正式图纸.pdf) · [说明书](T602/计算说明书.pdf) | [下载](https://github.com/Dalian-first/ai-mechanical-design-course/releases/download/course-r05/T6-D2-R05.zip) |
| [6 · 3](T603/README.md) | 链式运输机 | 10 kN | 0.4 m/s | 0.4054 | +1.362% | [图纸](T603/四张正式图纸.pdf) · [说明书](T603/计算说明书.pdf) | [下载](https://github.com/Dalian-first/ai-mechanical-design-course/releases/download/course-r05/T6-D3-R05.zip) |
| [8 · 2](T802/README.md) | 电动卷扬机 | 9 kN | 20 m/min | 19.9421 | -0.290% | [图纸](T802/四张正式图纸.pdf) · [说明书](T802/计算说明书.pdf) | [下载](https://github.com/Dalian-first/ai-mechanical-design-course/releases/download/course-r05/T8-D2-R05.zip) |
| [8 · 10](T810/README.md) | 电动卷扬机 | 13 kN | 14 m/min | 13.6744 | -2.326% | [图纸](T810/四张正式图纸.pdf) · [说明书](T810/计算说明书.pdf) | [下载](https://github.com/Dalian-first/ai-mechanical-design-course/releases/download/course-r05/T8-D10-R05.zip) |

计算速度单位与目标速度相同。题目 6 表列平均链速，题目 8 采用 m/min。八组的名义速度均在 ±5% 带内。其它使用条件也须符合设计假设。

## 传动结构

| [3 · 1　展开式](T301/README.md) | [4 · 1　同轴式与带传动](T401/README.md) |
|---|---|
| ![T301 开盖](T301/装配.png) | ![T401 开盖](T401/装配.png) |
| [6 · 2　圆锥与圆柱齿轮](T602/README.md) | [8 · 10　卷扬机传动](T810/README.md) |
| ![T602 开盖](T602/装配.png) | ![T810 开盖](T810/装配.png) |

### 如何区分相近的方案

| 题组 | 两级齿数（小轮、大轮） | 影响输出的区别 |
|---|---|---|
| 3 · 1 | 25、91 与 23、68 | 1,440 r/min 输入，减速器经联轴器带动直径 330 mm 卷筒。 |
| 4 · 1 与 4 · 3 | 两级均为 23、72 | 带轮均为 125、355 mm。卷筒分别为 400、450 mm，工作转矩分别为 1,000、1,100 N·m。 |
| 5 · 4 与 6 · 2、6 · 3 | 19、51 与 22、69 | 题 5 直接驱动 280 mm 卷筒。题 6 另经 27 齿主动链轮，两个从动链轮分别为 77、81 齿。题给 8 齿指工作端的曳引链轮。 |
| 8 · 2 与 8 · 10 | 23、93 与 22、69 | 外置齿轮副分别为 24、83 齿和 23、88 齿。卷筒分别为 290、220 mm。钢绳速度使用 m/min。 |

相同的箱内速比可以配合不同的工作端。更换题组时须同时更换装配、图纸和计算记录。各级功率、轴承载荷和寿命以本组实算为准。

## 在哪里找文件

| 目录 | 可以做什么 |
|---|---|
| 01 设计说明书 | 编辑 Word，按十章推导核对计算，查看带封面的 24 页 PDF。|
| 02 CAD 图纸 | 按原图幅打印，打开 DWG、DXF 编辑原生尺寸、剖面和图层。四张正式图另配一张网格底稿。|
| 03 三维模型 | 直接打开两套 STEP，查看本组实机图片，或通过源码生成 SW 零件、装配和关联图。|
| 04 复核 | 查看 52 条主检查、逐件装拆、引用、运动、干涉、支承与部件明细。|
| 05 计算与依据 | 查看题设摘录、输入数据、计算脚本和结果文件。|
| 06 模具与脱模 | 查阅分块方案、工装 STEP、脱模路径与复算记录。|

原生文件会记录工作站的账户、路径和特征作者。公开包以可编辑建模源码及中性实体交付三维部分，原生文件在本机创建。原任务书图片、第三方素材库、教材原件和课堂模板不随本版分发。各组均省略答辩材料、爆炸视图和动画。

## 如何复核

在 R05 目录使用 Python 3.11 或更高版本。第一条命令将八组计算复制到临时目录独立复算，并核对各组重建输入。第二条同时核验已下载的文件，请将 [SHA256SUMS.txt](https://github.com/Dalian-first/ai-mechanical-design-course/releases/download/course-r05/SHA256SUMS.txt) 保存在同一下载目录。

~~~powershell
python -B -X utf8 检查八组.py
python -B -X utf8 检查八组.py --下载目录 D:/Downloads
~~~

- [设计参数表](设计参数.csv)和[原生定版两页复验结果](原版复验/八组交付复验.pdf)便于对照不同组。原生定版复测了 16 套装配、3,152 个零件引用和 32 张三维关联图。160 次选点干涉检查未发现相交项，覆盖范围见[方法与原始读数](原版复验/复验方法.md)。
- [公开源码重建结果](公开包复验/README.md)列出了 724 个原生文件的重建统计、各组实测记录及[可直接运行的核对程序](公开包复验/核对重建记录.py)。[公开包清单](公开包复验/公开版本清单.csv)提供每组设计数据和文件指纹。
- [公开 DWG 复开记录](公开图纸复验.csv)逐张列出图号、实体、尺寸、填充和 SHA-256。40 张含 8 张网格图。AutoCAD 复读确认作者与最后保存者均为 R05，未检出外部参照。打印图形按单组 PDF 核对，SLDDRW 用于三维关联核对。
- [SW 建模与装配规范](../知识库/SW建模规范/README.md)给出项目的 SW01 至 SW13。克隆后用[本地检索页](../知识库/SW模型库/检索.html)按题组、文件名和材料查找。另见[原生重建操作示例](T301/SW/README.md)和[受控角度与移位试验](原版复验/输入控制角与移位对照.md)。

## 设计条件

- 题目 4 的大带轮下缘低于脚底平面 5.5 mm。安装台边缘需为外伸带轮留出空间。带速按 1.5% 滑动率计算。
- 题目 5 未指定使用年限，按 10 年单班、每年 300 天、每天 8 小时计算。
- 题目 6 两组均按 48,000 h 工作，采用 16A-2 链，齿数分别为 27/77 及 27/81。本版同时核对平均链速和多边形效应。需核对满载转速和实际工况。
- 题目 8 按两班、每班 15% 通电工时和单次不超过 10 min 复核。制动、起动、热容量及保护装置在实机应用前需另行选型和核验。

上述成果用于课程设计和教学。电子底稿不替代手写、手绘、签字或实际提交。实物制造、整机试验及设备安全认证均不在本次复验范围内。
