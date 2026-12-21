# Academic Figure Studio · 学术绘图工作室

**v2.3.0** 将正式制图限定为 MATLAB、Origin 和 PPTX。先确定论文配色和图件证据，再选工具，最后重开原生工程检查图元、数据与导出。

**v2.3.0** uses three production formats. Plan the evidence and manuscript palette first, then reopen each native file and check its objects, data and exports.

| 出口 · Output | 适用场景与交付 | Use and deliverables |
| --- | --- | --- |
| MATLAB | 仿真、统计、三维场和轨迹。交付 FIG、M 脚本、XLSX 和导出图。 | Simulation, statistics, 3D fields and trajectories. Keep the FIG, MATLAB script, plotted workbook and exports. |
| Origin / EditaPlot | 实验数据、谱图和精细排版。保留 OPJU、数据、计划及回读记录。 | Experimental plots, spectra and fine layout. Keep the OPJU, data, render plan and readback. |
| PPTX | 框架、控制图和组版。保留原生对象，定量面板另附源工程。 | Diagrams, control systems and assembly. Preserve editable objects and the source projects of quantitative panels. |

[Vivid](https://github.com/yjz211/vivid-illustration-skill) 仅作可选的图型与设计参考，资源库留在本地。Python 只做选色、数据处理、原生软件自动化与验收。旧版 Python 三维渲染器已由 [MATLAB 脚本](scripts/plot_spatial.m) 接替。现有图可继续使用已有工程和配色文件。

Vivid is an optional design reference. Its assets stay local. Python assists with palettes, data preparation, native application automation and validation. The [MATLAB helper](scripts/plot_spatial.m) replaces the former Python 3D renderer. Existing project and palette files remain usable.

[全局标准 · Standards](references/figure-standards.md) · [制作流程 · Workflow](references/figure-workflow.md) · [图型选择和 MATLAB 示例 · Plot selection and examples](references/figure-types.md)

默认单图 14 × 9 cm，正式 PNG 为 **1200 dpi、24 位 RGB**，约 6614 × 4252 像素。核对原始文件的物理尺寸、位深与通道。PDF 和 PNG 属于导出件，仍需交付可编辑源工程。

The default single figure is 14 × 9 cm. Publication PNGs use **1200 dpi, 24-bit RGB**, approximately 6614 × 4252 pixels. Check original dimensions, bit depth and channels. Include the editable project alongside PDF and PNG exports.

## 本机验证范围 · Local validation scope

- **MATLAB R2026b** 已试画曲面、线框、等高线、三维散点及轨迹，脚本保存并重开 FIG，输出 XLSX、JSON、PDF 与 PNG。运行示例见图型指南。
- **Origin 2026** 通过单独安装的 EditaPlot 做了独立实例连接和三系列折线测试。原始模板通过 verify。另存的 RedPurple 工程重开后，101 行四列共 404 个数值与合成输入一致，并检查了三条曲线的颜色、线宽、字体与导出。测试中虚线设置未保留，三条曲线均为实线。此结果只覆盖本机该模板。其他版本、图型和样式需分别验证。
- **PPTX** 已在 WPS 的 PowerPoint 兼容接口中生成并重开含原生文本、形状与连接线的示意图。目标编辑器不同需重新检查版式。

MATLAB R2026b was tested on surface, wireframe, contour, scatter and trajectory views. On Origin 2026, an isolated EditaPlot run passed verification for a three-series trend chart. A separately styled RedPurple copy retained all 404 synthetic input values after reopening, with plot colors, widths, fonts and exports checked. The requested dash pattern did not persist. All three lines remained solid. Other templates and hosts need their own checks. PPTX editing and reopening were tested through the PowerPoint-compatible WPS interface.

Origin 需要受支持的 Windows 主机、可调用的 Origin 和完整的 EditaPlot 环境。可在 PowerShell 中运行下方命令。助手从已安装技能的配置定位其托管解释器，仅在当前调用期间设置环境。非默认路径可设置 EDITAPLOT_SKILL_DIR。doctor 成功后仍需按 EditaPlot 流程进行实时连接、绘图和验收。

Origin requires a supported Windows host, a working Origin installation and a separate full EditaPlot setup. The optional PowerShell helper locates the managed interpreter for one invocation. Use EDITAPLOT_SKILL_DIR for a custom skill path. Follow the live smoke, render and verification workflow after discovery.

```powershell
& ./scripts/invoke_editaplot.ps1 doctor
```

## Origin 配色库 · Origin palettes

16 套配色，共 164 个色块，保留 Origin 中的名称和从左到右的色序。可直接说「用第 11 套 BlueOrange 画两组对比图」，或「为这三条曲线自动选色，避开上次的第 2、6 套」。

The library preserves the names and original order of 164 swatches across 16 palettes. Try “Use BlueOrange (11) for a two-group comparison” or “Pick colors for three curves, excluding palettes 2 and 6.”

![16 套 Origin 色卡 · All 16 Origin palettes](docs/Origin-16.svg)

[交互色卡 · Download HTML and open locally](docs/Origin-16.html) · [RGB / HEX CSV](docs/Origin-16.csv) · [JSON](assets/origin-palettes.json) · [选色指南 · Palette guide](references/origin-palettes.md)

下载 HTML 后在浏览器打开，点击色块复制 HEX，点击名称复制整套。自动选色会根据图形用途、系列数量和项目代号筛选方案。同一论文共用一个 --paper 文件，按方法名复用颜色和线型。不同论文可共用 --history 记录近期使用的色卡编号。用 `--avoid` 排除近期使用的编号。

Open the downloaded HTML locally. Click a swatch to copy its HEX value or a name to copy the entire palette. Automatic selection uses plot type, series count, and a stable project key. Use one --paper file per manuscript. Share a --history file across manuscripts to rotate eligible palettes. Use `--avoid` to exclude recently used palettes.

在仓库根目录运行以下示例。脚本只依赖 Python 3.9+ 标准库，输出 HEX、RGB 和 MATLAB 矩阵。

Run these examples from the repository root. The selector uses only the Python 3.9+ standard library and returns HEX, RGB, and a MATLAB matrix.

```shell
python scripts/select_palette.py --kind diagram --key studyA --paper paper-colors.json --history recent.json --labels Baseline Adaptive
python scripts/select_palette.py --kind line --paper paper-colors.json --labels Adaptive Baseline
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
用 $academic-figure-studio 参考 Vivid 的布局，在 PPTX 中制作可编辑的控制架构图，沿用论文中的方法色。
Use $academic-figure-studio to build a native PPTX control diagram. Consult Vivid for layout ideas and reuse the paper palette.

用 $academic-figure-studio 将这份 Excel 数据画成 Origin 论文图，保留可编辑工程并检查正式导出。
Use $academic-figure-studio to plot these Excel data in Origin, retain the editable project, and verify the publication export.
```

## 论文审核联动 · Manuscript review

原有的 `paper-draft-audit` 已迁入[学术论文工作台](https://github.com/XxXx-LIA/academic-manuscript-workbench)。工作台按图号调用本插件的[全局绘图标准](references/figure-standards.md)，核对正文和图件。升级时请用新名称安装绘图插件，并停用旧版同名审核插件。

The original 15-point review skill now lives in the manuscript workbench. It uses this studio’s [figure workflow](references/figure-workflow.md) for artwork checks. Install the renamed studio and retire the old combined plugin when upgrading.
