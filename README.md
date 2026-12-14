# Paper Draft Audit · 科研制图与论文初稿审核

一套面向论文的科研制图和初稿审核插件。按同一份个人绘图标准制作、修改和验收图件，并按原有十五项标准审核论文。

A research figure and manuscript review plugin. It uses one personal figure standard for production, revision, and export checks, alongside the original 15-point manuscript checklist.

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

## 安装与使用 · Installation and usage

在克隆或解压后的仓库根目录运行以下命令安装 Codex 插件。

From the root of a cloned or extracted copy of this repository, run the following commands to install the Codex plugin.

```shell
codex plugin marketplace add .
codex plugin add paper-draft-audit@personal-research-figures
```

对于 **Antigravity**，本仓库已提供原生插件清单 `plugins/paper-draft-audit/plugin.json`（与 Codex 的 `.codex-plugin/plugin.json` 共存）。将 `plugins/paper-draft-audit/` 目录复制到 `~/.gemini/config/plugins/paper-draft-audit`（全局生效）或项目根目录的 `.agents/plugins/paper-draft-audit` 即可直接作为原生插件启用。

For **Antigravity**, a native `plugins/paper-draft-audit/plugin.json` manifest is included alongside `.codex-plugin/plugin.json`. Copy `plugins/paper-draft-audit/` to `~/.gemini/config/plugins/paper-draft-audit` (global) or `.agents/plugins/paper-draft-audit` (workspace) to enable it as a native plugin.

也可以将根目录的 `SKILL.md`、`references/`、`assets/` 和 `agents/` 复制到支持 Agent Skills 的应用的 `paper-draft-audit` 目录。插件版和独立 Skill 版包含相同规则。

For standalone use, copy the root `SKILL.md`, `references/`, `assets/`, and `agents/` into a `paper-draft-audit` folder in an application that supports Agent Skills. Both layouts carry the same rules.

```text
用 $paper-draft-audit 调用 Vivid，根据我的控制策略制作两版架构图，选定后导出可编辑 PPTX 和 SVG。
Use $paper-draft-audit with Vivid to propose two control diagrams, then export the selected design as editable PPTX and SVG.

用 $paper-draft-audit 将这份 Excel 数据画成 Origin 论文图，保留可编辑工程并检查正式导出。
Use $paper-draft-audit to plot these Excel data in Origin, retain the editable project, and verify the publication export.

用 $paper-draft-audit 审核这份论文初稿，给出位置、证据和修改建议。
Use $paper-draft-audit to review this manuscript and report locations, evidence, and suggested revisions.
```

审核规则可独立阅读。实际制图依赖所选后端。Origin 需要 Windows、Origin/OriginPro 和已安装且通过环境检查的 EditaPlot；生图需要宿主提供 imagegen 工具。仅有内嵌图时，源文件规格标为材料不足。

The review rules can be read independently. Figure production requires the selected backend. Origin requires Windows, Origin/OriginPro, and an installed EditaPlot setup that passes its environment checks. Image generation requires the host's imagegen tool. With embedded figures alone, source export settings are marked as insufficiently evidenced.

## 检查范围 · Checklist

| # | 中文 | English |
| --- | --- | --- |
| 01 | 公式变量首次定义 | Definitions of symbols at first use |
| 02 | 缩写首次给出全称 | Expansion of abbreviations at first use |
| 03 | 摘要中的具体应用场景 | Concrete application context in the abstract |
| 04 | 引言中的研究缺口与贡献 | Research gap and contributions in the introduction |
| 05 | 实验是否支持主张且组织清晰 | Alignment and organization of experiments |
| 06 | 结果解释、分析与适用边界 | Interpretation of results and scope of claims |
| 07 | 图形风格、可读性与图例 | Figure consistency, readability, and legends |
| 08 | 单位、量纲与数字排版 | Units, dimensions, and numerical typography |
| 09 | 多式共用编号与公式结构 | Grouped equations, numbering, and structure |
| 10 | 上下标及图文符号一致 | Consistent notation across text, equations, and figures |
| 11 | 参考文献格式与出版元数据 | Reference formatting and publication metadata |
| 12 | 引用是否支持具体论断和 gap | Support for claims and research gaps from citations |
| 13 | 标题、子图标识与图注 | Headings, subfigure labels, and captions |
| 14 | 多余连字符、套话与表达冗余 | Unnecessary hyphenation, stock phrases, and redundancy |
| 15 | 叙述时态与时间逻辑 | Verb tense and temporal consistency |

## 文件 · Files

- [SKILL.md](SKILL.md) · 统一入口 / Main entry point
- [全局绘图标准 / Global figure standard](references/figure-standards.md)
- [科研图制作流程 / Figure production workflow](references/figure-workflow.md)
- [十五项个人标准 / Personal 15-point checklist](references/personal-standards.md)
- [审核报告模板 / Audit report template](assets/audit-report-template.md)
- [Codex 插件清单 / Codex plugin manifest](plugins/paper-draft-audit/.codex-plugin/plugin.json)
- [Antigravity 插件清单 / Antigravity plugin manifest](plugins/paper-draft-audit/plugin.json)
