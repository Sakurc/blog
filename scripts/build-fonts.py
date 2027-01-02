#!/usr/bin/env python3
"""生产构建后处理：把每页的 wenkai.css 外链替换成该页必要的 @font-face 内联声明。

Sol ultra 2027-01-02 裁决：取消全量字体 CSS 外链（9.9KB gzip render-blocking），
每页只内联实际用字命中的分片声明（首页预算 2KB gzip），字体文件全站复用缓存。
映射来自 scripts/wenkai-slices.json（由 build-wenkai-font.py 生成并提交）。
页面用字 = 可见文本 + title/alt/placeholder/aria-label + 内联脚本字符串；
搜索页额外纳入 search-index.json（运行时渲染的标题/摘要）。
若页面出现映射外字符，报错退出——先重跑 build-wenkai-font.py 补片再构建，
不允许静默回退系统字体。
"""
import html as html_lib
import json
import pathlib
import re
import sys

root = pathlib.Path(__file__).resolve().parent.parent
dist = root / "dist"
mapping = json.loads((root / "scripts/wenkai-slices.json").read_text())
slices = mapping["slices"]
char_to_slice = {}
for i, s in enumerate(slices):
    for c in s["chars"]:
        char_to_slice[c] = i

LINK_RE = re.compile(
    r'<link rel="stylesheet" href="/blog/fonts/(?:lxgw-wenkai-gb|wenkai)/wenkai\.css">')


def page_chars(html: str) -> set:
    s = re.sub(r"<style.*?</style>", "", html, flags=re.S)
    attrs = set()
    for m in re.finditer(r'(?:title|alt|placeholder|aria-label)="([^"]*)"', s):
        attrs |= set(html_lib.unescape(m.group(1)))
    text = html_lib.unescape(re.sub(r"<[^>]+>", "", s))
    return {c for c in text if ord(c) > 0x7F} | {c for c in attrs if ord(c) > 0x7F}


def main() -> None:
    pages = sorted(dist.glob("**/*.html"))
    if not pages:
        sys.exit("dist 不存在，先跑 astro build")
    search_extra = set()
    idx = dist / "search-index.json"
    if idx.exists():
        search_extra = {c for c in idx.read_text(errors="ignore") if ord(c) > 0x7F}
    for page in pages:
        html = page.read_text()
        if not LINK_RE.search(html):
            sys.exit(f"{page} 未找到 wenkai.css 外链，拒绝静默跳过")
        chars = page_chars(html)
        if page.parent.name == "search":
            chars |= search_extra
        missing = sorted(c for c in chars if c not in char_to_slice)
        if missing:
            sys.exit(
                f"{page.relative_to(dist)} 有映射外字符 {''.join(missing)}，"
                "先重跑 scripts/build-wenkai-font.py <官方TTF> 补片")
        needed = sorted({0} | {char_to_slice[c] for c in chars})
        decls = "".join(
            f'@font-face{{font-family:"LXGW WenKai GB";'
            f'src:url("/blog/fonts/wenkai/{slices[i]["file"]}")format("woff2");'
            f'font-weight:400;font-style:normal;font-display:swap;'
            f'unicode-range:{slices[i]["unicodeRange"]};}}'
            for i in needed)
        html = LINK_RE.sub(f"<style>{decls}</style>", html, count=1)
        page.write_text(html)
        total = sum(slices[i]["bytes"] for i in needed)
        print(page.relative_to(dist), "slices", needed, "font KB", round(total / 1024))


if __name__ == "__main__":
    main()
