# Origin 个人色卡

[原始色表](../assets/origin-palettes.json)按 Origin 截图编号 1–16，保留每行从左到右的精确 HEX。可直接按名称、编号或“第几套”指定。每个色块均已与同名 Origin 主题核对。下列分组是选用建议，不是色觉安全认证。

| 编号 | Origin 名称 | 建议 |
|---|---|---|
| 1 | RainbowGray-13c | 指定时用于分类选色，避免用作数值强度 |
| 2 | The Fig Cheese10 | 酒红、金、墨绿，方法分组与对比 |
| 3 | Unfinish Poem10 | 柔和红蓝，分组、结构图、浅色填充 |
| 4 | Everlasting life force10 | 玫红到浅绿，有序阶段，加标记区分 |
| 5 | Miffy's Palette10 | 橙蓝绿对照，适合少量主系列 |
| 6 | Going with the Flow10 | 深灰蓝到青，强度或层级 |
| 7 | Rose on the Ruins10 | 灰与暗红，基线与重点、偏差 |
| 8 | Fire | 暗红到黄，能量或强度 |
| 9 | Viridis | 黄到紫，标量场 |
| 10 | Plasma | 黄到深蓝，标量场 |
| 11 | BlueOrange | 青橙双向偏差或两组对照 |
| 12 | Warming | 蓝红双向偏差、冷暖变化 |
| 13 | RedPurple | 多色列表，按原色抽取，避免用作数值强度 |
| 14 | RainbowGray-7c | 指定时用于分类选色 |
| 15 | Inferno | 浅黄到近黑，标量场 |
| 16 | Carpet of Autumn Gold-10c | 橄榄绿到金棕，阶段、分组、示意图 |

## 全稿选色与记忆

所有新图、改图和混合面板都先做选色。先查已有项目配色文件、图例和参数卡。审图只核验，不写文件。仅改尺寸、文字或复现原图时核对并沿用原有颜色。照片、实测图像和规范规定的信号色保持原义，只给标注和图例分配颜色。已有论文的指定色优先，不能自动重抽替换；无法用下列助手准确表达时在项目计划里直接登记并维护原映射。

1. 在论文目录维护一份 `paper-colors.json`，使用稳定的项目代号。优先一次登记全稿要比较的算法与工况，图例简称先统一，跨图只按名称取值。新论文用 `--key`，已有论文直接用同一 `--paper`。全篇共享一张主卡，含框架图、技术路线、概念插图、补图、二维与三维结果图。不同论文各用自己的文件；独立单图也先以稳定主题作 key。
2. 默认在同一可写的项目集合目录复用 `--history` 指定的近期色卡 JSON，自动优先用未用过或最久未用的合格卡。只记编号，不记论文信息。无共享路径时用项目键稳定选择，可用 `--avoid` 排除近期卡，不能保证跨目录不重复。论文内不同主题用 `--group` 轮换同卡辅助强调色，仅用于不代表算法的分区、标题线或注释。已经绑定的方法优先。串行更新同一文件。
3. 每个面板先调用[脚本](../scripts/select_palette.py)，读取实际计划再绘图。相对技能目录的示例如下。文件参数替换为项目绝对路径，保存在项目中。选择器仅依赖 Python 3.9+ 标准库。无 Python 时从 JSON 取色并在项目计划手工维护映射，注明未做数值检测。

```text
python scripts/select_palette.py --paper paper-colors.json --key gantry --history ../recent-palettes.json --kind diagram --labels Baseline Predictive Adaptive --group architecture
python scripts/select_palette.py --paper paper-colors.json --kind line --labels Adaptive Baseline --group response
python scripts/select_palette.py --paper paper-colors.json --kind bar --labels Baseline Predictive Adaptive
python scripts/select_palette.py --paper paper-colors.json --kind sequential
python scripts/select_palette.py --kind series --count 3 --key standalone --avoid 2 6
python scripts/select_palette.py --palette 11 --kind diverging
```

4. `roles` 和 `hex` 为精确描边、数据线和标记色，`styles` 为同名线型与标记，`fill` 为同色白底混合的填充。line、series、scatter、trajectory3d、scatter3d 用原色。bar、fill、diagram、illustration 分别混白 48%、55%、84%、76%，加原色轮廓、深色文字和直接标签。框架中的算法框与对应曲线同色；共用输入、输出和一般连线用中性灰，避免给每个技术模块占一个新系列。禁止以浅填充单独承担区分任务。新增角色只追加，不改变原有角色。卡内容量不足时保留旧色，用分面、工况线型或符号作为第二维编码。
5. `sequential` 为单向量，`ordered` 为有序级别，`diverging` 仅用于有物理基准的双向量。论文模式从同卡提取锚色派生明度序列，双向色标含白色基准，单色卡可配中性灰一侧。连续色标只用于数值，标注量、单位、方向与极值。可比图共用色限；在脚本或参数卡固定数值范围与基准。分类色和连续值须用不同图例。非论文模式可用 --palette 精确读取原始色序，9、10、15 保持亮色在前。反向时显式记录 --reverse。
6. 只读审核时对照成图检查角色、箭头、线型、填充、文本与图例。交付时记录主卡、例外、未通过项及所用辅助编码。从 Vivid 借鉴构图时也要复用本稿色卡与角色。

## 检测口径

- 从原色组合中排除白底对比度低于 3:1 的细线色，比较组合中最难区分的一对。结合普通 RGB 距离、线性亮度转回 8 位灰度的差值、[Machado 等人模型的两组矩阵](https://raw.githubusercontent.com/njsmith/colorspacious/master/colorspacious/cvd.py)在红色盲和绿色盲端点的模拟结果选取。模拟先转换为线性 sRGB，再乘矩阵并限幅、编码。RGB 欧氏距离用于初筛。
- `check` 和 `fill_check` 返回最小对比度、灰度和模拟色值。默认筛查参考为灰度差 10、模拟 RGB 距离 30、普通 RGB 距离 40。多个离散色的任意一对不足时看 warnings，增加形状、线型、文字或分面并复核。连续色阶相邻颜色可接近，应检查单调方向、拐点、零线和色标，不能直接套分类阈值。阈值是工作室启发式规则，不构成期刊要求或无障碍认证。仍需看最终出版尺寸的实际渲染。
- 优先从可区分的组合中轮换，自动候选随图型与数量变化。论文初选至少预留三种线色。没有完全通过的组合时提示近似色，无法满足白底对比或数量时停止，不能暗中循环颜色。16 套均保留，指定卡仍受线色检查。精确原色清单见 JSON。

## 应用到三个出口

- Origin / EditaPlot：按同名原生颜色列表或逐系列 RGB 应用。仅在当前 EditaPlot 模板确实支持时传入精确颜色（例如支持自定义样式的 XPS）。个人编号不能充当内置 palette_id。若引擎不支持，保留已验证的原始计划与工程，在可编辑工程副本中用 Origin 设置颜色、保存并重新导出，回读实际系列颜色。无法落实时列出未应用项。保留固定语义图的配色约束。
- MATLAB 使用选色结果中的矩阵设置 colororder、单条曲线 Color 或 colormap。使用[三维脚本](figure-types.md)时传入本次选色输出 JSON。分类结果的 series 数组保存原始名称和从零开始的全稿索引，按名称匹配曲线，避免含空格或连字符的键在 MATLAB 中被改名。
- PPTX 在原生对象上指定 RGB，标题线、箭头和算法模块描边复用相应原色，浅填充配深色文字。重新打开并核对主题色替换。
