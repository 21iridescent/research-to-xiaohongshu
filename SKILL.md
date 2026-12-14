---
name: research-to-xiaohongshu
description: >-
  将一手技术材料（X 推文、项目主页、论文/技术报告、GitHub 源码、评测榜单或行业多源专题）制作成小红书高密度编辑部图文卡片（3:4 竖版 1170×1560 PNG）与去 AI 味配套文案。
  覆盖一手溯源台账（research_report.md）、4 套按题材匹配的编辑部视觉体系、SVG 数据图/表格/原图实证排版、3× 渲染溢出巡检，以及严格校验小红书 20 字加权标题与 1000 字正文上限的发布物料。
  当用户发来推文、论文、源码仓库、长文报告、基准榜单或专题思路，并要求做小红书图文卡片或深度拆解材料时使用。
version: 1.0.0
author: 21iridescent
license: MIT
---

# /research-to-xiaohongshu — 深度研究转小红书编辑部图文

把一手技术研究、源码拆解、评测实验或行业专题，做成可溯源、高信息密度、去模板化的小红书图文卡片（3:4 竖版，1170×1560 PNG）与自然克制的配套文案。

## 用法

```text
/research-to-xiaohongshu <输入源或选题> [--pages <页数>] [--style zine|monograph|darkroom|film] [--slug <目录名>]
```

- `<输入源或选题>`：X/Twitter 推文链接、项目主页/技术博客、论文 PDF/arXiv、GitHub 仓库/本地代码、长文报告或行业研究命题（支持多源组合）。
- `--pages`：可选，目标页数。默认单篇论文/源码/基准 **10–13 页**，多公司/多论文全景专题 **13–17 页**（严格 ≤ 18 页小红书上限）。
- `--style`：可选，视觉体系（`zine` / `monograph` / `darkroom` / `film`）；省略时按题材自动匹配。
- `--slug`：可选，输出目录前缀，最终输出至 `{slug}-xiaohongshu/`（英文短横线命名，如 `codex-memories-xiaohongshu/`）。

---

## 执行流程

按顺序完成 6 个阶段；每阶段满足**完成标准**后再进入下一阶段。后文 `<SKILL_DIR>` 指本 `SKILL.md` 文件所在的目录，调用脚本时一律基于 `<SKILL_DIR>` 解析绝对路径，不假设当前工作目录。

### Step 1：一手溯源与研究台账（`research_report.md`）

**先读参考**：[`references/research-ledger.md`](./references/research-ledger.md)（一手信源优先级、台账字段、实景素材采集规范）。

1. **穿透二手转述，直抵一手信源**：沿链接追到原始 X 推文、官方博客/交互榜单源码（如 `data.js`）、论文原文/附录、GitHub 仓库（锁定 Commit SHA 与精确文件路径/行号）或官网实拍。
2. **建立事实与数据台账**：创建 `{slug}-xiaohongshu/`，写入 `research_report.md` 作为全套物料的**唯一事实来源（SSOT）**，完整沉淀：
   - 一手链接、发布时间、作者/机构与版本或 Commit 基线；
   - 完整量化对比表、指标口径、公式定义、对照组/消融数据与统计边界（如置信区间、样本量、成本牌价）；
   - 反常识发现、失败案例/原始日志摘录、防作弊机制与作者披露的局限性。
3. **采集一手实证视觉素材**（题材具备强视觉证据时执行）：将原推截图、实验演示/游戏实景帧、官网实拍或官方架构图保存到 `{slug}-xiaohongshu/` 或 `{slug}-xiaohongshu/assets/`，并核验图片清晰无残缺。

**完成标准**：`{slug}-xiaohongshu/research_report.md` 已落盘，所有核心结论、数字、引文、代码路径均有一手出处，且待嵌入的本地图片文件均存在且可读。

---

### Step 2：选题切角、叙事弧线与分镜规划

1. **锁定核心命题与主标题**：提炼全篇唯一主线，使**封面主标题**与**小红书默认发布标题**对齐核心钩子；用验证脚本预先校验默认标题的小红书加权字数严格 `≤ 20.0`：
   ```bash
   python3 "<SKILL_DIR>/scripts/validate_deck.py" --title "候选标题"
   ```
