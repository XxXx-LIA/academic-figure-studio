# Origin 原生引擎与本地 MCP

所有数据图先明确要比较的量、单位、方法身份、图号和论文配色。使用独立的 academic_origin 服务。它通过 originpro 调用桌面 Origin，不接管用户已打开的窗口。项目保存后会用专用实例重开并核对。无需外部模板库。

## 版式与字重

在每张图的 recipe 中设置 `width_cm`，可选 9、14 或 19，省略时为 14。模板高 9 cm。按[全局标准](figure-standards.md)选用图宽，窄栏优先用 9 cm，通宽或跨栏可用 19 cm。多图工程允许各图使用不同宽度。已有单图可调用 origin_revise 并传入 `changes={"width_cm": 19}` 重新排版。坐标轴标题、刻度标签、子图编号使用常规字重。检查原生图页和导出，尤其检查窄图中的长图例与标签。

## 同一篇论文的多图项目

一次任务有多张 Origin 图时，默认把多张原生图页放进同一个 OPJU。优先用一本 Data 工作簿，按不同来源与列角色拆分 Sheet。仅在用户指定或不同数据组确需隔离时给多本工作簿命名。不重复生成单图 OPJU。需要每图的 PNG、PDF、TIF 时，调用 origin_project 时传 export_figures=true。已有定稿只需工程时传 false。先调用 origin_project_plan 看分组、数据源和窗口预算。不要用“无限制”描述通过了有限数量测试的许可证。

