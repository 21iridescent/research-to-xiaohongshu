# 视觉设计体系与排版规范（`cover.html`）

每套卡片严格固定为 **390 × 520 px** 逻辑画布（3:4 竖版，3× 渲染输出 **1170 × 1560 px**）。先根据题材选定 1 套视觉体系，整套保持统一的设计语言，同时通过切换信息呈现形态制造逐页节奏。

---

## 一、四套已验证视觉体系选型矩阵

| 代号 | 视觉体系 | 适用题材 | 典型气质与核心特征 |
|---|---|---|---|
| `zine` | **硬核打印 / 数据简报** | 基准榜单、GPU/Infra 实测、多公司技术全景 | 暖米白纸底 `#FAF9F4` + 10px 细点阵、粗黑栏线、硬偏移阴影图框（`2.2px 2.2px 0 #131312`）、黑底反白数字/词块 `.inv`、高饱和功能色（钴蓝/松绿/赭橙/朱红） |
| `monograph` | **架构白皮书 / 源码精读** | 开源源码拆解、长篇技术报告、工程方法论 | 极净象牙纸 `#FCFCFA` + 浅米灰面 `#F4F3EE`、细灰分割线、Part A/B/C 三色语义通道、清晰 `1px` 卡片面板、左彩边 `.apply-box`（「落地用法」）、封面可用问答目录或核心柱图 |
| `darkroom` | **暗房杂志 / 实景写真** | 强戏剧行为实验、游戏/仿真回放密集、实证纪实 | **暗房夜幕 `#141311` 与档案温纸 `#F2EDE2` 交替**、粗宋体编辑部标题（`Noto Serif SC 900`）、全出血实景图（`.bleed` 负边距零圆角）、白底原理图 `mix-blend-mode: multiply` 融纸、零盒子纯横线排表与原日志 |
| `film` | **胶片档案 / 长文随笔** | 评测反思、行业批判、文字密度高于图表密度的长文 | Kodak 400TX / 5219 胶片美学（暗调封面 `#11100E` + 暖档案纸内页 `#E9E1CF`）、`01A / 11` 胶片边码顶栏（`IBM Plex Mono`）、粗宋体标题 + 舒展大字号散文（`12.2–13.4px`, `line-height 1.62`）+ 氛围静帧 |

---

## 二、各体系核心 CSS Tokens 与页面骨架

### 1. `zine`（硬核打印 / 数据简报）

- **字体**：`Inter` + `Noto Sans SC (400..900)` + `JetBrains Mono`
- **色板**：
  - 底面：`--paper: #FAF9F4`、`--surface: #F1EFE7`、`--surface-alt: #F6F5EF`、`--white: #FFFFFF`
  - 墨色：`--ink: #131312`、`--body: #242421`、`--muted: #5F5E57`、`--rule-soft: #DCDAD0`
  - 语义色：`--cobalt: #1849C6`（主力/闭源/正结论）、`--teal: #0F6E61`（开源/提效/通过）、`--ochre: #C84B16`（基线/参考线/警示）、`--crimson: #C22F22`（失败/拦截/反差）、`--term: #15191C`（终端代码块）
- **特征组件**：
  - 封面：顶部 `3.5px` 黑条 + 报头（彩色标签 `.cover-flag` + 日期）→ `22–24px` 黑体主标题（关键数字或词用黑底白字 `.inv` 或主色 `.hi`）→ 导语 → 硬阴影 `.fig` 主数据图/架构图 → 3 格 `.cover-kpis` → 底部 3 栏 Part 路线图 + 黑色页码块 `01 / N →`。
  - 内页：`padding: 12.5px 16px 10.5px`；顶栏 `1.8px solid #131312` + 彩色序号芯片 `.idx-chip` + 右侧等宽页码；`15.5–16px` 粗黑结论标题；`9.4–9.8px` 导语；主图框 `.fig`（黑底白字 `.fig-hd` + `2.2px 2.2px 0` 硬阴影）或极细线双栏 `.hair-grid-2` / 黑头数据表 `table.tbl`；底部 `.takeaway`（顶部黑线+标签 kicker，不用彩色左竖条）；页脚 `.foot`（左出处 + 右蓝色下页预告 `→`）。

