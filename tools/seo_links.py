#!/usr/bin/env python3
"""One address for every page, and a menu link to the DSGE Model Maker. Designed and implemented by Dr Tuhin Al Mamun.

    python3 tools/seo_links.py [--check]      run last, after every other page tool

Every page declares its folder address (.../oes/) as the canonical one. Links to .../oes/index.html made Google list the same page twice.
This file shortens those links in all pages and puts the Model Maker under "More Guides". Safe to run repeatedly."""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
check, changed = "--check" in sys.argv, 0
LINK = re.compile(r'(<a\b[^>]*?\bhref=")(?!https?:|mailto:|data:|#|\$)([^"#?<>]*?)index\.html(?=["#?])')
SITE = re.compile(r'(https://tuhingm\.github\.io/almamun/(?:[\w.-]+/)*)index\.html\b')
MENU = re.compile(r'(<div class="dd-menu">.*?)(<a href="([^"]*)dsge-book/"[^>]*>DSGE Book</a>)(.*?</div>)', re.S)


def menu(m):
    if "model-maker.html" in m.group(0): return m.group(0)
    return f'{m.group(1)}{m.group(2)}<a href="{m.group(3)}oes/model-maker.html">DSGE Model Maker</a>{m.group(4)}'


for f in sorted(ROOT.rglob("*.html")):
    rel = f.relative_to(ROOT).as_posix()
    if rel.startswith(("tools/", ".git/", "node_modules/")) or f.name.startswith("google"): continue
    s = f.read_text(encoding="utf-8")
    n = LINK.sub(lambda m: m.group(1) + (m.group(2) or "./"), s)
    n = SITE.sub(r"\1", n)
    n = MENU.sub(menu, n, count=1)
    if n != s:
        changed += 1
        if check: print("needs work:", rel)
        else: f.write_text(n, encoding="utf-8")
print(changed, "pages", "to change" if check else "changed")
sys.exit(bool(check and changed))
