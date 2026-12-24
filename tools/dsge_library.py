#!/usr/bin/env python3
"""Build oes/dsge/library.json: every DSGE resource on the site, for the DSGE tab of OES and the DSGE Lab.

    python3 tools/dsge_library.py /path/to/open-econometric-systems

Each model file below is sent through the same code as the online Dynare service (oes-dynare/app.py; needs Octave and
Dynare 6 on this computer). Only models that solve there and return impulse responses are listed as runnable, so every
card in the Lab opens a model that works. Without a path the lists of lectures and guide pages are refreshed and the
runnable models already in library.json are kept."""
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "oes/dsge/library.json"
C, G = "teaching/dsge-modelling/", "dsge-guide/"

# topic, file, name, one-line description, page that explains it (lecture number of the course, or a guide page)
MODELS = [
    ("Growth and business cycles", "rbc", "RBC model with labor choice", "Capital, hours and a productivity shock.", 5),
    ("Growth and business cycles", "ramsey", "Ramsey growth model", "Consumption and saving, without a labor choice.", 4),
    ("Growth and business cycles", "rbc_adj", "RBC with investment adjustment costs", "Investment moves slowly after a shock.", 6),
    ("Growth and business cycles", "rbc_util", "RBC with variable capital utilization", "Firms choose how hard to use capital.", 6),
    ("Growth and business cycles", "rbc_indiv", "RBC with indivisible labor", "Hours respond more strongly to productivity.", 6),
    ("New Keynesian", "nk3", "Three-equation New Keynesian model", "Phillips curve, IS curve and a Taylor rule.", 8),
    ("New Keynesian", "fg_base", "Forward guidance with news shocks", "The central bank announces future rate cuts.", 11),
    ("New Keynesian", "est_hab_irf", "New Keynesian model with habit and indexation", "Persistent consumption and inflation.", 29),
    ("Optimal policy", "cp_taylor", "Policy comparison: Taylor rule", "The benchmark rule for the three policies below.", 10),
    ("Optimal policy", "cp_commit", "Policy comparison: commitment", "Optimal policy under commitment (timeless rule).", 10),
    ("Optimal policy", "cp_disc", "Policy comparison: discretion", "Optimal policy chosen again in each period.", 10),
    ("Optimal policy", "cp_strict", "Policy comparison: strict inflation targeting", "Inflation is held at target at all times.", 10),
    ("Optimal policy", "ramsey_commit", "Optimal monetary policy under commitment", "The first-order conditions of the planner.", 10),
    ("Open economy", "soe_ditr", "Small open economy: domestic inflation rule", "A Taylor rule on domestic inflation.", 12),
    ("Open economy", "soe_cpi", "Small open economy: CPI inflation rule", "A Taylor rule on consumer price inflation.", 12),
    ("Open economy", "soe_peg", "Small open economy: exchange-rate peg", "The nominal exchange rate is fixed.", 12),
    ("Open economy", "soe_prim", "Small open economy from primitive equations", "The same economy without natural-rate algebra.", 12),
    ("Open economy", "tc_complete_gen", "Two countries: complete markets", "Full risk sharing with floating rates.", 13),
    ("Open economy", "tc_incomplete_gen", "Two countries: one traded bond", "Incomplete markets with floating rates.", 13),
    ("Open economy", "tc_union_gen", "Two countries: currency union", "One interest rate for both countries.", 13),
    ("Open economy", "cx_float", "Commodity exporter: floating rate", "Terms-of-trade shocks under a float.", 14),
    ("Open economy", "cx_managed", "Commodity exporter: managed float", "The policy rate also reacts to depreciation.", 14),
    ("Open economy", "cx_peg", "Commodity exporter: peg", "The same shocks with a fixed exchange rate.", 14),
    ("Finance and housing", "fa_bgg", "Financial accelerator with foreign-currency debt", "Bernanke-Gertler-Gilchrist type, open economy.", 15),
    ("Finance and housing", "fa_base", "The same economy without the accelerator", "The benchmark for the financial accelerator.", 15),
    ("Finance and housing", "gk_bank", "Banking sector (Gertler-Karadi type)", "Banks with a leverage limit and a capital-quality shock.", 16),
    ("Finance and housing", "gk_free", "The same economy without the banking friction", "Capital is priced at the deposit rate.", 16),
    ("Fiscal, labor and climate", "fiscal", "Fiscal policy with public debt", "Government spending with hand-to-mouth households.", 18),
    ("Fiscal, labor and climate", "fiscal_static", "One-period fiscal multiplier", "The analytic benchmark for the multiplier.", 18),
    ("Fiscal, labor and climate", "dmp", "Search and matching in the labor market", "Diamond-Mortensen-Pissarides with wage bargaining.", 19),
    ("Fiscal, labor and climate", "climate", "Energy, carbon tax and climate damages", "RBC economy with fossil energy and emissions.", 21),
    ("Households", "tank", "Two-agent New Keynesian model (TANK)", "Savers and hand-to-mouth households.", 20),
    ("Households", "tank_lin", "TANK, log-linearized by hand", "A second derivation of the same model.", 20),
    ("Households", "rank_fg", "Representative-agent counterpart of HANK", "The benchmark for the heterogeneous-agent model.", 33),
]
GUIDE_MODELS = [
    ("New Keynesian", "nk/nk.mod", "nk", "Three-equation New Keynesian model (guide)", "Quarterly rates in percent, annualized in the guide.", "nk.html"),
    ("Optimal policy", "optimal/opt.mod", "opt", "Optimal monetary policy (guide)", "Commitment by default; set POL to 2 for discretion or 3 for a simple rule.", "optimal.html"),
    ("Open economy", "soe/soe.mod", "soe", "Galí-Monacelli small open economy (guide)", "Cole-Obstfeld case, rates in percent.", "soe.html"),
]
OTHER = [
    ("Advanced Macroeconomics", "teaching/advanced-macroeconomics/lectures/10-dsge-solution-methods.html"),
    ("Advanced Macroeconomics", "teaching/advanced-macroeconomics/lectures/11-dsge-estimation.html"),
    ("Advanced Macroeconomics", "teaching/advanced-macroeconomics/lectures/13-hank-distribution.html"),
    ("Monetary Economics", "teaching/monetary-economics/lectures/12-hank-monetary-transmission.html"),
    ("Monetary Economics", "teaching/monetary-economics/lectures/13-bayesian-estimation.html"),
]
strip = lambda t: html.unescape(re.sub(r"<[^>]+>", "", t)).strip()
heading = lambda rel: strip(re.search(r"<h1[^>]*>(.*?)</h1>", (ROOT / rel).read_text(encoding="utf-8"), re.S).group(1))