### 2. `monograph`（架构白皮书 / 源码精读）

- **字体**：`Inter` + `Noto Sans SC (400..800)` + `JetBrains Mono`
- **色板**：
  - 底面：`--paper: #FCFCFA`、`--surface: #F4F3EE`、`--surface-alt: #F9F8F4`、`--rule: #E3E2DA`、`--rule-strong: #C9C7BC`
  - 墨色：`--ink: #18181B`、`--body: #2C2C28`、`--muted: #6A6A61`、`--faint: #8C8C82`
  - 三段 Part 色通道（按主题固定分配，整套一致）：
    - Part A：`--blue: #1D56C4` / `--blue-bg: #F3F7FD`（或 `--teal: #0F6B5C` / `--teal-bg: #F3F7F5`）
    - Part B：`--teal: #0F6B5C` / `--teal-bg: #F3F8F6`（或 `--red: #C93B2B` / `--red-bg: #FBF4F3`）
    - Part C：`--red: #C93B2B` / `--red-bg: #FBF4F3`（或 `--slate: #33568D` / `--slate-bg: #F3F6FB`）
- **特征组件**：
  - 封面两种经典变体：① **数据锚点封面**（短横线 kicker + `24–25px` 标题 + 主对照柱图 + 3 格浅底 KPI 卡 + Part A/B/C 三栏路线图）；② **问答目录封面**（`30–32px` 极简大标题 + 导语 + 分 Part 的 `01 痛点问句？加粗工程解法` 全景清单，适合 10–12 节方法论长报告）。
  - 内页：`padding: 13px 17px 11px`；顶栏 `1px solid var(--rule)` + 5px 彩色圆点 `.sec-tag` + 等宽页码；`14.5–15.6px` 标题（支持 `.q` 浅灰问句 + 黑色粗体答案）；`8.7–9.3px` 导语 + 行内 `code`；白底 `1px` 细框 `.card-panel`（内放 SVG 架构图/折线图）或 Booktabs 表格 `table.ed-table`；底部左彩边 `.apply-box`（「落地用法：…」/「平滑切换机制：…」）；页底极细 `.source-line` 精准标注源码路径或报告章节。
  - 收尾页：6 格 `2×3` 工程铁律卡（彩色顶边 + `RULE 01` + 一句话原则 + 底部 `ref: file.rs`）+ 总结栏。

### 3. `darkroom`（暗房杂志 / 实景写真）

- **字体**：`Noto Serif SC (600, 700, 900)`（标题）+ `Noto Sans SC (400, 500, 700)`（正文）+ `JetBrains Mono`
- **双色交替节奏**（暗页与亮页穿插，制造电影感与呼吸感）：
  - 暗页 `.page.dark`（用于封面、震撼实景、原日志处决/故障实录、收尾准则）：`--night: #141311`、`--night-ink: #EFEAE0`、`--night-body: #D2CBC0`、`--night-muted: #8E877B`、`--night-red: #DF5340`、`--night-pine: #53B69E`、`--night-amber: #DFAA55`。
  - 亮页 `.page.light`（用于总榜、数据拆解、消融实验、成本曲线）：`--paper: #F2EDE2`、`--paper-ink: #181715`、`--paper-body: #2C2A26`、`--paper-muted: #6A655C`、`--vermilion: #B93222`、`--pine: #136153`。
  - 细颗粒纸纹：`::after` 叠 `opacity: 0.032–0.04` 的 `3px×3px` 极微噪点。
- **核心美学：去盒子化（Zero Card Slop）**：
  - 实景图用 `.bleed { margin: 0 -18px; width: 390px; }` 全出血贴边（零圆角、零投影），配极简等宽图注 `.cap-line`。
  - 官方白底原理图用 `mix-blend-mode: multiply` 直接融进温纸背景，不套白底框。
  - 统计条 `.stat-strip`、表格 `table.print-table`、原始时间戳日志 `.log-list`、收尾 5 条准则 `.rule-rows` 全部只用 **1px 水平/竖直发丝线** 组织层级，不加彩色左侧条或嵌套卡片边框。

