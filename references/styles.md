# 四种排版风格参考（`styles.md`）

所有风格共用 `390 × 520 px` 画布（3 倍截图后为 `1170 × 1560 px`）。完整可运行的 12 页源码示例可直接看仓库里的 [`examples/codex-memories/cover.html`](../examples/codex-memories/cover.html)。

---

## 通用基础样式（所有风格必带）

```css
* { margin: 0; padding: 0; box-sizing: border-box; }
::-webkit-scrollbar { display: none; }
.nw { white-space: nowrap; }

body {
  width: 390px;
  -webkit-font-smoothing: antialiased;
  text-rendering: optimizeLegibility;
  font-variant-numeric: tabular-nums;
}

.page {
  width: 390px;
  height: 520px;
  overflow: hidden;
  position: relative;
  display: flex;
  flex-direction: column;
}
.page + .page { margin-top: 12px; }

/* 中间弹性内容区占满剩余高度，页脚固定在底部不被挤出 */
.visual, .body-col { flex: 1; min-height: 0; display: flex; flex-direction: column; }
.foot, .source-line { flex-shrink: 0; }
```

在 `</body>` 前加上单页预览小脚本（带 `?p=2` 访问时只显示第 2 页）：

```html
<script>
(function () {
  const p = new URLSearchParams(location.search).get('p');
  if (!p) return;
  const idx = parseInt(p, 10) - 1;
  const pages = document.querySelectorAll('.page');
  if (!pages[idx]) return;
  document.body.style.background = getComputedStyle(pages[idx]).backgroundColor;
  pages.forEach((el, i) => {
    el.style.display = i === idx ? 'flex' : 'none';
    el.style.marginTop = '0';
  });
})();
</script>
```

---

## 1. `zine` · 数据简报风

适合：**跑分榜单、GPU / 系统实测、多公司行业盘点**。特点是暖米白细点阵纸底、清晰的黑框和硬阴影图框，数字醒目。

- **Google Fonts**：`Inter` + `Noto Sans SC (400..900)` + `JetBrains Mono`
- **配色变量**：
  ```css
  :root {
    --paper: #FAF9F4;
    --surface: #F1EFE7;
    --white: #FFFFFF;
    --ink: #131312;
    --body: #242421;
    --muted: #5F5E57;
    --rule-soft: #DCDAD0;
    --cobalt: #1849C6;   /* 主色 / 闭源 / 核心高亮 */
    --teal: #0F6E61;     /* 开源 / 省钱 / 通过 */
    --ochre: #C84B16;    /* 参考基线 / 提示 */
    --crimson: #C22F22;  /* 失败 / 拦截 */
  }
  ```
- **常用组件**：
  - 点阵底纹：`background-image: radial-gradient(#D5D3C7 0.65px, transparent 0.65px); background-size: 10px 10px;`
  - 图表外框 `.fig`：`border: 1.4px solid var(--ink); background: #FFF; box-shadow: 2.2px 2.2px 0 var(--ink);`，配黑底白字标题栏 `.fig-hd`；
  - 封面标题重点词可用黑底白字块（`background: var(--ink); color: var(--paper); padding: 0 5px;`）；
  - 双栏或三栏小结尽量用上下黑线 + 中间 `1px` 细竖线（`.hair-grid-2`），少套一层层小方框；
  - 底部小结 `.takeaway`：浅灰底 `--surface` + 顶部 `1.3px` 黑线 + 彩色小标签。

---

## 2. `monograph` · 技术白皮书风

适合：**开源仓库源码拆解、长篇技术报告、工程实践总结**。版面干净克制，按 Part A / B / C 分三组主题色，读者翻到哪一节一看顶栏颜色就知道。

