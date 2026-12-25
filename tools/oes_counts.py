#!/usr/bin/env python3
"""Write the method counts shown on the site from the catalogues.

    python3 tools/oes_counts.py

Reads oes/engine/catalog.json and stat_catalog.json (written by tools/oes_sync.py) and updates every place that states
the number of OES models: the OES page (title, meta tags, structured data, lead and header strip), the Data Cleaning
Lab, the consultation page and the site search answers. The totals shown to visitors and to search engines then always
equal the number of models the page can run. Run it after tools/oes_sync.py whenever models are added."""
import json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[1]
econ = json.loads((ROOT / "oes/engine/catalog.json").read_text())["models"]
stat = json.loads((ROOT / "oes/engine/stat_catalog.json").read_text())["models"]
total, groups = len(econ) + len(stat), len({m["group"] for m in econ + stat})

page = ROOT / "oes/index.html"
s = page.read_text(encoding="utf-8")
m = re.search(r'<b id="n-models">(\d+)</b>', s)
old = int(m.group(1)) if m else None
s = re.sub(r'(<b id="n-models">)\d+(</b><span>models</span></div><div><b>)\d+(</b><span>method groups)', rf"\g<1>{total}\g<2>{groups}\g<3>", s)
page.write_text(s, encoding="utf-8")

FILES = ["oes/index.html", "oes/data-cleaning.html", "oes/consultation.html", "assets/ai/faq.json", "assets/ai/index.json"]
changed = []
if old and old != total:
    for rel in FILES:
        f = ROOT / rel
        if not f.exists():
            continue
        t = f.read_text(encoding="utf-8")
        u = re.sub(rf"\b{old} (Open Econometric Systems )?([Mm])odels\b", rf"{total} \g<1>\g<2>odels", t)
        if u != t:
            f.write_text(u, encoding="utf-8")
            changed.append(rel)
print(f"OES: {total} models ({len(econ)} econometric, {len(stat)} statistical) in {groups} groups"
      + (f"; {old} -> {total} in {', '.join(changed)}" if changed else ""))
