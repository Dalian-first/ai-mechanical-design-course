# T810 原生建模与实机复核

题目 8　数据 10　·　电动卷扬机　·　模型 R05　·　交付与装配图 R07

钢绳拉力 13 kN　／　绳速 14 m/min　／　卷筒直径 220 mm。两班、10 年，满载起动，中等振动。按每班 15% 计，单次不得超过 10 min。 各小时数按每年 300 个工作日和每班 8 h 计算，工作小时数为 7,200 h。制动轮联轴器 → 展开式两级斜齿 → 输出联轴器 → 开式齿轮 → 卷筒。

## 先看几何

下载[本组公开包](https://github.com/Dalian-first/ai-mechanical-design-course/releases/download/course-r07/T8-D10-R07.zip)，完整解压后打开「00-打开本组.html」。三维目录有减速器与传动总成两份 STEP、八个实机视角。按毫米导入 STEP，核对轴、齿轮和箱体的形状与装配位置。使用下面的原生建模程序可生成配合、材料、特征树和关联工程图。

原生二进制文件会记录工作站用户名、特征创建者和保存位置。公开版提供本组独立源码与材料库。复核目录保留课程定版时的实测记录，重新生成的文件需以本次验证数据为准。

## 运行环境

- Windows 64 位，SOLIDWORKS 2024，中文界面及国标模板。定版复核使用 2024 SP5。
- 检查输入只需 Python 3.11 或 3.12。建模需安装 requirements.txt 列出的 pywin32、NumPy 和 Pillow。
- 模板目录为 `C:/ProgramData/SOLIDWORKS/SOLIDWORKS 2024/templates`。请确认该目录有 gb_part.prtdot、gb_assembly.asmdot 和 gb_a0.drwdot 至 gb_a2.drwdot。软件与厂商模板由使用者自行安装。
- 建模时用独立实例，先保存并关闭其他模型。输出请选择可写的短路径。程序会临时登记本组材料库，正常退出会还原材料库路径及草图选项。建议使用空目录，避免同名引用。

## 从本目录运行

~~~powershell
python -X utf8 rebuild_sw.py check
python -m pip install -r requirements.txt
python -X utf8 rebuild_sw.py build --out D:\course
python -X utf8 rebuild_sw.py verify --out D:\course
~~~

首次运行 build 会先在「D:\course\T810」建立工作副本，再依次生成箱内零件、轴组、两套总装与四张关联图，最后为零件、传动总成、减速器和工程图分别启动校验进程，独立重开并只读复核。verify 可单独重做最后一步。程序不会删除已有结果。变更源码或原始参数后请另选一个空输出目录重新生成。可从工作目录的 logs 搜索报错。中途中断后应先核对材料库设置及该组生成文件，再决定是否继续。

## 看哪几个文件

- 传动总成　T810_卷扬机传动总成.SLDASM
- 减速器　T810_展开式二级斜齿减速器.SLDASM
- 目录 build 下共 78 种零件、16 个装配文件和 4 张 SLDDRW，另有本组材料库。原生工程图用于三维关联复核，正式标注在公开包的 02-CAD图纸。
- 复验结果写入「重建复验.json」。逐件检查单实体、材料、密度、体积、草图状态与特征错误。两套装配分别检查文件引用、质量和初态干涉。四张关联图对比每个视图的读数。
- 本组零件树由 create.py、drive.py 和相关箱体、轴系模块生成。外联结构见 layoutW.py、forms8.py、outside.py。baseline.json 是定版比对基准，load8.json 保存传动设计参数。改动任意参数时应重新校核尺寸链、工况、干涉及各项记录。
- 从装配配合编辑“输入控制角”，90° 改至 82° 后完全重建，再改回 90°。禁止用直接改变轴组位置的方法代替角度驱动。

课程模型按说明书保留工作机接口与外购件简化。文件复验覆盖选定的装配和计算工况。实物加工、铸造及设备使用需另行工程审查。