lectures = []
home = (ROOT / C / "index.html").read_text(encoding="utf-8")
for part, body in re.findall(r'<div class="unit"><h3>(.*?)<small>.*?</h3>(.*?)</ol>', home, re.S):
    for href, title in re.findall(r'<a href="(lectures/(?:\d+)[^"]+)">(.*?)</a>', body):
        lectures.append({"n": int(re.search(r"/(\d+)", href).group(1)), "name": strip(title), "part": strip(part), "url": C + href})
page = {x["n"]: x for x in lectures}

models = [{"id": "c-" + f, "topic": t, "name": n, "blurb": b, "file": f"{C}code/dynare/{f}.mod", "page": page[k]["url"], "ref": f"Lecture {k}"}
          for t, f, n, b, k in MODELS]
models += [{"id": "g-" + i, "topic": t, "name": n, "blurb": b, "file": f"{G}models/{f}", "page": G + p, "ref": "DSGE Guide"}
           for t, f, i, n, b, p in GUIDE_MODELS]
if len(sys.argv) > 1:
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(pathlib.Path(sys.argv[1]) / "oes-dynare"))
    import app  # noqa: E402
    good = []
    for m in models:
        text = (ROOT / m["file"]).read_text(encoding="utf-8")
        app.check_mod(text)
        r = app.run_dynare(text)
        if r["ok"] and r.get("irfs") and (r.get("blanchard_kahn") or {}).get("satisfied"):
            good.append(m)
        else:
            print("left out (does not solve in the service):", m["file"], r.get("error", "")[:120])
    models = good
else:
    known = {m["id"] for m in json.loads(OUT.read_text())["models"]}
    models = [m for m in models if m["id"] in known]

guide = [{"name": heading(G + p.name), "url": G + p.name} for p in sorted((ROOT / G).glob("*.html")) if p.name != "index.html"]
other = [{"name": heading(u), "part": c, "url": u} for c, u in OTHER]
OUT.write_text(json.dumps({"models": models, "guide": guide, "lectures": lectures, "other": other}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(f"DSGE library: {len(models)} runnable models, {len(guide)} guide pages, {len(lectures)} lectures, {len(other)} other lectures")
