# Academic Figure Studio · 学术绘图工作室

**v3.1.0** · [图幅 / A4](#a4) · [安装与部署 / Setup](#setup) · [单图 / Single figure](#single) · [多图工程 / Multi-figure project](#project) · [配色 / Palettes](#palettes)

用 **MATLAB** 做数值与空间图，用 **Origin** 做可编辑的数据图，用 **PPTX** 做框架图、示意图和组版。三条路线共用论文配色与[全局绘图标准](references/figure-standards.md)。v3.1.0 默认把一篇论文的多张 Origin 图放入同一个 OPJU，按数据来源和列用途分 Sheet，必要时自动分卷。

Use **MATLAB** for numerical and spatial plots, **Origin** for editable data graphs and **PPTX** for diagrams and layouts. All three share a manuscript palette and the same publication checks. In v3.1.0, Origin figures share a project and reuse worksheets where possible. Large projects split into ordered volumes when needed.

[图型选择 / Plot selection](references/figure-types.md) · [工作流程 / Workflow](references/figure-workflow.md) · [Origin 引擎 / Native engine](references/origin-native.md) · [MCP 源码 / MCP server](scripts/origin_mcp.py)

<a id="a4"></a>
## A4 版式与字重 · A4 layout and typography

A4 单栏正文有效宽度为 **19 cm**。双栏按目标模板的栏宽和栏间距核对。图宽包含轴标题、图例、色标与留白，组图按整组外框计算。

The A4 single-column text area is **19 cm** wide. For two-column layouts, check the actual column width and gutter. Measure the entire figure or panel group, including labels, legend, color scale and margins.

| 图宽 / Width | 适用位置 / Placement | 模板导出像素 / Pixels at 1200 dpi, 9 cm high |
| --- | --- | --- |
| 9 cm | 双栏中的一栏、并排小图 / One narrow column or side-by-side figures | 4252 × 4252 |
| 14 cm | 中等宽度独立图，默认值 / Medium standalone figure, default | 6614 × 4252 |
| 19 cm | 单栏通宽、双栏跨栏 / Full text width or spanning both columns | 8976 × 4252 |

Origin 在各图的 `recipe` 中设置 `width_cm`，同一 OPJU 可混用三档图宽。MATLAB 的 [plot_spatial](scripts/plot_spatial.m) 使用 `WidthCm=19` 等参数。两者省略图宽时沿用 14 cm，模板高 9 cm。PPTX 按成稿宽度排版。三个出口的坐标轴标题、刻度标签和子图编号分别使用 Times New Roman **10、9、10 pt** 常规字重，轴线保持 1 pt。

Set `width_cm` in each Origin recipe. A single OPJU can contain all three widths. In MATLAB, pass `WidthCm=19` or another listed width to `plot_spatial`. Both templates default to 14 cm wide and 9 cm high. Lay out PPTX figures at their final width. Across all three formats, use regular Times New Roman for axis titles (10 pt), tick labels (9 pt) and panel labels (10 pt). Keep axis lines at 1 pt.

## 独立 Origin 引擎 · Native Origin engine

`academic_origin` 是本地 stdio MCP 服务。Python 负责数据校验、配色、调用桌面 Origin 和检查导出。Origin 原生创建图页、工作簿和矩阵，保存后引擎重开工程核对数据绑定。已解除 EditaPlot 依赖。可选的 [Vivid](https://github.com/yjz211/vivid-illustration-skill) 仅供设计参考。

The local `academic_origin` server exposes ten tools over stdio. Python validates data, selects colors, drives desktop Origin and checks exports. Origin creates native graphs, workbooks and matrices. The engine reopens the saved project to check its data links. EditaPlot is no longer required. Vivid is an optional design reference.

<a id="setup"></a>
## 安装与部署 · Setup

### 1. 安装工作室 · Install the studio

在 Windows PowerShell 中使用 Git 和 Codex CLI。将仓库放在长期保留的位置，以下命令在同一窗口依次执行。只使用 MATLAB 或 PPTX 时可跳过第 2、3 步。

Use Git and the Codex CLI in one Windows PowerShell session. Keep the checkout in a stable location. Steps 2 and 3 are only needed for the Origin integration.

```powershell
git clone https://github.com/XxXx-LIA/academic-figure-studio.git
Set-Location .\academic-figure-studio
$repo = (Get-Location).Path
codex plugin marketplace add .
codex plugin add academic-figure-studio@personal-research-figures
```

已有本地仓库可在仓库根目录运行 `git pull --ff-only`，重新设置 `$repo`，在 Codex 中确认插件版本为 3.1.0。若已配置同名 MCP，先用 `codex mcp get academic_origin` 检查解释器和脚本路径，避免重复注册。

For an existing checkout, run `git pull --ff-only` from its root, set `$repo` there and check that Codex shows plugin version 3.1.0. Inspect an existing server with `codex mcp get academic_origin` before changing its paths.

### 2. 安装 Origin 引擎依赖 · Install engine dependencies

先在当前 Windows 桌面账户中启动已授权的 Origin 或 OriginPro，完成首次启动和授权。以下使用 [uv](https://docs.astral.sh/uv/getting-started/installation/) 创建仓库外的独立环境。本机验证组合为 Windows、Origin 2026 和 64 位 Python 3.12。其他安装请先验证一张小图。

Start a licensed copy of Origin or OriginPro in the interactive Windows session and complete first-run setup. The commands below use uv to create a separate runtime outside the checkout. The local validation setup used Origin 2026 and 64-bit Python 3.12 on Windows. Check one small render on other installations.

| 依赖 / Dependency | 用途 / Purpose |
| --- | --- |
| `originpro`, `OriginExt` | [Origin 桌面自动化 / Desktop automation](https://docs.originlab.com/externalpython/) |
| `numpy`, `pydantic` | 数值处理、网格和参数校验 / Numeric processing, grids and schema validation |
| `Pillow`, `PyMuPDF` | 检查位图和 PDF / Inspect raster and PDF exports |
| `mcp` | 本地工具服务 / Local tool server |

版本见 [requirements-origin.txt](scripts/requirements-origin.txt)。仓库仅提供源码和依赖清单，不附带 Origin、许可证或本机 Python 环境。

The requirements file pins the direct dependencies. Install Origin and the Python environment locally. No licensed software or runtime is bundled.

```powershell
$runtime = Join-Path $HOME '.codex\academic-figure-studio\runtime'
$python = Join-Path $runtime 'Scripts\python.exe'
if (!(Test-Path -LiteralPath $python)) { uv venv --python 3.12 $runtime }
uv pip install --python $python -r "$repo\scripts\requirements-origin.txt"
uv pip check --python $python
```

### 3. 注册 MCP · Register the MCP server

```powershell
$server = Join-Path $repo 'scripts\origin_mcp.py'
codex mcp add academic_origin -- "$python" -B "$server"
codex mcp get academic_origin
```

新开 Codex 会话，要求「调用 `academic_origin` 的 `origin_status`，报告版本和依赖」。预期版本为 `3.1.0`。此检查不启动 Origin。要验证桌面自动化，执行下方单图流程。其他支持 stdio 的客户端可将 `command` 设置为 `$python` 的实际绝对路径，`args` 依次填 `-B` 和 `$server` 的实际绝对路径。无需端口或 API Key。

Open a new session and ask Codex to call `origin_status`. Expect `3.1.0` and a package list. Run a single figure to test desktop automation separately. For other stdio clients, use the absolute interpreter path as `command` and pass `-B` followed by the absolute server script path as `args`. No port or API key is required.

<details>
<summary>其他安装方式 / Other plugin layouts</summary>

**Antigravity** 复制 [插件目录](plugins/academic-figure-studio) 到 `~/.gemini/config/plugins/academic-figure-studio` 或项目的 `.agents/plugins/academic-figure-studio`。独立 Skill 只需复制根目录的 `SKILL.md`、`agents/`、`assets/`、`references/` 和 `scripts/` 到同名技能目录。若只保留副本，将 `$repo` 指向实际含 `scripts/` 的技能目录。

For Antigravity, copy the plugin directory to either location above. For standalone Agent Skills, keep the five root entries together in an `academic-figure-studio` directory. If you use this copy for the MCP, point `$repo` to the skill directory containing `scripts/`.

</details>

<a id="single"></a>
## 从 CSV 到可编辑单图 · Single figure

> 用 $academic-figure-studio 读取 D:/Paper/power.csv。用 Origin 比较 Baseline 和 Adaptive 的功率响应。先核对列名、单位和配色，再生成可编辑工程并复核导出。
>
> Use $academic-figure-studio to compare Baseline and Adaptive power in D:/Paper/power.csv. Verify columns, units and colors, then render in Origin and check the editable project and exports.

输入为本地 UTF-8 CSV，表头唯一，最多 32 MiB、20 万行。Excel 请先核对工作表并另存 CSV。以下是 `origin_plan` 的参数示例，假设表头为 `Time,Baseline,Adaptive`，时间单位为秒，功率单位为 kW。

Use a local UTF-8 CSV with unique headers, up to 32 MiB and 200,000 rows. Export the intended Excel sheet first. This `origin_plan` example assumes seconds and kW. Replace the path, column names and units with yours.

```json
{
  "csv_path": "D:/Paper/power.csv",
  "recipe": {
    "kind": "line",
    "width_cm": 14,
    "x": "Time",
    "y": ["Baseline", "Adaptive"],
    "x_title": "Time (s)",
    "y_title": "Power (kW)",
    "paper": "StudyA",
    "purpose": "Compare power response under the same load"
  }
}
```

| 工具 / Tool | 操作 / Action |
| --- | --- |
| `origin_inspect(csv_path)` | 读取列摘要与 SHA-256 / Inspect headers, summaries and input hash |
| `origin_plan(csv_path, recipe)` | 确认列角色、单位和配色 / Review column roles, units and the selected palette |
| `origin_render` | 传入 `csv_path`、确认的 `recipe`、`confirmed_sha256`、已有目录 `output_parent` 和新目录名 `name` / Supply the reviewed recipe and input hash, an existing parent and an unused child name |
| `origin_preview(folder_path)` | 看缩略图，检查图例与遮挡 / Review the exported preview for overlaps |
| `origin_verify(folder_path)` | 复核文件与上次原生回读记录 / Check files and the saved native readback |
| `origin_revise(folder_path, changes, name)` | 按变化字段另建同级版本 / Rebuild a sibling version with partial recipe changes |

例如 `output_parent` 为 `D:/Paper`，`name` 为 `Response`。输出包含 `figure.opju`、`figure.png`、`figure.tif`、`figure.pdf`、`data.csv`、`recipe.json` 和 `verification.json`。本例图宽为 14 cm，PNG 和 TIF 为 6614 × 4252 px、1200 dpi、24 位 RGB。其他图宽见[图幅表](#a4)。最终按实尺寸检查标签、误差说明和三维遮挡。

For this example, look under `D:/Paper/Response`. Check the PNG and PDF at publication size. A 3D PDF may contain raster elements. After manual edits, review the new export separately. Revision and project assembly rebuild from the CSV and recipe, so they do not preserve manual OPJU edits.

**九种原生图型 / Nine native graph types**

| 研究问题 / Question | `kind` | 数据要求 / Data |
| --- | --- | --- |
| 趋势、局部细节、相关性 / Trend, detail, association | `line`, `detail`, `scatter` | `detail` 另传 `zoom: [start, end]` / Supply an in-range zoom interval |
| 不确定性 / Uncertainty | `error` | `errors` 对应各系列，`uncertainty` 取 `SD`、`SE` 或 `CI half-width` / One symmetric half-width column per series |
| 分类比较、构成 / Categories and composition | `bar`, `stacked` | 唯一类别，堆叠量非负且可加 / Unique categories, additive nonnegative stacks |
| 分布与尾部 / Distribution and tails | `ecdf` | 唯一样本 ID 和原始样本 / Unique IDs and raw observations |
| 三维响应与俯视图 / Surface and plan view | `surface`, `contour` | 等距完整 XYZ 网格，`y` 为单元素列表，指定 `z`、`z_title` / Complete regular XYZ grid, one Y column and a named Z axis |

<details>
<summary>不经 MCP 直接调用引擎 / Use the engine directly without MCP</summary>

从仓库根目录使用第 2 步的解释器运行 Python。`draft` 只做规划。确认单位、数据和配色后再执行最后一行，输出父目录必须存在。

Run Python from the checkout root with the interpreter from step 2. Inspect the plan before uncommenting the final line. The parent directory must already exist.

```python
import sys
sys.path.insert(0, "scripts")
from origin_plan import Recipe
from origin_engine import draft, render

source = "D:/Paper/power.csv"
recipe = Recipe(kind="line", x="Time", y=["Baseline", "Adaptive"],
                x_title="Time (s)", y_title="Power (kW)", paper="StudyA",
                purpose="Compare power response under the same load")
plan = draft(source, recipe)
print(plan)
# render(source, Recipe(**plan["recipe"]), plan["sha256"], "D:/Paper", "Response")
```

</details>

<a id="project"></a>
## 一篇论文一个工程 · Multi-figure project

> 将这篇论文的 Origin 图按图号放入一个 OPJU。响应曲线和局部放大图共用 Data 工作簿的 Response 表。先报告分表和窗口预算，必要时分卷，同时导出每幅图。
>
> Build one OPJU in figure order. Share the Response sheet in Data between the full and zoomed views. Show the window budget first, split only when needed and export each figure.

1. `origin_project_plan(figures, max_windows)` 预览 1–120 张图的分表与分卷，无需启动 Origin。每项使用已有单图输出目录 `folder`，或使用 `csv_path`、`recipe`、`confirmed_sha256`。可指定 `title`、`book` 和 `sheet`。两个图共用一张表时，源数据、所选列和列角色须一致。
2. `origin_capacity(test_windows=31)` 可选。它用临时工程实际建窗、保存并重开。`verified_total` 是已验证的总窗口数，`license_max` 为空表示授权上限未知。图页、工作簿、矩阵簿各占窗口，Sheet 和图层不另计。例如 9 张图、1 本 Data、1 本 Grids 共需 11 个窗口。
3. `origin_project` 在本机按需实测容量并创建新目录。可选的 `max_windows` 只能下调预算。默认只交付工程与清单，`export_figures: true` 另导出各图。首本工作簿的 `Index` 表和 `project.json` 记录图页、来源与分卷。

Plan first with `origin_project_plan`. Each entry accepts either a prior single-figure output folder or a CSV, recipe and confirmed hash. Reuse a sheet for identical sources and column assignments. The optional `origin_capacity` probe gives a verified lower bound on [total project windows](https://docs.originlab.com/quick-help/student-window-limit/). The project builder checks capacity on this machine and respects a lower `max_windows` if supplied. It saves `Paper.opju` or numbered volumes such as `Paper-01.opju`, with an `Index` worksheet and `project.json`. Keep the original inputs for future revisions.

**`origin_project` 参数示例 / Example arguments**
假设已有两个单图结果目录。预规划时只传下面的 `figures` 数组。
This assumes two existing single-figure folders. Pass only the `figures` field to the planning tool.

```json
{
  "figures": [
    {"folder": "D:/Paper/Response", "book": "Data", "sheet": "Response", "title": "Full response"},
    {"folder": "D:/Paper/Zoom", "book": "Data", "sheet": "Response", "title": "Settling detail"}
  ],
  "output_parent": "D:/Paper",
  "name": "Figures",
  "export_figures": true
}
```

### 常见问题 · Troubleshooting

- **找不到工具 / Missing tools** — 检查 `codex mcp get academic_origin` 中的两个绝对路径，确认依赖装在该解释器下，重新开启会话。Check both absolute paths and the interpreter packages, then start a fresh session.
- **状态正常但无法绘图 / Status OK, render fails** — 手动确认桌面 Origin 能新建和保存工程，检查授权提示与输出目录权限。一次运行一个绘图任务。Check desktop activation and write access. Run one job at a time.
- **输入改变或目录重名 / Changed input or existing destination** — 重新检查 CSV、规划并确认哈希，换用新目录名。Reinspect and replan after edits. Use a fresh destination.
- **修改已有工程 / Manual changes** — 重新制图从 CSV 和配方开始，手工修改的 OPJU 需单独保留。Keep manually edited projects separately.

<a id="palettes"></a>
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

## 论文审核联动 · Manuscript review

原有的 `paper-draft-audit` 已迁入[学术论文工作台](https://github.com/XxXx-LIA/academic-manuscript-workbench)。工作台按图号调用本插件的[全局绘图标准](references/figure-standards.md)，核对正文和图件。升级时请用新名称安装绘图插件，并停用旧版同名审核插件。

The original 15-point review skill now lives in the manuscript workbench. It uses this studio’s [figure workflow](references/figure-workflow.md) for artwork checks. Install the renamed studio and retire the old combined plugin when upgrading.
