#!/usr/bin/env python3
"""Deterministic validator for research-to-xiaohongshu deliverables.

Usage:
  validate_deck.py <deck_dir>
  validate_deck.py --title "标题1" ["标题2" ...]
  validate_deck.py --copy <path/to/xiaohongshu_copy.md>
"""

from __future__ import annotations

import argparse
import html
import re
import struct
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple

TITLE_WEIGHT_LIMIT = 20.0
BODY_CHAR_LIMIT = 1000
EXPECTED_PNG_SIZE = (1170, 1560)
MAX_XHS_PAGES = 18

PLACEHOLDER_PATTERNS = [
    re.compile(r"\bTODO\b"),
    re.compile(r"\bTBD\b"),
    re.compile(r"\{(?:标签|主题|权重|切角|默认标题|备选)\d*\}"),
    re.compile(r"待补充|PLACEHOLDER_"),
]


@dataclass
class ParsedCopy:
    raw: str
    cover_title: str | None
    titles: List[Tuple[str, str, float | None]]
    body_plus_tags: str
    hashtags: List[str]
    warnings: List[str]


def xhs_title_weight(text: str) -> float:
    """Xiaohongshu title weight: ASCII (ord <= 127) = 0.5, non-ASCII = 1.0."""
    return sum(0.5 if ord(ch) <= 127 else 1.0 for ch in text)


def normalize_heading_text(text: str) -> str:
    """Collapse HTML tags, entities, and whitespace for cover-title equivalence checks."""
    no_tags = re.sub(r"<[^>]+>", "", text)
    unescaped = html.unescape(no_tags)
    return re.sub(r"\s+", "", unescaped).strip()


def extract_first_page_h1(html_text: str) -> str | None:
    """Extract the first <h1>...</h1> inside cover.html (P01 cover headline)."""
    m = re.search(r"<h1\b[^>]*>(.*?)</h1>", html_text, flags=re.DOTALL | re.IGNORECASE)
    if not m:
        return None
    cleaned = re.sub(r"<br\s*/?>", " ", m.group(1), flags=re.IGNORECASE)
    cleaned = re.sub(r"<[^>]+>", "", cleaned)
    return re.sub(r"\s+", " ", html.unescape(cleaned)).strip()


def read_png_dimensions(path: Path) -> Tuple[int, int]:
    """Read (width, height) from PNG IHDR chunk without external dependencies."""
    with path.open("rb") as f:
        header = f.read(24)
    if len(header) < 24 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Not a valid PNG file: {path}")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def parse_copy_file(path: Path) -> ParsedCopy:
    """Parse xiaohongshu_copy.md into structured title, body, and tag components."""
    raw = path.read_text(encoding="utf-8")
    sections = re.split(r"\n---+\n", raw)
    warnings: List[str] = []
    titles: List[Tuple[str, str, float | None]] = []
    cover_title: str | None = None

    if len(sections) < 3:
        raise ValueError(
            "xiaohongshu_copy.md must contain at least 3 sections separated by '---' "
            "(header / titles / body [--- tags])."
        )

    title_section = sections[1].strip()
    lines = [ln.strip() for ln in title_section.splitlines()]

    # Extract cover main title (**封面主标题...**)
    for idx, ln in enumerate(lines):
        if ln.startswith("**") and "封面" in ln and "标题" in ln:
            for nxt in lines[idx + 1 :]:
                if not nxt:
                    continue
                if nxt.startswith("**"):
                    break
                cover_title = nxt.strip("`").strip()
                break
            break

    # Extract default publish title (**默认...标题...**)
    for idx, ln in enumerate(lines):
        if ln.startswith("**") and "默认" in ln and "标题" in ln:
            for nxt in lines[idx + 1 :]:
                if not nxt:
                    continue
                if nxt.startswith("**"):
                    break
                m_rep = re.search(r"权重\s*([0-9]+(?:\.[0-9]+)?)", ln)
                reported = float(m_rep.group(1)) if m_rep else None
                titles.append(("默认发布标题", nxt.strip("`").strip(), reported))
                break
            break

    # Extract numbered alternative titles: `1. 标题正文（19.0，说明）`
    in_alts = False
    alt_idx = 0
    meta_re = re.compile(
        r"[（(]\s*([0-9]+(?:\.[0-9]+)?)(?:\s*(?:[，,·/\-—:：]|\s+)[^）)]*)?\s*[）)]$"
    )
    for ln in lines:
        if ln.startswith("**") and "备选" in ln and "标题" in ln:
            in_alts = True
            continue
        if in_alts and ln.startswith("**"):
            in_alts = False
            continue
        if not in_alts:
            continue
        m = re.match(r"^\d+\.\s+(.+)$", ln)
        if not m:
            continue
        alt_idx += 1
        item = m.group(1).strip()
        m_meta = meta_re.search(item)
        if m_meta:
            reported = float(m_meta.group(1))
            clean_title = item[: m_meta.start()].strip()
        else:
            reported = None
            clean_title = item
        clean_title = clean_title.strip("`").strip()
        titles.append((f"备选标题 #{alt_idx}", clean_title, reported))

    if not titles:
        warnings.append("未在标题区解析到默认发布标题或备选标题，请检查是否遵循标准 Markdown 结构。")

    body_blocks: List[str] = []
    for sec in sections[2:]:
        sec_lines = sec.strip().splitlines()
        cleaned_lines = [
            ln for ln in sec_lines if not re.match(r"^\*\*正文.*?\*\*$", ln.strip())
        ]
        block = "\n".join(cleaned_lines).strip()
        if block:
            body_blocks.append(block)
    body_plus_tags = "\n\n".join(body_blocks)
    hashtags = re.findall(r"#[^\s#]+", body_plus_tags)

    return ParsedCopy(
        raw=raw,
        cover_title=cover_title,
        titles=titles,
        body_plus_tags=body_plus_tags,
        hashtags=hashtags,
        warnings=warnings,
    )


