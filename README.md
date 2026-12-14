# Research to 小红书

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)

> 把论文、技术报告、GitHub 源码、X 推文或行业专题，整理成小红书 3:4 图文卡片（1170×1560）和配套文案。

之前做过一个把播客字幕转成便签笔记的 [`youtube-to-xiaohongshu`](https://github.com/21iridescent/youtube-note-skill)。后来平时拆论文、翻开源仓库、看 benchmark 榜单变多以后，纯文字便签放不下对比表格和数据图，就慢慢摸索出这套做法：先顺着链接去翻一手原文和代码把数据记准，再按内容挑合适的版式画图表、截高清图、写不带套话的短文。

---

## 效果展示

内置了 4 种常用的排版风格，会根据内容自动选（也可以用 `--style` 指定）：

### 1. 数据简报风（`zine`）
适合跑分榜单、硬件/推理实测、多公司盘点。

<table>
  <tr>
    <td width="50%">
      <img src="assets/zine-cover.png" alt="zine 封面" width="100%">
      <p align="center"><sub>封面：核心结论 + 对比柱状图</sub></p>
    </td>
    <td width="50%">
      <img src="assets/zine-chart.png" alt="zine 内页" width="100%">
      <p align="center"><sub>内页：速度与成本散点图</sub></p>
    </td>
  </tr>
</table>

### 2. 技术白皮书风（`monograph`）
适合开源仓库源码拆解、长篇技术报告、工程经验总结。

<table>
  <tr>
    <td width="50%">
      <img src="assets/monograph-cover.png" alt="monograph 封面" width="100%">
      <p align="center"><sub>封面：源码版本与前后对比</sub></p>
    </td>
    <td width="50%">
      <img src="assets/monograph-arch.png" alt="monograph 内页" width="100%">
      <p align="center"><sub>内页：架构变化图 + 对比表</sub></p>
    </td>
  </tr>
</table>

### 3. 深色杂志风（`darkroom`）
适合实景/游戏截图多、有现场故事冲突的实验记录。

<table>
  <tr>
    <td width="50%">
      <img src="assets/darkroom-cover.png" alt="darkroom 封面" width="100%">
      <p align="center"><sub>封面：贴边实景图 + 关键数字</sub></p>
    </td>
    <td width="50%">
      <img src="assets/darkroom-log.png" alt="darkroom 内页" width="100%">
      <p align="center"><sub>内页：现场画面 + 带时间戳的原始对话</sub></p>
    </td>
  </tr>
</table>

### 4. 胶片随笔风（`film`）
适合观点评论、评测反思、文字比重高于图表的长文读后感。

<table>
  <tr>
    <td width="50%">
      <img src="assets/film-cover.png" alt="film 封面" width="100%">
      <p align="center"><sub>封面：胶片风深色封面</sub></p>
    </td>
    <td width="50%">
      <img src="assets/film-essay.png" alt="film 内页" width="100%">
      <p align="center"><sub>内页：大字号暖纸长文排版</sub></p>
    </td>
  </tr>
</table>

---

## 这套 Skill 的主要思路

- **先查清一手材料再动笔**：不靠二手摘要发挥，先去翻原论文、榜单数据或仓库具体代码，整理出一份 `research_report.md` 事实笔记，后面的图表和文案都照着这份笔记来。
- **画真图表，不每页套同一个框**：一页只讲清楚一个结论；用内联 SVG 按真实数值比例画柱状图、散点图和流程图，图表、表格、截图穿插着排。
- **3× 高清截图 + 版面检查**：按 `390×520` 画布 3 倍缩放导出 `1170×1560` PNG，顺带检查文字有没有超出页面、底栏有没有被裁掉、图表文字有没有叠在一起。
- **正常人话写文案，自动卡字数**：像平时跟同行聊技术发现一样写连贯段落，不用列满屏项目符号，也不堆“宝藏 / 绝了 / 标志着新时代”之类的套话；附带一个小脚本自动核对小红书标题（≤ 20 字）和正文加标签总字数（≤ 1,000 字）。

---

## 安装

用 `skills` CLI 一键安装：

```bash
npx skills add 21iridescent/research-to-xiaohongshu -g
```

或者直接克隆到你常用的 Agent 技能目录：

```bash
# Claude Code
git clone https://github.com/21iridescent/research-to-xiaohongshu.git \
  ~/.claude/skills/research-to-xiaohongshu

# Antigravity
git clone https://github.com/21iridescent/research-to-xiaohongshu.git \
  ~/.gemini/config/skills/research-to-xiaohongshu

# Codex / Cursor / 当前项目
git clone https://github.com/21iridescent/research-to-xiaohongshu.git \
  .agents/skills/research-to-xiaohongshu
```

**依赖**：Python 3.9+（纯标准库，跑字数和图片检查脚本）+ Playwright（或启用了 Playwright MCP 的 Agent 环境，用来截高清卡片图）。

---

## 使用方法

直接在对话里调用，或把资料链接丢给 Agent 让它做成小红书图文：

```text
/research-to-xiaohongshu <资料链接或主题> [--pages <页数>] [--style zine|monograph|darkroom|film] [--slug <目录名>]
```

| 参数 | 说明 | 默认 |
|---|---|---|
| `<资料链接或主题>` | 推文、论文/博客链接、GitHub 仓库、本地文件或调研主题 | 必填 |
| `--pages` | 卡片页数（最多 18 页） | 单篇拆解 10–13 页，多项目盘点 13–17 页 |
| `--style` | 排版风格：`zine` / `monograph` / `darkroom` / `film` | 按内容自动选 |
| `--slug` | 输出目录前缀（生成到 `{slug}-xiaohongshu/`） | 自动命名 |

### 示例

```text
# 拆解推文 + 开源基准榜单
/research-to-xiaohongshu https://x.com/A_Suozhang98/status/2131437319861477815

# 指定用白皮书风格拆解 GitHub 仓库源码
/research-to-xiaohongshu https://github.com/openai/codex --style monograph --pages 12

# 单独用小脚本检查标题字数或整套产出目录
python3 scripts/check.py --title "基模变强后，记忆Harness正变得越来越简单"
python3 scripts/check.py ./codex-memories-xiaohongshu
```

---

## 目录结构

```text
research-to-xiaohongshu/
├── SKILL.md                  # 主流程说明
├── README.md                 # 使用文档
├── LICENSE                   # MIT 协议
├── references/
│   └── styles.md             # 4 种排版风格的配色与 CSS 参考
├── scripts/
│   └── check.py              # 标题字数、正文字数与图片尺寸检查脚本
├── assets/                   # README 预览图
└── examples/
    └── codex-memories/       # 一套完整的 12 页源码拆解成品示例
```

## 许可证

[MIT License](./LICENSE) © 2026 [21iridescent](https://github.com/21iridescent)
