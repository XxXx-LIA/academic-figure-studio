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

## 选色与复用

- 新项目先按图意选择色卡。用户指定的编号、名称、色序优先；已有论文优先沿用同一方法或工况的颜色。无指定时按项目和图组主题选择不同组合，参考近期无关图组所用编号，用 `--avoid` 避免连续重复。同一变量的可比图继承完整映射，禁止为了换色打乱已有对应。新增系列只补色，保持旧色。
- 相对本 Skill 根目录执行下列命令。脚本仅用 Python 标准库，返回名称、HEX、RGB 和 MATLAB 矩阵。无 Python 时按 JSON 手动取色。用稳定的项目代号与图组主题作为 key；同组别用时间戳或每幅图的序号作 key。把选定编号、顺序、系列对应和反转情况记入项目绘图脚本或已有的制图计划。
- `series` 为分类对比，`diagram` 为架构模块，`ordered` 为有序阶段，`sequential` 为单向连续量，`diverging` 为围绕有意义基准的双向量。分类图按实际系列数传 count。系列过多时增加线型、标记或分面。连续色标默认用完整色列，在色块间插值时保留端点，双向图对齐实际基准。9、10、15 在原图中亮色在前，只有明确需要时才反转并记录。
- 白底细线优先用深色，浅色做填充、区间或配深色描边，检查近似色、灰度和色觉差异。若对比不足，换用同卡较深色或其他合适卡。默认不采用彩虹强度图。

```text
python scripts/select_palette.py --kind series --count 3 --key projectA-methods --avoid 2 6
python scripts/select_palette.py --palette 11 --kind diverging
python scripts/select_palette.py --palette "Unfinish Poem10" --kind diagram --count 3
```

## 应用到五条路线

- Origin / EditaPlot：按同名原生颜色列表或逐系列 RGB 应用。仅在当前 EditaPlot 模板确实支持时传入精确颜色（例如支持自定义样式的 XPS）。个人编号不能充当内置 palette_id。若引擎不支持，保留已验证的原始计划与工程，在可编辑工程副本中用 Origin 设置颜色、保存并重新导出，回读实际系列颜色。无法落实时列出未应用项。保留固定语义图的配色约束。
- MATLAB 使用返回的矩阵设置 colororder、曲线 Color 或 colormap。Python / Vivid 在项目绘图代码内显式设置系列色或色标，并核对模板是否覆盖。PowerPoint / SVG 用实际 RGB 或 HEX 设置对象颜色。imagegen 传入色卡名称及具体色值作为参考，精确标注另用可编辑对象完成；生成式位图不承诺逐像素匹配。