2. **切分 2–3 个叙事模块（Part A / B / C 或 I / II / III）**，用于封面路线图与顶栏导览：
   - 基准/实验类：`成绩单与现场` → `评测口径与核心机制` → `翻车取证/防作弊/工程复现`
   - 源码/报告类：`核心判断与架构变化` → `关键工程管线` → `闭环治理与抄作业铁律`
   - 行业全景类：`宏观反差与实拍` → `底层分层/商业物种` → `数据验证与行动坐标`
3. **选定视觉体系**（未通过 `--style` 指定时，按 [`references/visual-systems.md`](./references/visual-systems.md) 第一节选型表匹配 `zine` / `monograph` / `darkroom` / `film`）。
4. **编排逐页分镜**：
   - **P01 封面**：主标题 + 1 个视觉锚点（头图数据图 / 架构对比图 / 全出血实景对比图 / 问答式目录）+ 3 格核心 KPI 条 + Part 路线图。
   - **P02 现场/定调页**：放原推截图+大白话翻译，或交代核心问题与基准对照框架。
   - **P03–P(N-1) 实证展开页**：每页聚焦 1 个明确论断（立场句或 `痛点问句？工程解法`）；**相邻两页切换视觉形态**（SVG 数据图 / 架构流程 SVG / Booktabs 数据表 / 双栏对照 / 实景截图 / 时间轴日志），保持版面呼吸与节奏变化。
   - **PN 收尾页**：提炼 5–6 条可直接照抄的工程铁律或 Quickstart，并列出一手开源地址与复现入口（页脚标 `END`）。

**完成标准**：已确定页数、视觉体系、封面/发布主标题（权重 `≤ 20.0`），以及每一页的 Part 归属、论断标题、主视觉类型与引用的台账数据项。

---

### Step 3：生成编辑部图文 H5（`cover.html`）

**先读参考**：[`references/visual-systems.md`](./references/visual-systems.md)（4 套视觉体系的完整色板、字阶、组件骨架、SVG 数据图与排版规范）。

编写 `{slug}-xiaohongshu/cover.html`，严守跨风格硬约束：
- **画布与排版**：每页固定 `.page { width: 390px; height: 520px; overflow: hidden; display: flex; flex-direction: column; }`；全局 `font-variant-numeric: tabular-nums`；加载对应 Google Fonts（`Noto Sans SC` / `Noto Serif SC` + `Inter` + `JetBrains Mono`）并配系统字体回退。
- **事实零漂移**：卡片上每一个数字、模型名、代码路径、公式与引文必须与 `research_report.md` 完全一致，P01 封面 `<h1>` 文本与 `xiaohongshu_copy.md` 的「封面主标题」一致。
- **数学精确的 SVG 图表**：所有柱状图、散点前沿图、折线图、误差棒均按真实数据比例换算坐标，标明基线/参考线与直接数据标签，提前用引导线错开密集标签。
- **移动端可读性与页脚导引**：每页内容区用 `flex: 1; min-height: 0;` 自适应，主视觉与底栏留出呼吸间距；页脚左侧写精确数据源/代码出处，右侧写下页悬念导引（`XX 下页看点 →`）。
- **单页预览脚本**：在 `</body>` 前保留 `?p=N` 单页切换脚本。

**完成标准**：`{slug}-xiaohongshu/cover.html` 包含全部 `N` 页 `.page`，所有本地图片 `src` 相对路径有效，所有数据可回溯至 `research_report.md`。

---

### Step 4：3× 高清渲染 + DOM/Flex/SVG 溢出审计 + 逐页视觉巡检

优先使用自包含 CLI 脚本完成渲染与排版审计；若本地未装 Node `playwright` 包，则回退到 Playwright MCP：

- **方式 A（推荐，全平台通用 CLI）**：
  ```bash
  node "<SKILL_DIR>/scripts/render_cards.mjs" "{ABSOLUTE_OUTPUT_DIR}"
  ```
  脚本内置零配置静态服务（自动绑定 `127.0.0.1` 空闲端口，渲染结束自动关停），在 `390×520 @3x` 下导出 `1170×1560` PNG，并逐页审计整页溢出、`.visual / .body-col` Flexbox 内部挤压碰撞、底栏裁切、断图及 SVG 文本越界/重叠。