def validate_copy(
    path: Path, expected_cover_h1: str | None = None
) -> Tuple[bool, List[str], List[str]]:
    errors: List[str] = []
    infos: List[str] = []

    if not path.is_file():
        return False, [f"缺少文案文件: {path}"], infos

    try:
        parsed = parse_copy_file(path)
    except ValueError as exc:
        return False, [str(exc)], infos

    for w in parsed.warnings:
        infos.append(f"[WARN] {w}")

    if parsed.cover_title:
        if expected_cover_h1 is not None:
            if normalize_heading_text(parsed.cover_title) != normalize_heading_text(
                expected_cover_h1
            ):
                errors.append(
                    f"封面主标题与 cover.html P01 <h1> 不一致："
                    f"文案为 {parsed.cover_title!r}，HTML 为 {expected_cover_h1!r}"
                )
            else:
                infos.append(f"  [OK] 封面主标题已与 cover.html P01 同步 | {parsed.cover_title}")
        else:
            infos.append(f"  [OK] 封面主标题 | {parsed.cover_title}")

    if not parsed.titles:
        errors.append("未解析到任何待校验标题（需要 `**默认发布标题...**` 或 `**备选标题...**` 区块）")

    for label, text, reported in parsed.titles:
        w = xhs_title_weight(text)
        status = "OK" if w <= TITLE_WEIGHT_LIMIT else "OVER"
        if w > TITLE_WEIGHT_LIMIT:
            errors.append(f"{label} 超出 20.0 权重上限（实测 {w:.1f}）：{text}")
        if reported is not None and abs(reported - w) > 1e-6:
            errors.append(
                f"{label} 标注权重（{reported:.1f}）与实测权重（{w:.1f}）不一致：{text}"
            )
        infos.append(f"  [{status}] {label}: {w:4.1f} / 20.0 | {text}")

    body_len = len(parsed.body_plus_tags)
    if body_len == 0:
        errors.append("正文内容为空")
    elif body_len > BODY_CHAR_LIMIT:
        errors.append(f"正文 + 标签总字符数超限：{body_len} > {BODY_CHAR_LIMIT}")
    else:
        infos.append(f"  [OK] 正文 + 标签总字数：{body_len} / {BODY_CHAR_LIMIT}")

    if len(parsed.hashtags) < 4:
        errors.append(f"标签数量偏少（仅 {len(parsed.hashtags)} 个，建议 6–8 个）")
    else:
        infos.append(f"  [OK] 标签数：{len(parsed.hashtags)} 个（{' '.join(parsed.hashtags[:8])}）")

    for pat in PLACEHOLDER_PATTERNS:
        m = pat.search(parsed.raw)
        if m:
            errors.append(f"文案存在未清理占位符：{m.group(0)!r}")

    return len(errors) == 0, errors, infos


