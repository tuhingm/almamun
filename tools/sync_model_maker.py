#!/usr/bin/env python3
"""Copy the shared sections of the DSGE Lab into the DSGE Model Maker. Designed and implemented by Dr Tuhin Al Mamun.

    python3 tools/sync_model_maker.py [--check]

oes/model-maker.html has the same editor and the same results as oes/dsge/index.html. Change them in the Lab, then run this file.
It also gives both pages the same script versions. --check changes nothing and fails when the two pages differ."""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
lab, maker = ROOT / "oes/dsge/index.html", ROOT / "oes/model-maker.html"
L, M = lab.read_text(encoding="utf-8"), maker.read_text(encoding="utf-8")


def section(name):
    a = L.index(f'<section class="step" id="{name}">')
    return L[a:L.index("</section>", a) + len("</section>")]


edit = section("s-edit").replace('build one in the <a href="../model-maker.html" style="color:var(--navy);font-weight:700">Model Maker</a>.', "build one with a form above.")
START, END = "<!-- shared with oes/dsge/index.html: written by tools/sync_model_maker.py -->\n", "\n<!-- end of the shared part -->"
a, b = M.index(START) + len(START), M.index(END)
new = M[:a] + edit + "\n\n" + section("results") + M[b:]
for f, v in re.findall(r'(?:src|href)="([\w-]+\.(?:js|css))\?v=(\w+)"', L):          # the version that the Lab asks for
    new = re.sub(r'(="dsge/' + re.escape(f) + r'\?v=)\w+', r"\g<1>" + v, new)
if "../../" in new[a:]:
    sys.exit("A link in the shared part starts at the folder of the Lab: write it as a full address.")
if new == M:
    print("The Model Maker is up to date.")
elif "--check" in sys.argv:
    sys.exit("The Model Maker differs from the Lab: run tools/sync_model_maker.py")
else:
    maker.write_text(new, encoding="utf-8"); print("oes/model-maker.html written")