- **方式 B（Playwright MCP 回退）**：
  在空闲端口以守护任务启动 `python3 -m http.server <PORT> --directory "{ABSOLUTE_OUTPUT_DIR}"`，用 Playwright MCP 导航到将绝对目录经 `encodeURIComponent` 编码后的 `http://127.0.0.1:<PORT>/cover.html?out=<ENCODED_DIR>`，调用 `browser_run_code_unsafe` 运行 [`scripts/render_audit_snippet.js`](./scripts/render_audit_snippet.js)，截图完成后关闭该守护服务任务。

**强制逐页视觉巡检**：查看生成的 PNG（15 页及以内全部逐张过目；更长时至少全检封面、所有图表/表格/实景页、收尾页及所有触发 `NEEDS_FIX` / `WARN_SVG` 的页面），排查底栏挤压、散点标注重叠、中英混排孤字换行与图片裁切。发现任何瑕疵立即修改 `cover.html` 并重渲，直至审计报告为 `OK` 且视觉无缺陷。

**完成标准**：全部 `N` 张 `xiaohongshu_page_*.png` 分辨率均为 `1170×1560`，审计状态 `OK`（0 溢出、0 内部碰撞、0 断图、0 SVG 标注重叠），人工视觉巡检通过。

---

### Step 5：撰写小红书文案与自然语感润色（`xiaohongshu_copy.md`）

**先读参考**：[`references/copywriting-guide.md`](./references/copywriting-guide.md)（标题切角公式、正文四步叙事弧、标准 Markdown 结构与自然语感守则）。若当前环境同时安装了 `humanizer-zh` skill，一并读取其编辑约束作为终审标准。

按规范写入 `{slug}-xiaohongshu/xiaohongshu_copy.md`：
1. **标题区**：提供**封面主标题**（与 `cover.html` P01 `<h1>` 一致）、**默认发布标题**（严格 `≤ 20.0` 加权字数）及 **4–6 条不同切角的备选标题**（每条附脚本核验后的精确权重与切角说明）。
2. **正文区**：4–6 段连贯自然段（纯段落叙述），开场直给反常识事实或具体现场，中段按“实验口径 → 核心量化结果与反转 → 现场案例或机制细节 → 边界判断与翻图导引”展开。
3. **标签区**：6–8 个高相关精准标签（如 `#AIAgent #大模型评测 #AI工程 #开源项目`）。
4. **自然语感润色与事实回校**：用平实利落的工程师口吻直述事实与因果，逐项回校 `research_report.md` 中的数字、限定条件与归因边界，确保**正文 + 换行 + 标签总字符数严格 `≤ 1,000` 字**。

**完成标准**：`xiaohongshu_copy.md` 落盘，完成语感润色与事实核对。

---

### Step 6：自动化终检与交付

运行确定性校验脚本，必须全部项 **PASS（退出码 0）**：

```bash
python3 "<SKILL_DIR>/scripts/validate_deck.py" "{ABSOLUTE_OUTPUT_DIR}"
```

校验覆盖：`research_report.md` 存在性、`cover.html` 页数与 PNG 数量一致、本地图片无断链、每张 PNG 尺寸为 `1170×1560`、封面主标题与 `cover.html` 封面 `<h1>` 一致、全部发布标题加权字数 `≤ 20.0` 且标注权重精确匹配、正文+标签总字数 `≤ 1,000`、无残留草稿标记。

校验全绿后向用户交付：输出目录路径、视觉体系与总页数、默认发布标题（含实测权重）、正文总字数，以及逐页内容速览。

---

## 输出目录结构

```text
{slug}-xiaohongshu/
├── research_report.md       # 一手研究拆解台账（唯一事实来源）
├── cover.html               # 390×520 编辑部图文 H5 源文件（含 ?p=N 单页预览）
├── assets/                  # 可选：原推截图、实景帧、官网实拍、官方原理图
├── xiaohongshu_page_1.png   # 1170×1560 高清渲染图（封面）
├── ...
├── xiaohongshu_page_N.png   # 1170×1560 高清渲染图（收尾）
└── xiaohongshu_copy.md      # 标题方案 + 自然语感正文（≤1000字）+ 标签
```
