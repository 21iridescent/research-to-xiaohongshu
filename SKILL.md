---
name: research-to-xiaohongshu
description: 把论文、技术报告、GitHub 源码、X 推文或行业专题整理成小红书 3:4 图文卡片（1170×1560 PNG）和配套文案。当用户发来技术资料或研究主题并希望做成小红书图文时使用。
version: 1.0.0
author: 21iridescent
license: MIT
---

# /research-to-xiaohongshu — 技术研究转小红书图文

把一手技术资料（论文、开源代码、技术博客、推文或专题调研）整理成信息量充足、带真实数据图表的小红书图文卡片（3:4 竖版，`1170×1560`）与配套文案。

## 用法

```text
/research-to-xiaohongshu <资料链接或主题> [--pages <页数>] [--style zine|monograph|darkroom|film] [--slug <目录名>]
```

- `<资料链接或主题>`：X 推文、博客/项目主页、论文 PDF/arXiv、GitHub 仓库、本地文件或研究主题。
- `--pages`：可选。单篇拆解通常 **10–13 页**，多项目/多论文盘点 **13–17 页**（小红书最多 18 张图）。
- `--style`：可选，指定排版风格（见下文 Step 2），不填则按题材自动选。
- `--slug`：可选，输出目录前缀，结果保存在 `{slug}-xiaohongshu/`。

---

## 执行流程

### Step 1：查清一手资料，先写 `research_report.md`

不要只看二手转述或摘要。顺着链接找到最原始的材料（原推文、论文正文与附录表格、榜单页面的数据文件、GitHub 仓库里的具体代码文件和 commit 记录）。

新建 `{slug}-xiaohongshu/` 目录，先把核实过的内容整理成 `research_report.md`，后面做图和写文案都以这份笔记为准：
- **原始出处**：链接、作者/机构、日期（看源码时记下 commit SHA 和文件路径）；
- **核心数据与实验条件**：完整对比表格、测试硬件/参数、计分方式、对照组和消融实验结果；
- **有意思的细节与局限**：反常识的发现、翻车案例或原始日志片段、防作弊设计，以及作者自己提到的局限条件（比如只算了 API 牌价没算显卡租费）。
- **原图素材（按需）**：如果原推截图、实验回放画面、官网实拍或原理解析图很有说服力，存到 `{slug}-xiaohongshu/assets/`，后面直接排进卡片。

---

### Step 2：定标题、选风格、排每页大纲

1. **定主标题**：想一个直接点出核心发现或反差的标题。封面大标题和小红书发布标题意思保持一致；发布标题受小红书限制不能超 **20 个字**（英文、数字、半角符号算 0.5 字，中文和全角标点算 1 字），可以先用脚本算一下：
   ```bash
   python3 "<本SKILL所在目录>/scripts/check.py" --title "候选标题"
   ```
2. **选排版风格**（详细配色和 CSS 见 [`references/styles.md`](./references/styles.md)）：
   - `zine`（数据简报风）：适合跑分榜单、硬件/推理实测、多公司盘点；
   - `monograph`（技术白皮书风）：适合开源项目源码拆解、长篇技术报告；
   - `darkroom`（深色杂志风）：适合实景/游戏截图多、有现场故事冲突的实验；
   - `film`（胶片随笔风）：适合偏观点讨论、长文读后感。
3. **排每页内容**：
   - **第 1 页（封面）**：大标题 + 一张最核心的对比图（或清晰的分节目录）+ 3 个关键数字 + 内容分段导览；
   - **中间页**：一页只讲透一件事，标题直接写结论（如“关门跑 8 小时：闭源和开源拉出明显分界”）或“具体痛点？解决办法”。前后相连的两页尽量换不同的版式（图表、表格、流程图、双栏对比、截图/日志交替出现），避免每页长得一模一样；
   - **最后一页**：总结 5–6 条能直接拿去用的经验或上手命令，附上原项目/论文地址。

---

### Step 3：写 `cover.html`

先读 [`references/styles.md`](./references/styles.md)，复制对应风格的 CSS 骨架编写 `{slug}-xiaohongshu/cover.html`。

排版时的几个实用细节：
- 每页固定 `.page { width: 390px; height: 520px; overflow: hidden; display: flex; flex-direction: column; }`，3 倍缩放后正好是 `1170×1560`；
- 图表用内联 `<svg>` 按真实数值比例画（柱高、折线位置跟 `research_report.md` 里的数据对上），关键数字直接标在柱顶或折线旁；散点比较密时用细线把文字引开，别叠在一起；
- 数字加单位（如 `1,115 tok/s`、`90.5%`）可以用 `<span class="nw">`（`white-space: nowrap`）包一下，防止在窄屏上把数字和单位拆成两行；
- 页脚左边写数据或代码出处，右边写下一页看点（如 `看 14 家具体账单 →`），方便读者顺着往后翻。

