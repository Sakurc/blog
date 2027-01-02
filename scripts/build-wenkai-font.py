#!/usr/bin/env python3
"""重建霞鹜文楷细切片（Sol ultra 2027-01-02 裁决：64 片、每片约 16KB）。

用法：python3 scripts/build-wenkai-font.py <LXGWWenKaiGB-Regular.ttf 路径>
官方字体 https://github.com/lxgw/LxgwWenkaiGB （OFL 1.1，许可见 public/fonts/wenkai/OFL.txt）。

分组：片 0 = ASCII + 通用标点；随后首页用字优先，其余站内字按页面文档频率，
最后 GB2312 一级常用字中站内未用部分按码位。字符→分片映射写入
scripts/wenkai-slices.json 并提交进仓库；新增字符时重跑本脚本补片，
不要无故重排已有分组（会让全部字体缓存失效）。
产物：public/fonts/wenkai/wenkai-<序号>-<内容哈希>.woff2 + wenkai.css（全量声明，
供 dev 与回退；生产构建由 scripts/build-fonts.py 按页内联必要声明）。
"""
import glob
import hashlib
import html as html_lib
import json
import os
import pathlib
import re
import subprocess
import sys
from collections import Counter

root = pathlib.Path(__file__).resolve().parent.parent
TARGET_SLICES = 64
PUNCT = set("，。、；：？！·…—「」『』﹝﹞（）【】《》〈〉“”‘’～％℃°→←↑↓★☆♡♥♪✿")


def page_chars(path):
    s = path.read_text(errors="ignore")
    s = re.sub(r"<style.*?</style>", "", s, flags=re.S)
    attrs = set()
    for m in re.finditer(r'(?:title|alt|placeholder|aria-label)="([^"]*)"', s):
        attrs |= set(html_lib.unescape(m.group(1)))
    text = html_lib.unescape(re.sub(r"<[^>]+>", "", s))
    return {c for c in text if ord(c) > 0x7F} | {c for c in attrs if ord(c) > 0x7F}


def ranges(chars):
    pts = sorted({ord(c) for c in chars if ord(c) > 0x7F})
    if not pts:
        return "U+20-7E"
    parts, s, p = [], pts[0], pts[0]
    for x in pts[1:]:
        if x == p + 1:
            p = x
            continue
        parts.append(f"U+{s:X}" if s == p else f"U+{s:X}-{p:X}")
        s = p = x
    parts.append(f"U+{s:X}" if s == p else f"U+{s:X}-{p:X}")
    return ",".join(parts)


def main():
    ttf = sys.argv[1]
    dist = root / "dist"
    pages = sorted(dist.glob("**/*.html"))
    if not pages:
        sys.exit("先跑一次 astro build 生成 dist，再重建字体切片")
    per_page = {p: page_chars(p) for p in pages}
    idx = dist / "search-index.json"
    if idx.exists():
        extra = {c for c in idx.read_text(errors="ignore") if ord(c) > 0x7F}
        for p in pages:
            if p.parent.name == "search":
                per_page[p] |= extra
    home = per_page.get(dist / "index.html", set())
    doc_freq = Counter()
    for chars in per_page.values():
        doc_freq.update(chars)
    src_freq = Counter()
    for p in glob.glob(str(root / "src/**/*"), recursive=True):
        if os.path.isfile(p) and p.rsplit(".", 1)[-1] in ("md", "mdx", "astro", "ts", "css", "json"):
            src_freq.update(pathlib.Path(p).read_text(errors="ignore"))
    site = set().union(*per_page.values()) | {c for c in src_freq if ord(c) > 0x7F}
    lvl1 = []
    for hi in range(0xB0, 0xD8):
        for lo in range(0xA1, 0xFF):
            try:
                lvl1.append(bytes([hi, lo]).decode("gb2312"))
            except UnicodeDecodeError:
                pass
    ascii_punct = [chr(i) for i in range(0x20, 0x7F)] + sorted(PUNCT)
    ordered = (
        sorted(home - PUNCT)
        + sorted(site - home - PUNCT, key=lambda c: (-doc_freq[c], -src_freq[c], ord(c)))
        + [c for c in lvl1 if c not in site and c not in PUNCT]
    )
    rest_slices = TARGET_SLICES - 1
    per = -(-len(ordered) // rest_slices)
    chunks = [ascii_punct] + [ordered[i:i + per] for i in range(0, len(ordered), per)]
    out = root / "public/fonts/wenkai"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("wenkai-*.woff2"):
        old.unlink()
    mapping = {"family": "LXGW WenKai GB", "slices": []}
    css = []
    for i, ch in enumerate(chunks):
        tmp = out / f".tmp-{i}.woff2"
        subprocess.run(
            ["python3", "-m", "fontTools.subset", ttf, f"--output-file={tmp}",
             "--flavor=woff2", f"--text={''.join(ch)}",
             "--layout-features=*", "--no-hinting", "--desubroutinize"],
            check=True, capture_output=True)
        digest = hashlib.sha256(tmp.read_bytes()).hexdigest()[:8]
        name = f"wenkai-{i}-{digest}.woff2"
        tmp.rename(out / name)
        r = ranges(ch)
        if i == 0:
            r = "U+20-7E," + r
        mapping["slices"].append(
            {"file": name, "chars": "".join(ch), "unicodeRange": r,
             "bytes": (out / name).stat().st_size})
        css.append(
            f'@font-face{{font-family:"LXGW WenKai GB";src:url("./{name}")format("woff2");'
            f"font-weight:400;font-style:normal;font-display:swap;unicode-range:{r};}}")
        print(name, len(ch), mapping["slices"][-1]["bytes"])
    (root / "scripts/wenkai-slices.json").write_text(
        json.dumps(mapping, ensure_ascii=False, indent=1) + "\n")
    (out / "wenkai.css").write_text(
        "/* 霞鹜文楷 GB Regular（OFL 1.1，见 public/fonts/wenkai/OFL.txt）\n"
        "   64 片细切片全量声明（dev/回退用）；生产构建按页内联必要声明，见 scripts/build-fonts.py。\n"
        "   新增字符重跑 scripts/build-wenkai-font.py <官方TTF> 补片。 */\n"
        + "\n".join(css) + "\n")
    print("slices", len(chunks), "css bytes", (out / "wenkai.css").stat().st_size)


if __name__ == "__main__":
    main()
