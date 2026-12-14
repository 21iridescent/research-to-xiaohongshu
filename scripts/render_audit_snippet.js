/**
 * Playwright MCP fallback: 3× high-DPI capture + DOM/Flex/SVG overflow audit.
 *
 * Usage with Playwright MCP (`browser_run_code_unsafe` / `browser_run_code`):
 *   1. Serve `{ABSOLUTE_OUTPUT_DIR}` on a free local port, e.g. 7911.
 *   2. Navigate to: `http://127.0.0.1:7911/cover.html?out=${encodeURIComponent(ABSOLUTE_OUTPUT_DIR)}`
 *   3. Execute this file via `browser_run_code_unsafe` (`filename` parameter).
 *
 * Outputs:
 *   - `{out}/xiaohongshu_page_1.png` ... `xiaohongshu_page_N.png` (1170×1560 px @3x)
 *   - Structured audit report (`status`: 'OK' | 'WARN_SVG' | 'NEEDS_FIX')
 */
async (page) => {
  const currentUrl = new URL(page.url());
  const outputDir = currentUrl.searchParams.get('out');
  if (!outputDir) {
    throw new Error(
      'Missing ?out=/absolute/path/to/output_dir query parameter on current page URL.'
    );
  }
  const cleanUrl = `${currentUrl.origin}${currentUrl.pathname}`;

  const browser = page.context().browser();
  const captureContext = await browser.newContext({
    viewport: { width: 390, height: 520 },
    deviceScaleFactor: 3,
  });

  try {
    const p = await captureContext.newPage();
    await p.goto(cleanUrl, { waitUntil: 'networkidle' });
    await p.evaluate(async () => {
      if (document.fonts && document.fonts.ready) {
        await document.fonts.ready;
      }
      const imgs = Array.from(document.querySelectorAll('img'));
      await Promise.all(
        imgs.map((img) =>
          img.complete
            ? Promise.resolve()
            : new Promise((resolve) => {
                img.addEventListener('load', resolve, { once: true });
                img.addEventListener('error', resolve, { once: true });
              })
        )
      );
    });
    await p.waitForTimeout(300);

    const totalPages = await p.evaluate(() => document.querySelectorAll('.page').length);
    if (totalPages === 0) {
      throw new Error(`No .page elements found at ${cleanUrl}`);
    }

    const brokenImages = [];
    const overflowPages = [];
    const footerClips = [];
    const svgWarnings = [];

    for (let i = 0; i < totalPages; i++) {
      const pageNum = i + 1;

      const audit = await p.evaluate((idx) => {
        const pages = Array.from(document.querySelectorAll('.page'));
        pages.forEach((el, j) => {
          el.style.display = j === idx ? 'flex' : 'none';
          el.style.marginTop = '0';
        });
        const target = pages[idx];
        document.body.style.background = getComputedStyle(target).backgroundColor;
        window.scrollTo(0, 0);

        const pageRect = target.getBoundingClientRect();
        const overflowY = Math.round((target.scrollHeight - target.clientHeight) * 10) / 10;
        const overflowX = Math.round((target.scrollWidth - target.clientWidth) * 10) / 10;

        const wrap = target.querySelector('.wrap');
        const wrapOverflowY = wrap
          ? Math.round((wrap.scrollHeight - wrap.clientHeight) * 10) / 10
          : 0;

        // Detect internal flex-1 container squeeze/overflow (.visual / .body-col)
        const flexBox = target.querySelector('.visual, .body-col');
        const flexOverflowY = flexBox
          ? Math.round((flexBox.scrollHeight - flexBox.clientHeight) * 10) / 10
          : 0;

        const badImgs = Array.from(target.querySelectorAll('img'))
          .filter((img) => !img.complete || img.naturalWidth === 0)
          .map((img) => img.getAttribute('src') || '(empty src)');

        const footer = target.querySelector('.foot, .source-line, footer');
        let footerClipPx = 0;
        if (footer) {
          const fRect = footer.getBoundingClientRect();
          footerClipPx = Math.round((fRect.bottom - pageRect.bottom) * 10) / 10;
        }

        const svgIssues = [];
        Array.from(target.querySelectorAll('svg')).forEach((svg, sIdx) => {
          const sRect = svg.getBoundingClientRect();
          if (sRect.width === 0 || sRect.height === 0) return;

          const textBoxes = Array.from(svg.querySelectorAll('text'))
            .map((t) => ({
              txt: (t.textContent || '').trim().slice(0, 24),
              rect: t.getBoundingClientRect(),
            }))
            .filter((item) => item.txt && item.rect.width > 0 && item.rect.height > 0);

          for (const item of textBoxes) {
            if (
              item.rect.left < sRect.left - 2.5 ||
              item.rect.right > sRect.right + 2.5 ||
              item.rect.top < sRect.top - 2.5 ||
              item.rect.bottom > sRect.bottom + 2.5
            ) {
              svgIssues.push(`svg#${sIdx + 1} clipped "${item.txt}"`);
            }
          }

          for (let a = 0; a < textBoxes.length; a++) {
            for (let b = a + 1; b < textBoxes.length; b++) {
              const r1 = textBoxes[a].rect;
              const r2 = textBoxes[b].rect;
              const ox = Math.max(0, Math.min(r1.right, r2.right) - Math.max(r1.left, r2.left));
              const oy = Math.max(0, Math.min(r1.bottom, r2.bottom) - Math.max(r1.top, r2.top));
              const inter = ox * oy;
              if (inter <= 0) continue;
              const minArea = Math.min(r1.width * r1.height, r2.width * r2.height);
              if (minArea > 0 && inter / minArea > 0.25) {
                svgIssues.push(
                  `svg#${sIdx + 1} overlap "${textBoxes[a].txt}" vs "${textBoxes[b].txt}"`
                );
              }
            }
          }
        });

        return {
          overflowY,
          overflowX,
          wrapOverflowY,
          flexOverflowY,
          badImgs,
          footerClipPx,
          svgIssues,
        };
      }, i);

      await p.waitForTimeout(200);

      if (audit.badImgs.length > 0) {
        brokenImages.push({ page: pageNum, srcs: audit.badImgs });
      }
      if (
        audit.overflowY > 1 ||
        audit.overflowX > 1 ||
        audit.wrapOverflowY > 1 ||
        audit.flexOverflowY > 1.5
      ) {
        overflowPages.push({
          page: pageNum,
          overflowY: audit.overflowY,
          overflowX: audit.overflowX,
          wrapOverflowY: audit.wrapOverflowY,
          flexOverflowY: audit.flexOverflowY,
        });
      }
      if (audit.footerClipPx > 0.5) {
        footerClips.push({ page: pageNum, clipPx: audit.footerClipPx });
      }
      if (audit.svgIssues.length > 0) {
        svgWarnings.push({ page: pageNum, issues: audit.svgIssues });
      }

      await p.screenshot({
        path: `${outputDir}/xiaohongshu_page_${pageNum}.png`,
        clip: { x: 0, y: 0, width: 390, height: 520 },
      });
    }

    const hasHardErrors =
      brokenImages.length > 0 || overflowPages.length > 0 || footerClips.length > 0;
    const status = hasHardErrors ? 'NEEDS_FIX' : svgWarnings.length > 0 ? 'WARN_SVG' : 'OK';

    return {
      status,
      totalPages,
      outputDir,
      brokenImages,
      overflowPages,
      footerClips,
      svgWarnings,
    };
  } finally {
    await captureContext.close();
  }
}