### 4. `film`（胶片档案 / 长文随笔）

- **字体**：`Noto Serif SC (700, 900)` + `Noto Sans SC (400, 500, 700)` + `IBM Plex Mono`
- **色板**：
  - 封面 `.page.dark`：`#11100E` 底、`#EDE4D2` 暖白字、`--kodak: #CC9642`（边码金）、`--safelight: #D44723`（安全灯红）
  - 内页 `.page.light`：`#E9E1CF` 档案纸底、`#161513` 墨色、`#292622` 正文、`--safelight-paper: #AE3116`（强调色）
- **特征组件**：
  - 顶栏 `.film-rebate`：模仿 35mm 胶片边码（如 `KODAK 5219 500T · 主题` 与 `▸ 02A / 11`）。
  - 封面：粗宋体主标题 + 具象视觉隐喻图/三行字幕图 + 2–3 句核心导语 + 页脚。
  - 内页：较大正文字号（`12.2–13.4px`，行高 `1.58–1.66`）、宽松左右留白（`padding: 15px 22px 14px`），文配图或极简高亮句，克制使用表格与重图表，靠文字锋芒与阅读节奏取胜。

---

## 三、跨体系硬性排版与反模板铁律

1. **严格画布与等宽数字**：
   ```css
   * { margin: 0; padding: 0; box-sizing: border-box; }
   ::-webkit-scrollbar { display: none; }
   body { width: 390px; -webkit-font-smoothing: antialiased; font-variant-numeric: tabular-nums; }
   .page { width: 390px; height: 520px; overflow: hidden; position: relative; display: flex; flex-direction: column; }
   ```
2. **禁止视觉复读与 AI 味装饰**：
   - 相邻两页切换主视觉结构（图 → 表 → 架构流程 → 双栏对比 → 实景/日志），绝不连续三页画同款 2×2 卡片网格；
   - 不使用装饰性 Emoji 当小标题图标，不堆发光渐变/毛玻璃/无意义胶囊 pill，不出现盒子套盒子套盒子。
3. **SVG 数据图工程标准**：
   - 坐标必须由 `research_report.md` 的精确数值经线性或对数比例公式算出来，注明坐标轴尺度（如对数轴、单位）与关键基线（虚线 + 清晰标签框）；
   - 散点图或密集柱图使用引导短线错开文字标签，确保任意两段 `<text>` 不重叠、不贴边裁切；
   - SVG 内字体统一继承 `svg text { font-family: var(--font-sans); }` 与 `svg text.mono { font-family: var(--font-mono); }`，避免无中文字体回退导致方块或宽度漂移。
4. **字号与密度红线（390px 逻辑宽下）**：
   - 封面标题 `22–32px`，内页结论标题 `14.5–19px`，导语/正文 `8.7–10.5px`（`film` 随笔 `12–13.4px`），表格/图注/角标不低于 `6.5px`（关键数值 `≥ 7.2px`）；
   - 主体容器 `.visual` / `.body-col` 使用 `flex: 1; min-height: 0;` 撑满弹性空间，页脚 `.foot` / `.source-line` 设置 `flex-shrink: 0`，保证底栏绝不被顶出 520px 画布。
5. **单页预览脚本（置于 `</body>` 前）**：
   ```html
   <script>
   (function () {
     const p = new URLSearchParams(location.search).get('p');
     if (!p) return;
     const idx = parseInt(p, 10) - 1;
     const pages = document.querySelectorAll('.page');
     const target = pages[idx];
     if (!target) return;
     document.body.style.background = getComputedStyle(target).backgroundColor;
     pages.forEach((el, i) => {
       el.style.display = i === idx ? 'flex' : 'none';
       el.style.marginTop = '0';
     });
   })();
   </script>
   ```