def validate_deck(deck_dir: Path) -> bool:
    errors: List[str] = []
    infos: List[str] = []

    if not deck_dir.is_dir():
        print(f"FAIL: 目录不存在: {deck_dir}")
        return False

    # 1. research_report.md
    rr_path = deck_dir / "research_report.md"
    if not rr_path.is_file():
        errors.append(f"缺少研究台账: {rr_path.name}")
    else:
        size = rr_path.stat().st_size
        if size < 500:
            errors.append(f"research_report.md 内容过短（仅 {size} B），疑似未完成一手台账")
        else:
            infos.append(f"[OK] research_report.md ({size:,} B)")

    # 2. cover.html
    html_path = deck_dir / "cover.html"
    html_pages = 0
    cover_h1: str | None = None
    if not html_path.is_file():
        errors.append("缺少 H5 源文件: cover.html")
    else:
        html_text = html_path.read_text(encoding="utf-8")
        html_pages = sum(
            1
            for cls in re.findall(r'class=["\']([^"\']+)["\']', html_text)
            if "page" in cls.split()
        )
        cover_h1 = extract_first_page_h1(html_text)
        if html_pages == 0:
            errors.append("cover.html 中未检测到任何 `.page` 容器")
        elif html_pages > MAX_XHS_PAGES:
            errors.append(f"cover.html 页数（{html_pages}）超出小红书 18 张图上限")
        else:
            infos.append(f"[OK] cover.html: {html_pages} 页 .page")

        img_srcs = re.findall(r'<img\b[^>]*\bsrc=["\']([^"\']+)["\']', html_text)
        missing_imgs = []
        for src in img_srcs:
            if src.startswith(("http://", "https://", "data:")):
                errors.append(f"cover.html 使用了外链图片而非本地资产：{src}")
                continue
            resolved = (deck_dir / src).resolve()
            if not resolved.is_file() or resolved.stat().st_size == 0:
                missing_imgs.append(src)
        if missing_imgs:
            errors.append(f"cover.html 引用了缺失或空图片：{', '.join(missing_imgs)}")
        elif img_srcs:
            infos.append(f"[OK] cover.html 本地图片引用全部存在（{len(img_srcs)} 处）")

        for pat in PLACEHOLDER_PATTERNS:
            m = pat.search(html_text)
            if m:
                errors.append(f"cover.html 存在未清理占位符：{m.group(0)!r}")

    # 3. Rendered PNGs
    raw_pngs = list(deck_dir.glob("xiaohongshu_page_*.png"))
    numbered_pngs: List[Tuple[int, Path]] = []
    invalid_png_names: List[str] = []
    for p in raw_pngs:
        m = re.match(r"^xiaohongshu_page_(\d+)\.png$", p.name)
        if m:
            numbered_pngs.append((int(m.group(1)), p))
        else:
            invalid_png_names.append(p.name)

    if invalid_png_names:
        errors.append(f"存在非标准命名的渲染图：{', '.join(sorted(invalid_png_names))}")

    numbered_pngs.sort(key=lambda item: item[0])
    png_files = [p for _, p in numbered_pngs]

    if not png_files:
        errors.append("未找到任何渲染图 xiaohongshu_page_<N>.png")
    else:
        expected_names = [f"xiaohongshu_page_{i}.png" for i in range(1, len(png_files) + 1)]
        actual_names = [p.name for p in png_files]
        if actual_names != expected_names:
            errors.append(f"PNG 页码不连续：{actual_names}")
        if html_pages and len(png_files) != html_pages:
            errors.append(f"PNG 数量（{len(png_files)}）与 cover.html 页数（{html_pages}）不一致")

        bad_dims = []
        for p in png_files:
            if p.stat().st_size < 5000:
                bad_dims.append(f"{p.name}(文件过小 {p.stat().st_size}B)")
                continue
            try:
                dims = read_png_dimensions(p)
                if dims != EXPECTED_PNG_SIZE:
                    bad_dims.append(f"{p.name}({dims[0]}×{dims[1]})")
            except ValueError as exc:
                bad_dims.append(str(exc))

        if bad_dims:
            errors.append(
                f"以下 PNG 未达到 {EXPECTED_PNG_SIZE[0]}×{EXPECTED_PNG_SIZE[1]} 规格：{', '.join(bad_dims)}"
            )
        else:
            infos.append(
                f"[OK] 渲染图共 {len(png_files)} 张，全部为 {EXPECTED_PNG_SIZE[0]}×{EXPECTED_PNG_SIZE[1]} PNG"
            )

    # 4. xiaohongshu_copy.md
    _, copy_errors, copy_infos = validate_copy(
        deck_dir / "xiaohongshu_copy.md", expected_cover_h1=cover_h1
    )
    infos.append("[文案检查]")
    infos.extend(copy_infos)
    errors.extend(copy_errors)

    print(f"=== Deck Validation: {deck_dir.name} ===")
    for line in infos:
        print(line)

    if errors:
        print("\nFAILURES:")
        for err in errors:
            print(f"  ✗ {err}")
        return False

    print("\nRESULT: ALL CHECKS PASSED ✓")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate research-to-xiaohongshu deliverables.")
    parser.add_argument("deck_dir", nargs="?", help="Path to {slug}-xiaohongshu directory")
    parser.add_argument("--title", nargs="+", help="Check one or more candidate Xiaohongshu titles")
    parser.add_argument("--copy", help="Validate a standalone xiaohongshu_copy.md file")
    args = parser.parse_args()

    if args.title:
        all_ok = True
        for t in args.title:
            w = xhs_title_weight(t)
            ok = w <= TITLE_WEIGHT_LIMIT
            all_ok = all_ok and ok
            print(f"[{'PASS' if ok else 'FAIL'}] {w:4.1f} / 20.0 | {t}")
        return 0 if all_ok else 1

    if args.copy:
        ok, errors, infos = validate_copy(Path(args.copy))
        for line in infos:
            print(line)
        if errors:
            print("\nFAILURES:")
            for err in errors:
                print(f"  ✗ {err}")
            return 1
        print("\nRESULT: COPY CHECKS PASSED ✓")
        return 0

    if not args.deck_dir:
        parser.print_help()
        return 2

    return 0 if validate_deck(Path(args.deck_dir).resolve()) else 1


if __name__ == "__main__":
    sys.exit(main())
