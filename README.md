# Research to 小红书 (`research-to-xiaohongshu`)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-Claude_Code_%7C_Antigravity_%7C_Codex_%7C_Cursor-1849C6)](https://skills.sh/)
[![Canvas](https://img.shields.io/badge/Ratio-3%3A4_(1170%C3%971560)-0F6E61)](#四套编辑部视觉体系)

> 将一手技术材料（X 推文、论文 / 技术报告、GitHub 源码、评测榜单、行业多源专题）转化为**可溯源、高信息密度、去 AI 味的小红书编辑部图文卡片（3:4 竖版 `1170×1560` PNG）+ 严守平台字数红线的配套文案**。

作为 [`youtube-to-xiaohongshu`](https://github.com/21iridescent/youtube-note-skill) 的深度研究进化版，本 Skill 不再局限于单一播客字幕与便签纸模板，而是引入**「一手事实台账 → 4 套编辑部视觉体系 → 数学精确 SVG 图表/表格/实景排版 → 3× 渲染溢出自动巡检 → 标题加权与正文硬校验」**的完整出版级工作流。

---

## 四套编辑部视觉体系

Skill 会根据输入题材自动匹配最契合的视觉语言（也可通过 `--style` 手动指定）：

### 1. `zine` · 硬核打印 / 数据简报风
适用：**基准榜单、GPU / Infra 实测、多公司技术全景**（暖米白点阵纸 + 硬偏移阴影图框 + 黑底反白标签 + 精确散点/柱状前沿图）

<table>
  <tr>
    <td width="50%">
      <img src="assets/zine-cover.png" alt="zine 封面示例" width="100%">
      <p align="center"><sub>封面页 · 核心柱图 + 3 格 KPI + 模块路线图</sub></p>
    </td>
    <td width="50%">
      <img src="assets/zine-chart.png" alt="zine 内页散点图示例" width="100%">
      <p align="center"><sub>内页 · 对数坐标速度–成本帕累托前沿 SVG</sub></p>
    </td>
  </tr>
</table>

### 2. `monograph` · 架构白皮书 / 源码精读风
适用：**开源仓库源码拆解、50 页级长技术报告、工程方法论手册**（象牙白纸面 + Part A/B/C 三色语义通道 + 架构演进对比图 + Booktabs 表格 +「落地用法」总结框）

<table>
  <tr>
    <td width="50%">
      <img src="assets/monograph-cover.png" alt="monograph 封面示例" width="100%">
      <p align="center"><sub>封面页 · 源码 Commit 基线 + 实测对比图</sub></p>
    </td>
    <td width="50%">
      <img src="assets/monograph-arch.png" alt="monograph 架构演进页示例" width="100%">
      <p align="center"><sub>内页 · V1→V2 架构演进 SVG + Booktabs 对照表</sub></p>
    </td>
  </tr>
</table>

### 3. `darkroom` · 暗房杂志 / 实景写真风
适用：**Agent 行为实验实录、游戏/仿真回放密集、强戏剧冲突案例**（暗房夜幕 `#141311` 与档案温纸 `#F2EDE2` 交替 + 粗宋体标题 + 全出血实景图 + 零盒子纯横线时间戳原日志）

<table>
  <tr>
    <td width="50%">
      <img src="assets/darkroom-cover.png" alt="darkroom 封面示例" width="100%">
      <p align="center"><sub>暗调杂志封面 · 全出血对抗实景 + 纯横线指标条</sub></p>
    </td>
    <td width="50%">
      <img src="assets/darkroom-log.png" alt="darkroom 原始日志页示例" width="100%">
      <p align="center"><sub>实录内页 · 现场帧 + 原始时间戳对话日志</sub></p>
    </td>
  </tr>
</table>

### 4. `film` · 胶片档案 / 长文随笔风
适用：**评测反思、行业批判、文字呼吸感优先的观点长文**（Kodak 35mm 底片边码顶栏 + 粗宋体标题 + 舒展大字号散文排版 + 纪实/电影静帧）

<table>
  <tr>
    <td width="50%">
      <img src="assets/film-cover.png" alt="film 封面示例" width="100%">
      <p align="center"><sub>胶片档案封面 · 底片边码 + 视觉隐喻</sub></p>
    </td>
    <td width="50%">
      <img src="assets/film-essay.png" alt="film 随笔内页示例" width="100%">
      <p align="center"><sub>随笔内页 · 暖档案纸 + 高可读性长文</sub></p>
    </td>
  </tr>
</table>

---

## 核心设计理念（六步闭环）

1. **先建一手台账，再画图写字（`research_report.md` SSOT）**
   拒绝二手印象流转述。强制穿透到原始 X 推文、论文附录表格、交互榜单 `data.js` 或 GitHub 源码精确 Commit SHA 与行号，把评测口径、全量数据表、消融反转、失败日志与作者披露的局限性先落盘成唯一事实台账。
2. **一页一论断，相邻页切换视觉骨架**
   内页标题必须是立场句或 `痛点问句？工程解法`；相邻两页在 SVG 数据图、架构流程图、Booktabs 表格、双栏正反对照、全出血实景图与时间戳日志之间切换，告别千篇一律的 2×2 卡片套娃。
3. **3× 高清渲染 + DOM / Flexbox / SVG 自动溢出巡检**
   内置 `scripts/render_cards.mjs`（及 MCP 免安装回退 `scripts/render_audit_snippet.js`），在 `390×520 @3x` 下导出 `1170×1560` PNG，同时自动检测整页溢出、`.visual` 弹性容器内部挤压、底栏裁切、断图以及 SVG 散点/柱状图文字重叠。
4. **自然工程师语感 + 平台红线确定性校验**
   `scripts/validate_deck.py` 零外部依赖自动核对：
   - **标题加权字数严格 `≤ 20.0`**（ASCII 计 `0.5`，中文及全角标点计 `1.0`），同时校验标注权重无手误、封面主标题与 `cover.html` P01 `<h1>` 完全同步；
   - **正文 + 换行 + 标签总字符数严格 `≤ 1,000`**；
   - 本地图片零断链、PNG 页码连续且分辨率全部为 `1170×1560`。

### 与 `youtube-to-xiaohongshu` 的对比

| 维度 | [`youtube-to-xiaohongshu`](https://github.com/21iridescent/youtube-note-skill) | `research-to-xiaohongshu` |
|---|---|---|
| **输入形态** | YouTube 视频 / 播客链接 | X 推文、论文/报告、GitHub 源码、榜单、多源行业专题 |
| **事实锚点** | 字幕清洗直出 | 先沉淀 `research_report.md` 一手溯源台账（SSOT） |
| **视觉语言** | 单一便签纸笔记模板 | 4 套编辑部视觉体系（`zine` / `monograph` / `darkroom` / `film`） |
| **图表能力** | 文字段落 + 3 格 `stat-bar` | 数学比例 SVG 散点/柱状/折线图、架构图、Booktabs 表、实景混排 |
| **质量门禁** | `sips` 检查首图尺寸 | DOM/Flex/SVG 溢出重叠审计 + `validate_deck.py` 全量硬校验 |

---

## 快速安装

### 方式一：通过 `skills` CLI 一键安装（推荐）

```bash
# 全局安装（自动适配本地 Agent 环境）
npx skills add 21iridescent/research-to-xiaohongshu -g
```

### 方式二：直接 `git clone` 到对应 Agent 的 Skills 目录

```bash
# Claude Code
git clone https://github.com/21iridescent/research-to-xiaohongshu.git \
  ~/.claude/skills/research-to-xiaohongshu

# Google Antigravity（全局）
git clone https://github.com/21iridescent/research-to-xiaohongshu.git \
  ~/.gemini/config/skills/research-to-xiaohongshu

# Codex / Cursor / 项目级工作区
git clone https://github.com/21iridescent/research-to-xiaohongshu.git \
  .agents/skills/research-to-xiaohongshu
```

### 环境依赖

- **Python 3.9+**（运行 `scripts/validate_deck.py`，纯标准库零第三方依赖）
- **浏览器渲染（二选一）**：
  - 本地 CLI 模式（推荐）：Node.js 18+ 与 Playwright（`npm install -D playwright && npx playwright install chromium`）
  - MCP 模式（免本地安装）：启用了 Playwright MCP 的 Agent 环境（自动回退使用 `scripts/render_audit_snippet.js`）
- **可选协同 Skill**：如环境同时安装了 `humanizer-zh`，撰写文案时会自动联动其 31 条中文去模板化检查。

---

## 使用方法

在对话中直接输入斜杠命令，或发来材料让 Agent 制作小红书图文卡片：

```text
/research-to-xiaohongshu <输入源或选题> [--pages <页数>] [--style zine|monograph|darkroom|film] [--slug <目录名>]
```

### 参数说明

| 参数 | 说明 | 默认值 |
|---|---|---|
| `<输入源或选题>` | 推文 URL、论文/博客链接、GitHub 仓库、本地文件路径或专题命题（支持多源组合） | 必填 |
| `--pages` | 目标卡片页数（严格 ≤ 18） | 单篇拆解 `10–13` 页；全景专题 `13–17` 页 |
| `--style` | 视觉体系：`zine` / `monograph` / `darkroom` / `film` | 按题材自动匹配 |
| `--slug` | 输出目录前缀（输出至 `{slug}-xiaohongshu/`） | 按主题自动生成英文短横线名 |

### 调用示例

```text
# 1. 拆解 X 推文 + 基准榜单（自动匹配 zine 数据简报风）
/research-to-xiaohongshu https://x.com/A_Suozhang98/status/2131437319861477815

# 2. 深入开源仓库做源码级架构拆解（指定 monograph 白皮书风，12 页）
/research-to-xiaohongshu https://github.com/openai/codex --style monograph --pages 12 --slug codex-memories

# 3. 带大量实景回放截图的多 Agent 行为实验（指定 darkroom 暗房杂志风）
/research-to-xiaohongshu https://benchmarks.bespokelabs.ai/multi-agent-coordination-bench/ --style darkroom

# 4. 评测长文反思（指定 film 胶片随笔风）
/research-to-xiaohongshu "拆解今年 12 个热门公开 Agent Benchmark 的判卷器漏洞" --style film
```

### 独立运行内置工具脚本

```bash
# 1. 实时测算候选标题的小红书加权字数（≤ 20.0 PASS）
python3 scripts/validate_deck.py --title "基模变强后，记忆Harness正变得越来越简单"

# 2. 单独校验文案文件（标题权重 + 标注一致性 + 1000 字正文上限 + 标签）
python3 scripts/validate_deck.py --copy examples/codex-memories/xiaohongshu_copy.md

# 3. 一键渲染 HTML 为 1170×1560 高清卡片并执行 DOM/Flex/SVG 溢出审计
node scripts/render_cards.mjs ./codex-memories-xiaohongshu

# 4. 对整套产出目录做发布前终检
python3 scripts/validate_deck.py ./codex-memories-xiaohongshu
```

---

## 仓库目录结构

```text
research-to-xiaohongshu/
├── SKILL.md                          # 六阶段主工作流与完成标准门禁
├── README.md                         # 项目说明与四套风格图鉴
├── LICENSE                           # MIT 许可证
├── references/
│   ├── research-ledger.md            # 一手溯源优先级、五类必挖字段与素材采集规范
│   ├── visual-systems.md             # 4 套视觉体系色板、组件骨架、SVG 图表与反模板铁律
│   └── copywriting-guide.md          # 20 字加权标题公式、≤1000 字四步叙事弧与标准格式
├── scripts/
│   ├── render_cards.mjs              # 零配置静态服务 + 3× 渲染 + DOM/Flex/SVG 溢出审计 CLI
│   ├── render_audit_snippet.js       # Playwright MCP 免安装渲染与审计回退脚本
│   └── validate_deck.py              # 零外部依赖的整套物料与文案硬指标校验器
├── assets/                           # 四套视觉体系高清效果预览图
└── examples/
    └── codex-memories/               # 完整 12 页源码拆解黄金样板（台账 + H5 + 文案）
```

---

## 许可证

[MIT License](./LICENSE) © 2026 [21iridescent](https://github.com/21iridescent)