- figures 依图号排序，每项提供 folder（工作室已有单图结果目录），或 csv_path、recipe、confirmed_sha256 三个字段。后者先用 origin_inspect 和 origin_plan 检查，确认工程中每张图的用途和单位。整理已有单图时基于原 CSV 和配方重建，不能继承手工编辑。不要改动旧工程。不同配色或论文标识需在制作前核对。
- 每图可选 title、book、sheet。book 取 1–16 位英文字母或数字，须以字母开头，不能用 Grids 和 Fig 加数字。sheet 用不超过 24 个字母、汉字、数字或下划线，Index 保留作项目目录。同一簿内输入指纹和所选列、角色相同的图默认共用一张 Sheet。显式指定不同名字可以分开。相同表名不能指向不同数据。ECDF 在同一簿添加计算表。三维曲面和等高线复用相同坐标及单位的矩阵，原始 XYZ 也保留。矩阵和 ECDF 表为生成时的数据副本，修改原表后需重新生成派生表。
- origin_project(figures, output_parent, name, max_windows=None, export_figures=False) 新建目录，生成 Paper.opju，容量不足时生成 Paper-01.opju 等。首本工作簿的 Index 页列出每张图对应的数据表和作图来源。project.json 记录每幅图的配方、输入指纹、原生链接、所在卷和重开检查。多图重新生成需使用源数据和配方，保留原始输入。图号跨卷连续。单图操作仍使用原有接口。
- origin_capacity(test_windows=31) 在临时专用实例中新建一簿多图，逐个激活、保存、重开并读取数据绑定。返回 verified_total 表示已验证的总窗口数。项目构建只测到本次需要的总窗口数，指定 max_windows 只会下调预算。遇到新建或读取失败会回退并重新验明较小规模。启动、存盘等异常不能解释成许可证限制。没有可靠的许可证上限字段时 license_max 保持空值。每台电脑独立验证，不读取序列号，不改授权。
- 窗口数按图页数 + 工作簿数 + 矩阵簿数计算。同图的子图层、同簿内的 Sheet 不另占窗口。按照图序逐卷放入可容纳的最长前缀，优先减少卷数。手工新增布局、笔记或其他窗口会消耗额外名额。版本间迁移时可按目标机器预留容量。参见 [OriginLab 对项目窗口的说明](https://docs.originlab.com/quick-help/student-window-limit/)。

示例参数

~~~json
{"figures":[{"folder":"D:/Paper/Response","sheet":"Response","title":"Power response"},{"folder":"D:/Paper/Zoom","sheet":"Response","title":"Settling detail"}],"output_parent":"D:/Paper","name":"Figures","export_figures":true}
~~~

## 设计与校对

- 判断科学问题。时序超调与收敛同样重要时并列全程与局部细节。散点只画观测值。比较尾部风险时用 ECDF；构成量必须可加才堆叠。规则网格对照三维地形和二维等高线，不能称为两项独立证据。
- 查阅用户示例和可选 Vivid 设计卡。提取对比关系、子图比例、图例位置和注释思路，在 reference_notes 记录来源和采用的设计。不要运行外部绘图模板、复制图片、源码或素材库。缺少参考时按工作室图型指南设计。
- 自适应范围包含所有观测和误差端点，柱图从零或完整负值范围起始。局部细节必须同时显示全程，输入明确区间。ECDF 从公共样本下限到上限画出完整阶梯，顶部预留间距，图例默认在下方。图例默认在数据区外，长标签换行。对照预览复核页面边界、单位、重叠和残留的模板文字。必要时切换图例位置、缩短已确认的简称、改视窗或拆分，保留数据。
- 机器检查通过后仍需打开最终 PNG 和 PDF，按所选最终图宽复核。对于 3D，检查视角、遮挡、坐标方向、颜色与 Z 轴的关系，另给可准确读数的俯视图。记录实际发现、调整和剩余限制。仅在当前任务的定稿通过后，按用户要求处理本次试稿。

## 调用

1. origin_status 检查独立依赖。origin_inspect(csv_path) 读取本地 UTF-8 CSV 的列名、取值范围、样本量和 SHA256。需要电子表时先核对工作表、表头和单位，再将所需列无损转成 CSV。保留原始来源。只追问会改变科学含义的歧义。
2. origin_plan(csv_path,recipe) 检查列角色与配色。不自动排序时序，不补点、拟合、归一化或删除异常值。核对 selected 和 unplotted。每篇稿件从全稿颜色文件取同一 palette 与按初次分配次序列出的 role_order，同步传入 role_inks 字典锁定既有角色的十六进制颜色。角色重新排序时检查 ink、符号和线型。锁定色需来自同一色卡，白底对比度至少 3 比 1。包含连续场的稿件用 8、9、10 或 15 号连续卡，全稿固定编号。所有图都写明 paper 和 purpose。
3. origin_render(csv_path,recipe,confirmed_sha256,output_parent,name) 使用已核对的哈希和方案，在已有绝对路径内创建新目录。禁止覆盖、擅自中止用户 Origin 或注入 LabTalk。失败目录可能含部分输出，不作为合格工程。原生工作簿与图层都在 OPJU 内。栅格由 Origin 渲染。PDF 可能含嵌入位图或 Type 3 字形，按期刊要求判断。
4. origin_preview(folder_path) 查看实际导出的缩略图，origin_verify(folder_path) 重算交付文件哈希并复检导出，返回的是渲染当时重开的原生属性。外部编辑后的旧报告不能复用。origin_revise(folder_path,changes,name) 从原目录 CSV 和 recipe.json 生成同级新版本，changes 仅传变化字段。它不直接编辑任意 OPJU。未接入 MCP 的现有会话可用同一个独立运行环境导入 origin_engine 调用相同接口。
5. 交付 OPJU、原始绘图表、图像、配方及验收数据。试稿、临时图和诊断文件与定稿分开。正式数据不得混入测试样本。

## Recipe

示例（列名需与输入匹配）

~~~json
{"paper":"control-study","purpose":"Compare overshoot and settling","kind":"detail","x":"Time","y":["Baseline","Predictive","Adaptive"],"x_title":"Time (s)","y_title":"Power (kW)","zoom":[4,10],"palette":9}
~~~

- line、scatter、detail 共用 X 及 1–4 个 Y 列。detail 需要 zoom，可用 panel_titles 指定两幅图的短标题。legend 可取 auto、top 或 bottom。series 指定可见名称。
- error 另传逐系列 errors 列名与 uncertainty（SD、SE 或 CI half-width）。仅使用已有非负对称半宽，图注必须解释区间含义。不同区间不得混称。
- bar 与 stacked 的 x 为唯一类别，堆叠仅支持非负分量。ecdf 的 x 为唯一样本 ID，y 为原始样本列，独立按样本值排序并处理并列，输出经验分布阶梯表。明确样本总体。
- surface、contour 使用三列长表，x、y（单项列表）、z 及三个轴标题。只接受完整等距矩形网格。磁盘记录原始 XYZ，工作簿和矩阵同时核对。单独的原生调色板色阶与离散方法色区分。
- synthetic 只用于已注明的模拟测试数据。一次绘图至多 20 万行。文件名与标签只用纯文本，禁止嵌入命令。服务使用本地标准输入输出，无网络监听。

## 本地运行环境与维护

已部署的独立解释器位于 ~/.codex/academic-figure-studio/runtime/Scripts/python.exe。依赖版本记录在 scripts/requirements-origin.txt。MCP 入口为 ~/.codex/skills/academic-figure-studio/scripts/origin_mcp.py，命令行参数使用 -B 和入口绝对路径。实际制图须在可正常启动 Origin 的 Windows 桌面会话中进行。一次只运行一个专用实例。单图原生工作任务超时为 135 秒，多图项目按规模独立计算时限，先检查本次工程与输出，再决定是否重试。不要强行终止用户的 Origin 进程。

字体、图页与抗锯齿由本次工程设置。普通线图和柱图使用 3600 的 PDF 驱动精度，空心标记取 1440。三维轴受投影影响，不能用二维字号规则机械判断。查阅 [Origin 官方 Python 接口](https://docs.originlab.com/externalpython/)、[三维图型编号](https://docs.originlab.com/labtalk/ref/plot-type-ids/)、[图页主题](https://docs.originlab.com/x-function/ref/themeapply2g/) 和 [导出参数](https://docs.originlab.com/origin-help/settings-in-expgraph-dailog/)。