---

### Step 4：3× 高清截图并检查版面

在输出目录临时起一个本地静态服务（选空闲端口，如 `7911`），用 Playwright 按 `390×520` 视口、`deviceScaleFactor: 3` 逐页截图保存为 `xiaohongshu_page_1.png` … `xiaohongshu_page_N.png`：

```javascript
async (page) => {
  const browser = page.context().browser();
  const ctx = await browser.newContext({
    viewport: { width: 390, height: 520 },
    deviceScaleFactor: 3,
  });
  const p = await ctx.newPage();
  await p.goto('http://127.0.0.1:7911/cover.html', { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts ? document.fonts.ready : Promise.resolve());
  await p.waitForTimeout(250);

  const count = await p.evaluate(() => document.querySelectorAll('.page').length);
  const issues = [];
  const outDir = '{ABSOLUTE_OUTPUT_DIR}';

  for (let i = 0; i < count; i++) {
    const info = await p.evaluate((idx) => {
      document.querySelectorAll('.page').forEach((el, j) => {
        el.style.display = j === idx ? 'flex' : 'none';
        el.style.marginTop = '0';
      });
      const cur = document.querySelectorAll('.page')[idx];
      document.body.style.background = getComputedStyle(cur).backgroundColor;
      window.scrollTo(0, 0);
      const flex = cur.querySelector('.visual, .body-col');
      return {
        pageOverflow: cur.scrollHeight - cur.clientHeight,
        flexOverflow: flex ? flex.scrollHeight - flex.clientHeight : 0,
        brokenImgs: Array.from(cur.querySelectorAll('img'))
          .filter((im) => !im.complete || im.naturalWidth === 0)
          .map((im) => im.getAttribute('src')),
      };
    }, i);
    if (info.pageOverflow > 1 || info.flexOverflow > 1.5 || info.brokenImgs.length) {
      issues.push({ page: i + 1, ...info });
    }
    await p.waitForTimeout(150);
    await p.screenshot({
      path: `${outDir}/xiaohongshu_page_${i + 1}.png`,
      clip: { x: 0, y: 0, width: 390, height: 520 },
    });
  }
  await ctx.close();
  return { captured: count, issues };
}
```

截完后关掉本地静态服务，**自己打开生成的 PNG 图片逐张看一眼**：重点看底栏有没有被挤出画布、SVG 文字有没有重叠、图片裁切位置合不合适。有问题就调一下 `cover.html` 重新截。

---

### Step 5：写小红书文案 `xiaohongshu_copy.md` 并跑检查脚本

写入 `{slug}-xiaohongshu/xiaohongshu_copy.md`，格式如下：

```markdown
# 小红书文案 · {主题}

---

**封面主标题**
{与第 1 张封面图一致的标题}

**默认发布标题**
{不超过 20 字权重的标题}

**备选标题**
1. {备选 1}（{字数权重}，{切入角度}）
2. {备选 2}（{字数权重}，{切入角度}）
3. {备选 3}（{字数权重}，{切入角度}）
4. {备选 4}（{字数权重}，{切入角度}）

---

{正文：4–6 个连贯自然段，不用列 bullet point}

---

#{标签1} #{标签2} #{标签3} #{标签4} #{标签5} #{标签6}
```

**文案写作要点**：
- 像平时跟同行聊技术发现一样自然写：第一段直接说最反常识的地方和资料出处；中间把怎么测的、核心数字和具体例子讲清楚；最后点一句“完整数据和代码地址都在 N 张图里”。
- 少用空话和夸张词（不写“宝藏”“绝了”“吹爆”“标志着新时代”“这不仅是 X 更是 Y”）；如果当前环境装了 `humanizer-zh` skill，可以顺手按它的规则润色一遍。
- 保留原文的前提和限定条件，不把局部测试结论夸大成普遍规律。
- **字数硬限制**：小红书正文连同换行和最后的 `#标签` 一共不能超过 **1,000 字**（一般写到 880–990 字最合适）。

最后跑一遍检查脚本，确认标题字数、正文字数和图片尺寸全部合格：

```bash
python3 "<本SKILL所在目录>/scripts/check.py" "{ABSOLUTE_OUTPUT_DIR}"
```

---

## 输出文件

```text
{slug}-xiaohongshu/
├── research_report.md       # 一手资料整理笔记
├── cover.html               # 图文卡片 HTML 源文件
├── assets/                  # 可选：原推截图、实景截图等本地素材
├── xiaohongshu_page_1.png   # 1170×1560 封面图
├── ...
├── xiaohongshu_page_N.png   # 1170×1560 内容图
└── xiaohongshu_copy.md      # 标题备选 + 正文 + 标签
```
