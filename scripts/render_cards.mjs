#!/usr/bin/env node
/**
 * Standalone 3× high-DPI card renderer + DOM/Flex/SVG layout auditor for research-to-xiaohongshu.
 *
 * Works across Claude Code, Codex, Antigravity, Cursor, and CI without manual HTTP servers:
 *   node scripts/render_cards.mjs <path/to/slug-xiaohongshu> [--html cover.html]
 *
 * Requirements:
 *   - Node.js 18+
 *   - `playwright` npm package installed locally or globally (if unavailable, use
 *     `scripts/render_audit_snippet.js` via Playwright MCP).
 */

import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { createRequire } from 'node:module';

const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.gif': 'image/gif',
  '.svg': 'image/svg+xml',
  '.woff': 'font/woff',
  '.woff2': 'font/woff2',
  '.ttf': 'font/ttf',
};

async function loadPlaywright() {
  try {
    return await import('playwright');
  } catch {
    const require = createRequire(path.join(process.cwd(), 'package.json'));
    try {
      return require('playwright');
    } catch {
      console.error(
        'ERROR: Node package "playwright" not found.\n' +
          'Install it with `npm install -D playwright && npx playwright install chromium`,\n' +
          'or use Playwright MCP with `scripts/render_audit_snippet.js`.'
      );
      process.exit(2);
    }
  }
}

function startStaticServer(rootDir) {
  const resolvedRoot = path.resolve(rootDir);
  const server = http.createServer((req, res) => {
    const reqUrl = new URL(req.url || '/', 'http://127.0.0.1');
    const relPath = decodeURIComponent(reqUrl.pathname).replace(/^\/+/, '') || 'cover.html';
    const filePath = path.resolve(resolvedRoot, relPath);

    if (!filePath.startsWith(resolvedRoot + path.sep) && filePath !== resolvedRoot) {
      res.writeHead(403);
      res.end('Forbidden');
      return;
    }

    fs.stat(filePath, (err, stat) => {
      if (err || !stat.isFile()) {
        res.writeHead(404);
        res.end('Not found');
        return;
      }
      const ext = path.extname(filePath).toLowerCase();
      res.writeHead(200, { 'Content-Type': MIME_TYPES[ext] || 'application/octet-stream' });
      fs.createReadStream(filePath).pipe(res);
    });
  });

  return new Promise((resolve, reject) => {
    server.once('error', reject);
    server.listen(0, '127.0.0.1', () => {
      const addr = server.address();
      resolve({ server, port: addr.port });
    });
  });
}

async function main() {
  const args = process.argv.slice(2);
  if (args.length === 0 || args.includes('--help') || args.includes('-h')) {
    console.log('Usage: node scripts/render_cards.mjs <deck_dir> [--html cover.html]');
    process.exit(args.length === 0 ? 2 : 0);
  }

  const deckDir = path.resolve(args[0]);
  const htmlIdx = args.indexOf('--html');
  const htmlName = htmlIdx !== -1 && args[htmlIdx + 1] ? args[htmlIdx + 1] : 'cover.html';
  const htmlPath = path.join(deckDir, htmlName);

  if (!fs.existsSync(htmlPath)) {
    console.error(`ERROR: HTML file not found: ${htmlPath}`);
    process.exit(1);
  }

  const { chromium } = await loadPlaywright();
  const { server, port } = await startStaticServer(deckDir);
  const browser = await chromium.launch({ headless: true });

  try {
    const context = await browser.newContext({
      viewport: { width: 390, height: 520 },
      deviceScaleFactor: 3,
    });
    const p = await context.newPage();
    const targetUrl = `http://127.0.0.1:${port}/${encodeURIComponent(htmlName)}`;

    await p.goto(targetUrl, { waitUntil: 'networkidle' });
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
      throw new Error(`No .page elements found in ${htmlPath}`);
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

        // Detect flex-1 inner container squeeze/overflow (.visual / .body-col)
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
        path: path.join(deckDir, `xiaohongshu_page_${pageNum}.png`),
        clip: { x: 0, y: 0, width: 390, height: 520 },
      });
    }

    const hasHardErrors =
      brokenImages.length > 0 || overflowPages.length > 0 || footerClips.length > 0;
    const status = hasHardErrors ? 'NEEDS_FIX' : svgWarnings.length > 0 ? 'WARN_SVG' : 'OK';

    const report = {
      status,
      totalPages,
      outputDir: deckDir,
      brokenImages,
      overflowPages,
      footerClips,
      svgWarnings,
    };

    console.log(JSON.stringify(report, null, 2));
    process.exitCode = hasHardErrors ? 1 : 0;
  } finally {
    await browser.close();
    server.close();
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
