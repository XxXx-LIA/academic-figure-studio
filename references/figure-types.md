# 结果图选型与三维绘图

整篇规划时先列图号、问题、数据结构、主比较、图型、颜色角色、备用视图和交付格式。相同问题用相同编码方便横向比较。多个不同问题优先使用互补图型，指出每幅图增加的证据。单图任务只做相关图件。不同视角复用同一批数据时标明对应关系，不能算作独立验证。

| 要回答的问题 | 数据条件与可选图型 | 复核重点 |
|---|---|---|
| 方法怎样工作 | 模块框架、信号流、闭环控制、时序图、装置剖面、空间示意 | 箭头方向、控制与测量链路、方法描边与结果图同色 |
| 动态响应和工况切换 | 时间轨迹、分位带、事件对齐小多图、状态时序条带、相图 | 采样间隔、分段、置信区间和分位数的区别 |
| 分布、稳定性与极端值 | ECDF、箱线图、直方图、分位数图；样本充分且说明带宽时可用小提琴图 | 样本量、异常值、分箱、尾部范围，避免任意抖动 |
| 方法差异与不确定性 | 区间点图、森林图、哑铃图、配对差值图、斜率图 | 配对键、参考值、区间定义、方向和单位 |
| 预测偏差和一致性 | 等值对照图、残差图、Bland–Altman 图、可靠性图、六边形密度图 | 等比例轴、同一真值、密度计数、误差口径 |
| 参数敏感性和多目标权衡 | 单参数剖面、龙卷风图、局部敏感度、Pareto 前沿、平行坐标 | 目标方向、约束、尺度、真实非支配点，不连接无序工况 |
| 二维场及频谱 | 热力图、等高线、矢量场、时频图、功率谱 | 色限、量纲、采样频率、计算窗口与插值依据 |
| 三维关系 | 规则网格曲面或线框、不规则三维散点、按时间排序的空间轨迹、三维体数据切片或等值面 | 视角、比例、遮挡、网格完整性与二维投影；切片及等值面需真实体数据 |
| 构成与流向 | 瀑布图、堆叠面积、能流图、桑基图 | 量纲统一、守恒关系、正负方向和基线 |

例如控制论文可按“框架与反馈 → 典型工况轨迹 → 全样本 ECDF → 跨工况分位区间 → 参数曲面与等高线 → 约束下的权衡”组织。只有实际有数据支持的环节才出图。不要给两列数据添加虚构深度，不做立体柱、立体饼或透视装饰。

## 三维制作

- 明确三轴字段、单位和第三维的意义。物理坐标同单位时按实际尺度等比显示；参数曲面按量纲分别标轴。默认正交投影、白底、无投影阴影和背景网格，三轴轴线 1 pt。记录仰角、方位角、色限与视角。空间轴无需套二维四边框。区分真实采样网格和装饰网格。
- 曲面只连接真实邻接样本。缺格、重复或不规则样本先核对，必要时改三维散点。没有依据不得补点、拟合、平滑或跨工况连接。真实轨迹用显式时间或序号排序，缺段拆开。视角遮挡明显时给俯视图、剖面或等高线；曲面与二维图共用数据、单位、色标方向、基准和范围。颜色与高度重复编码时注明同一物理量。
- MATLAB 可按数据调用 surf、mesh、scatter3、plot3、contourf、slice 或 isosurface，并保存 FIG 和绘图表。Origin 使用[原生引擎](origin-native.md)生成等距矩阵的曲面和等高线，其他空间数据先核对可用能力。下方助手由 MATLAB 原生绘制。复杂装置关系用 PPTX 示意，真实测量保留原数据。
- 导出后核对原始极值、重复点、遮挡、文字裁切、图例、色标及三轴比例。三维投影无法准确读数时优先保留二维对照。用脚本重绘验证源文件。

## 内置 MATLAB 空间绘图助手

[plot_spatial.m](../scripts/plot_spatial.m) 读取 CSV 或 XLSX，支持 surface、wireframe、contour、trajectory3d 和 scatter3d。需支持 arguments、exportgraphics 尺寸参数和相应导出的 MATLAB 版本。本地验证使用 R2026b。脚本输出 FIG、XLSX、绘图参数 JSON、PDF 和经检查的 PNG，已有同名前缀会停止。一起保留 .m 文件和输入。曲面和等高线 PDF 为高分辨率栅格，以避免面片接缝。

先按[选色指南](origin-palettes.md)生成本次面板的计划。参数 planFile 指向选色器的输出 JSON，不能传入保存全稿状态的 paper-colors.json。以下在项目目录执行，按安装位置替换技能目录。重定向请使用 UTF-8。

```powershell
$skill = Join-Path $HOME '.codex/skills/academic-figure-studio'
python "$skill/scripts/select_palette.py" --paper paper-colors.json --key gantry --kind trajectory3d --labels Baseline Predictive Adaptive | Set-Content series.json -Encoding utf8
python "$skill/scripts/select_palette.py" --paper paper-colors.json --kind sequential | Set-Content seq.json -Encoding utf8
```

```matlab
% Add the installed scripts directory to the current MATLAB session first.
xyz = ["Speed (mm/s)" "Payload (kg)" "Median error (mm)"];
plot_spatial("surface","grid.csv",xyz,"seq.json","F05",Limits=[0 5]);
plot_spatial("contour","grid.csv",xyz,"seq.json","F06",Limits=[0 5]);
plot_spatial("trajectory3d","paths.csv",["Travel (mm)" "Offset (mm)" "Height (mm)"], ...
    "series.json","F02",Series="Mode",Order="Time (s)",Equal=true);
```

- `WidthCm` 指定图宽，可选 9、14、19，默认 14，模板高 9 cm。例如在上面的调用中增加 `WidthCm=19` 可生成通宽图。
- 列名逐字匹配，轴名默认取列名，可用 Labels 指定三个带单位的轴名。轨迹必须提供组内唯一、有限的排序值。散点省略 Order。未给 Series 时用 samples 作为唯一角色。保持类别列为文本，检查导入后的名称和单位。
- 规则网格用单个数据表，缺格或重复时先核查。双向场用论文模式的 diverging 计划，指定 Center 和跨越基准的 Limits。双向色标必须在物理基准处为白色。单色线框用 sequential 计划。用 View 指定方位和仰角，用 Equal 设置同量纲空间等比。重开核对标签、图例、投影、遮挡和色限。体数据等值面等其他图型应另写 MATLAB 脚本或选已验证的 Origin 模板。
