# Academic Figure Studio · 学术绘图工作室

五条制图路线共用一份全局标准，支持图集规划、制作、修改和出版验收。

Five figure workflows share a single standard for planning, production, revision, and publication checks.

## 制图路线 · Figure workflows

| 中文 | English |
| --- | --- |
| **PowerPoint**：可编辑装置图、流程图和机制示意图。 | **PowerPoint**: Editable apparatus, process, and mechanism diagrams. |
| **MATLAB**：定量图，保留绘图脚本、实际数据和可编辑源图。 | **MATLAB**: Quantitative plots with scripts, plotted data, and editable figures. |
| **Origin / EditaPlot**：通过已安装的 EditaPlot 调用 Origin，保留可编辑 `.opju`、实际绘图数据和计划。 | **Origin / EditaPlot**: Run the installed EditaPlot workflow with Origin and retain the editable `.opju`, plotted data, and plan. |
| **imagegen**：生成科研概念插图，必要时组合可编辑标注。 | **imagegen**: Generate research concept illustrations and add editable annotations where useful. |
| **Vivid Illustration**：模板选图、Python 数据图、SVG 架构图、可编辑 PPTX 与整篇图集规划。 | **Vivid Illustration**: Template selection, Python plots, SVG architecture diagrams, editable PPTX, and manuscript-wide figure planning. |
| **混合组图**：逐面板选择工具，保留各自源文件。 | **Mixed figures**: Choose the tool per panel and retain the corresponding source files. |

所有路线共用 [全局绘图标准](references/figure-standards.md)。正式论文 PNG 默认 **1200 dpi、24 位彩色（8 位/通道 RGB，无 Alpha）**。使用原始 PNG 核验实际像素尺寸、分辨率元数据和颜色类型。

All routes share the [global figure standard](references/figure-standards.md). The default for publication PNGs is **1200 dpi in 24-bit color (8 bits per RGB channel, no alpha)**. Check pixel dimensions, resolution metadata, and color type against the original PNG.

第五条路线调用单独安装的 [Vivid Illustration](https://github.com/yjz211/vivid-illustration-skill)。本仓库仅提供调用规则。Vivid 的模板和运行环境由用户在本地配置，图件沿用本插件的全局标准。

The fifth workflow calls a separately installed [Vivid Illustration](https://github.com/yjz211/vivid-illustration-skill). Its assets and runtime stay local. The same global figure standard applies to its outputs.

## Origin 配色库 · Origin palettes

16 套配色，共 164 个色块，保留 Origin 中的名称和从左到右的色序。可直接说「用第 11 套 BlueOrange 画两组对比图」，或「为这三条曲线自动选色，避开上次的第 2、6 套」。

The library preserves the names and original order of 164 swatches across 16 palettes. Try “Use BlueOrange (11) for a two-group comparison” or “Pick colors for three curves, excluding palettes 2 and 6.”

![16 套 Origin 色卡 · All 16 Origin palettes](docs/Origin-16.svg)

[交互色卡 · Download HTML and open locally](docs/Origin-16.html) · [RGB / HEX CSV](docs/Origin-16.csv) · [JSON](assets/origin-palettes.json) · [选色指南 · Palette guide](references/origin-palettes.md)

下载 HTML 后在浏览器打开，点击色块复制 HEX，点击名称复制整套。自动选色会根据图形用途、系列数量和项目代号筛选方案。不同图组可换代号；同一论文中已有的方法和工况沿用已记录的颜色映射。用 `--avoid` 排除近期使用的编号。

Open the downloaded HTML locally. Click a swatch to copy its HEX value or a name to copy the entire palette. Automatic selection uses plot type, series count, and a stable project key. Reuse saved method-to-color mappings for related figures. Use `--avoid` to exclude recently used palettes.

在仓库根目录运行以下示例。脚本只依赖 Python 3 标准库，输出 HEX、RGB 和 MATLAB 矩阵。

Run these examples from the repository root. The selector uses only the Python 3 standard library and returns HEX, RGB, and a MATLAB matrix.

```shell
python scripts/select_palette.py --kind series --count 3 --key studyA-methods --avoid 2 6
python scripts/select_palette.py --kind diverging --palette BlueOrange
python scripts/select_palette.py --kind sequential --palette 9 --reverse
```

## 安装与使用 · Installation and usage

在克隆或解压后的仓库根目录运行以下命令安装 Codex 插件。

From the root of a cloned or extracted copy of this repository, run the following commands to install the Codex plugin.

```shell
codex plugin marketplace add .
codex plugin add academic-figure-studio@personal-research-figures
```

对于 **Antigravity**，本仓库已提供原生插件清单 `plugins/academic-figure-studio/plugin.json`（与 Codex 的 `.codex-plugin/plugin.json` 共存）。将 `plugins/academic-figure-studio/` 目录复制到 `~/.gemini/config/plugins/academic-figure-studio`（全局生效）或项目根目录的 `.agents/plugins/academic-figure-studio` 即可直接作为原生插件启用。

For **Antigravity**, a native `plugins/academic-figure-studio/plugin.json` manifest is included alongside `.codex-plugin/plugin.json`. Copy `plugins/academic-figure-studio/` to `~/.gemini/config/plugins/academic-figure-studio` (global) or `.agents/plugins/academic-figure-studio` (workspace) to enable it as a native plugin.

也可以将根目录的 `SKILL.md`、`references/`、`assets/`、`scripts/` 和 `agents/` 复制到支持 Agent Skills 的应用的 `academic-figure-studio` 目录。插件版和独立 Skill 版包含相同规则。

For standalone use, copy the root `SKILL.md`, `references/`, `assets/`, `scripts/`, and `agents/` into an `academic-figure-studio` folder in an application that supports Agent Skills. Both layouts carry the same rules.

```text
用 $academic-figure-studio 调用 Vivid，根据我的控制策略制作两版架构图，选定后导出可编辑 PPTX 和 SVG。
Use $academic-figure-studio with Vivid to propose two control diagrams, then export the selected design as editable PPTX and SVG.

用 $academic-figure-studio 将这份 Excel 数据画成 Origin 论文图，保留可编辑工程并检查正式导出。
Use $academic-figure-studio to plot these Excel data in Origin, retain the editable project, and verify the publication export.
```

## 论文审核联动 · Manuscript review

原有的 `paper-draft-audit` 已迁入[学术论文工作台](https://github.com/XxXx-LIA/academic-manuscript-workbench)。工作台按图号调用本插件的[全局绘图标准](references/figure-standards.md)，核对正文和图件。升级时请用新名称安装绘图插件，并停用旧版同名审核插件。

The original 15-point review skill now lives in the manuscript workbench. It uses this studio’s [figure workflow](references/figure-workflow.md) for artwork checks. Install the renamed studio and retire the old combined plugin when upgrading.
