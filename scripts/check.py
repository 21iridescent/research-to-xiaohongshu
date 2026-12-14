#!/usr/bin/env python3
"""检查小红书标题字数（≤20）、正文字数（≤1000）与卡片图片尺寸（1170×1560）。

用法:
  python3 scripts/check.py <作品目录>
  python3 scripts/check.py --title "候选标题1" "候选标题2"
  python3 scripts/check.py --copy <xiaohongshu_copy.md>
"""

import argparse
import html
import re
import struct
import sys
from pathlib import Path

TITLE_LIMIT = 20.0
BODY_LIMIT = 1000
PNG_SIZE = (1170, 1560)


def title_weight(text: str) -> float:
    return sum(0.5 if ord(c) <= 127 else 1.0 for c in text)


def clean_text(s: str) -> str:
    return re.sub(r"\s+", "", html.unescape(re.sub(r"<[^>]+>", "", s)))


def png_size(path: Path) -> tuple[int, int]:
    head = path.read_bytes()[:24]
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"不是有效 PNG: {path.name}")
    return struct.unpack(">II", head[16:24])


def check_copy(path: Path, cover_h1: str | None = None) -> list[str]:
    if not path.is_file():
        return [f"缺少文案文件: {path.name}"]
    parts = re.split(r"\n---+\n", path.read_text(encoding="utf-8"))
    if len(parts) < 3:
        return ["xiaohongshu_copy.md 需要用 `---` 分隔标题区与正文区"]

    errors: list[str] = []
    lines = [ln.strip() for ln in parts[1].strip().splitlines()]
    titles: list[tuple[str, str, float | None]] = []
    cover_title = None

    for i, ln in enumerate(lines):
        if ln.startswith("**") and "封面" in ln and "标题" in ln:
            nxt = next((x for x in lines[i + 1 :] if x and not x.startswith("**")), None)
            if nxt:
                cover_title = nxt.strip("`").strip()
        elif ln.startswith("**") and "默认" in ln and "标题" in ln:
            nxt = next((x for x in lines[i + 1 :] if x and not x.startswith("**")), None)
            if nxt:
                m = re.search(r"权重\s*([0-9.]+)", ln)
                titles.append(("默认标题", nxt.strip("`").strip(), float(m.group(1)) if m else None))

    in_alts, alt_n = False, 0
    meta_re = re.compile(r"[（(]\s*([0-9]+(?:\.[0-9]+)?)(?:\s*(?:[，,·/\-—:：]|\s+)[^）)]*)?\s*[）)]$")
    for ln in lines:
        if ln.startswith("**"):
            in_alts = "备选" in ln and "标题" in ln
            continue
        if in_alts and (m := re.match(r"^\d+\.\s+(.+)$", ln)):
            alt_n += 1
            raw_t = m.group(1).strip()
            mm = meta_re.search(raw_t)
            rep = float(mm.group(1)) if mm else None
            txt = (raw_t[: mm.start()] if mm else raw_t).strip().strip("`").strip()
            titles.append((f"备选 #{alt_n}", txt, rep))

    if cover_title and cover_h1 and clean_text(cover_title) != clean_text(cover_h1):
        errors.append(f"封面标题与 cover.html 首屏不一致: {cover_title!r}")

    if not titles:
        errors.append("未找到默认标题或备选标题")
    for label, txt, rep in titles:
        w = title_weight(txt)
        print(f"  [{'OK' if w <= TITLE_LIMIT else 'OVER'}] {label}: {w:.1f}/20 | {txt}")
        if w > TITLE_LIMIT:
            errors.append(f"{label} 超出 20 字上限 ({w:.1f}): {txt}")
        if rep is not None and abs(rep - w) > 1e-6:
            errors.append(f"{label} 括号标注字数 ({rep:.1f}) 与实际 ({w:.1f}) 不符")

    blocks = []
    for sec in parts[2:]:
        kept = [x for x in sec.strip().splitlines() if not re.match(r"^\*\*正文.*?\*\*$", x.strip())]
        if kept:
            blocks.append("\n".join(kept).strip())
    body = "\n\n".join(blocks)
    print(f"  [{'OK' if len(body) <= BODY_LIMIT else 'OVER'}] 正文+标签: {len(body)}/{BODY_LIMIT} 字")
    if len(body) > BODY_LIMIT:
        errors.append(f"正文+标签超 1000 字 ({len(body)})")
    return errors


def check_deck(d: Path) -> int:
    errors: list[str] = []
    print(f"=== 检查目录: {d.name} ===")
    if not (d / "research_report.md").is_file():
        errors.append("缺少 research_report.md")

    html_pages, cover_h1 = 0, None
    if not (d / "cover.html").is_file():
        errors.append("缺少 cover.html")
    else:
        ht = (d / "cover.html").read_text(encoding="utf-8")
        html_pages = sum(1 for c in re.findall(r'class=["\']([^"\']+)["\']', ht) if "page" in c.split())
        m = re.search(r"<h1\b[^>]*>(.*?)</h1>", ht, re.S | re.I)
        cover_h1 = m.group(1) if m else None
        for src in re.findall(r'<img\b[^>]*\bsrc=["\']([^"\']+)["\']', ht):
            if not src.startswith(("http://", "https://", "data:")) and not (d / src).is_file():
                errors.append(f"cover.html 引用了不存在的图片: {src}")
        print(f"  [OK] cover.html: {html_pages} 页")

    pngs = sorted(
        (p for p in d.glob("xiaohongshu_page_*.png") if re.match(r"^xiaohongshu_page_\d+\.png$", p.name)),
        key=lambda p: int(re.search(r"(\d+)\.png$", p.name).group(1)),
    )
    if not pngs:
        errors.append("未找到 xiaohongshu_page_*.png")
    else:
        if html_pages and len(pngs) != html_pages:
            errors.append(f"PNG 数量 ({len(pngs)}) 与 cover.html 页数 ({html_pages}) 不一致")
        bad = [p.name for p in pngs if png_size(p) != PNG_SIZE]
        if bad:
            errors.append(f"图片尺寸不是 1170×1560: {', '.join(bad)}")
        else:
            print(f"  [OK] 截图: {len(pngs)} 张 (1170×1560)")

    errors.extend(check_copy(d / "xiaohongshu_copy.md", cover_h1))
    if errors:
        print("\n未通过项:")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("\n全部检查通过 ✓")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("deck_dir", nargs="?")
    ap.add_argument("--title", nargs="+")
    ap.add_argument("--copy")
    args = ap.parse_args()

    if args.title:
        ok = True
        for t in args.title:
            w = title_weight(t)
            ok = ok and (w <= TITLE_LIMIT)
            print(f"[{'PASS' if w <= TITLE_LIMIT else 'FAIL'}] {w:.1f}/20 | {t}")
        return 0 if ok else 1
    if args.copy:
        errs = check_copy(Path(args.copy))
        for e in errs:
            print(f"  - {e}")
        return 1 if errs else 0
    if not args.deck_dir:
        ap.print_help()
        return 2
    return check_deck(Path(args.deck_dir).resolve())


if __name__ == "__main__":
    sys.exit(main())
