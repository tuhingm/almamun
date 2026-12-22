#!/usr/bin/env python3
"""One small share page per OES model, so a shared model link shows that model's own preview card.

Preview apps ignore the part of a link after "#", so oes/#<id> always shows the general OES card. This writes
oes/m/<id>.html (preview tags, then a jump to oes/#<id>) and the card list tools/og_cards_models.json.
Run after tools/oes_sync.py, then tools/make_og_images.py (OG_MISSING=1) and tools/og_tags.py.
"""
import html, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = "https://tuhingm.github.io/almamun/"
models = json.loads((ROOT / "oes" / "engine" / "catalog.json").read_text())["models"]
out = ROOT / "oes" / "m"
out.mkdir(exist_ok=True)
cards = []
for m in models:
    i, name = m["id"], html.escape(m["name"], quote=True)
    group = html.escape(m["group"], quote=True)
    desc = f"Run {name} free in your browser with Open Econometric Systems, on example data or your own. Group: {group}."
    url, img, go = f"{BASE}oes/m/{i}.html", f"assets/og/oes/m/{i}.jpg", f"../#{i}"
    (out / f"{i}.html").write_text(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name} | Open Econometric Systems</title>
<meta name="description" content="{desc}"><meta name="robots" content="noindex, follow">
<meta property="og:type" content="website"><meta property="og:site_name" content="Tuhin Al Mamun, Ph.D.">
<meta property="og:title" content="{name} | Open Econometric Systems"><meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}{img}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{url}">
<script>location.replace("{go}");</script>
</head><body><p><a href="{go}">Open {name} in Open Econometric Systems</a></p></body></html>
""")
    cards.append(dict(out=img, kicker=f"Open Econometric Systems · {m['group']}"[:70], title=m["name"],
                      sub="Run it free in your browser, on example data or your own."))
(ROOT / "tools" / "og_cards_models.json").write_text(json.dumps(cards, ensure_ascii=False, indent=1) + "\n")
print(f"{len(cards)} model pages")