- **Google Fonts**：`Inter` + `Noto Sans SC (400..800)` + `JetBrains Mono`
- **配色变量**：
  ```css
  :root {
    --paper: #FCFCFA;
    --surface: #F4F3EE;
    --surface-alt: #F9F8F4;
    --ink: #18181B;
    --body: #2C2C28;
    --muted: #6A6A61;
    --faint: #8C8C82;
    --rule: #E3E2DA;
    --blue: #1D56C4;  --blue-bg: #F3F7FD;  /* Part A */
    --teal: #0F6B5C;  --teal-bg: #F3F8F6;  /* Part B */
    --red:  #C93B2B;  --red-bg:  #FBF4F3;  /* Part C */
  }
  ```
- **常用组件**：
  - 封面既可以放「核心对比柱图 + 3 个关键指标卡 + Part A/B/C 导览」（如 `examples/codex-memories`），也可以放「大标题 + 按章节分组的 `01 问题？解法` 目录」（适合 10 个以上小实验的长报告）；
  - 内页标题常用“浅灰问题 + 黑色粗体解法”（`<h1 class="page-title"><span class="q">工具太多占满上下文？</span>按需检索加目录</h1>`）；
  - 图表面板用 `1px solid var(--rule)` 白底细框；表格只保留上下黑粗线和横向细分割线（不画竖线）；
  - 页面底部放左彩边提示框 `.apply-box`（`border-left: 3px solid var(--blue)`），写一句“落地用法”；最底下 `.source-line` 标明源码文件路径或报告章节。

---

## 3. `darkroom` · 深色杂志风

适合：**带大量实验回放/游戏截图、有戏剧冲突的案例拆解**。深色页和浅暖纸页交替出现，少用圆角卡片框，让实景图和原始日志自己说话。

- **Google Fonts**：`Noto Serif SC (600, 700, 900)`（标题用粗宋体）+ `Noto Sans SC`（正文）+ `JetBrains Mono`
- **配色变量**：
  ```css
  :root {
    /* 深色页 (.page.dark)：封面、精彩实景现场、原始对话记录、收尾准则 */
    --night: #141311; --night-ink: #EFEAE0; --night-body: #D2CBC0;
    --night-muted: #8E877B; --night-rule: rgba(239,234,224,0.16);
    --night-red: #DF5340; --night-pine: #53B69E; --night-amber: #DFAA55;

    /* 浅色页 (.page.light)：总榜表格、消融对比、成本折线图 */
    --paper: #F2EDE2; --paper-ink: #181715; --paper-body: #2C2A26;
    --paper-muted: #6A655C; --paper-rule: rgba(24,23,21,0.16);
    --vermilion: #B93222; --pine: #136153;
  }
  ```
- **常用组件**：
  - 实景截图直接贴左右页边铺满（`.bleed { margin: 0 -18px; width: 390px; }`），不加圆角和阴影，底下配一行小字图注；
  - 浅色页里嵌入白底手绘图或架构图时，加 `mix-blend-mode: multiply;` 让白底直接融进暖纸色；
  - 数据条、表格和时间戳日志列表全部只用 `1px` 横线分隔，清爽耐看。

---

## 4. `film` · 胶片随笔风

适合：**行业评论、评测反思、文字比重高于图表的长文笔记**。深色封面配暖色内页，正文字号更大、留白更宽，读起来像杂志专栏。

- **Google Fonts**：`Noto Serif SC (700, 900)` + `Noto Sans SC` + `IBM Plex Mono`
- **配色变量**：
  ```css
  :root {
    --dark-bg: #11100E; --dark-fg: #EDE4D2; --dark-body: #D9D0BE; --dark-muted: #8E8576;
    --light-bg: #E9E1CF; --light-fg: #161513; --light-body: #292622; --light-muted: #6C6559;
    --kodak: #CC9642; --safelight: #D44723; --safelight-paper: #AE3116;
  }
  ```
- **常用组件**：
  - 顶栏做成胶片边码样式（左侧主题名，右侧 `▸ 02A / 11`）；
  - 内页左右留白加宽到 `22px`，粗宋体标题 `19–20px`，正文放大到 `12.2–13.4px`（行高 `1.6` 左右），配少量高质量插图或重点标红句，少放拥挤的大表格。
