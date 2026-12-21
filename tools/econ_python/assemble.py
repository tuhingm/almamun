#!/usr/bin/env python3
"""Put the 30 applied topics into the Econometrics course (teaching/econometrics/).

Each file in tools/econ_python/lessons/ is one topic: a ```data block (creates DataFrame `df`
from `rng`), a ```lab block (analysis of `df`) and notes. For each topic this writes a dataset
and a script, runs the script, and places the code with its real output in a lecture:
- topics for lectures 1-14 go between <!--py-labs--> markers in the existing lecture;
- lectures 15-21 are generated whole from their topics.
Safe to re-run. Then run: python3 tools/build_courses.py
"""
import os, pathlib, re, subprocess, sys
import numpy as np, pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent.parent / "teaching" / "econometrics"
START, END = "<!--py-labs-->", "<!--/py-labs-->"

# lecture -> topics placed inside an existing lecture
EXISTING = {1: [1, 2, 3], 2: [4, 5], 3: [6, 7, 9], 4: [8, 15], 5: [12, 28], 6: [13, 29],
            7: [10, 11], 8: [16], 9: [30], 13: [26]}
# topics whose notes are added too, because the lecture text does not already develop them
WITH_NOTES = {1, 26, 28, 29, 30}
NEW = {15: ("Binary Choice: Logit, Probit and Bivariate Probit", "binary-choice", [14, 17, 18]),
       16: ("Multinomial and Ordered Choice", "multinomial-ordered-choice", [19, 20]),
       17: ("Censoring, Selection and Count Data", "limited-dependent-count-data", [21, 22]),
       18: ("Survival Analysis", "survival-analysis", [23]),
       19: ("Spatial Econometrics", "spatial-econometrics", [24]),
       20: ("Quantile Regression", "quantile-regression", [25]),
       21: ("Principal Component Analysis", "principal-component-analysis", [27])}

HEADER = '''"""{title} - Econometrics, lecture {lec}. Data are synthetic (seed {seed})."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "{stem}.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)
'''

def block(text, name):
    m = re.search(rf"^```{name}\n(.*?)^```\n", text, re.S | re.M)
    if not m:
        sys.exit(f"missing {name} block")
    return m.group(1), text[:m.start()] + text[m.end():]

def run_topic(n, lec):
    f = next((HERE / "lessons").glob(f"{n:02d}-*.md"))
    text = f.read_text()
    data, text = block(text, "data")
    lab, text = block(text, "lab")
    title = text.splitlines()[0].split("— ", 1)[1]
    stem = f"lec{lec:02d}-{f.stem[3:]}"
    seed = 2026000 + n
    ns = {"np": np, "pd": pd, "rng": np.random.default_rng(seed)}
    exec(data, ns)
    ns["df"].to_csv(OUT / "data" / f"{stem}.csv", index=False, float_format="%.6g")
    script = OUT / "code" / f"{stem}.py"
    script.write_text(HEADER.format(title=title, lec=lec, seed=seed, stem=stem) + "\n" + lab)
    run = subprocess.run([sys.executable, script.name], cwd=script.parent, capture_output=True,
                         text=True, env={**os.environ, "PYTHONWARNINGS": "ignore"}, timeout=600)
    if run.returncode:
        sys.exit(f"{stem} failed:\n{run.stderr[-1500:]}")
    body = {}
    for chunk in re.split(r"(?m)^(?=## )", text)[1:]:
        head, _, rest = chunk.partition("\n")
        body[head[3:].strip()] = rest.strip()
    reading = body.pop("Reading")
    problems = body.pop("Problem set")
    objectives = body.pop("Learning objectives")
    theory, note = [], ""
    for head, rest in body.items():
        if "<!--LAB-->" in rest:
            rest, note = (s.strip() for s in rest.split("<!--LAB-->"))
        theory.append((re.sub(r"^\d+\.\s*", "", head), rest))
    lab_md = (f"**Files:** [dataset (CSV)](../data/{stem}.csv){{: download }} · [Python script](../code/{stem}.py)"
              f"{{: download }}. The data are synthetic, so the true parameters are known. The listing omits "
              f"the imports and data load.\n\n```python\n{lab}```\n\n**Output**\n\n```text\n{run.stdout}```\n\n{note}")
    print("ok", stem)
    return dict(title=title, objectives=objectives, theory=theory, lab=lab_md, problems=problems, reading=reading)

def notes(t, level):
    return "".join(f"{level} {h}\n{r}\n\n" for h, r in t["theory"])

def existing(lec, topics):
    path = next((OUT / "lectures").glob(f"{lec:02d}-*.md"))
    text = re.sub(rf"{START}.*?{END}\n+", "", path.read_text(), flags=re.S)
    parts = [START, "## Computational labs with new datasets", ""]
    for i, n in enumerate(topics):
        t = run_topic(n, lec)
        parts.append(f"### Lab {lec}.{chr(65 + i)} — {t['title']}\n")
        if n in WITH_NOTES:
            parts.append(notes(t, "####"))
        parts.append(t["lab"] + "\n")
        parts.append(f"**Exercises**\n\n{t['problems']}\n")
    block_md = "\n".join(parts) + f"\n{END}\n\n"
    mark = "<!--course-links-->" if "<!--course-links-->" in text else "## Reading"
    path.write_text(text.replace(mark, block_md + mark, 1))

def new(lec, title, slug, topics):
    ts = [run_topic(n, lec) for n in topics]
    goals = []
    for t in ts:
        goals += [g.rstrip(" .;") for g in re.findall(r"(?m)^\d+\.\s+(.*)", t["objectives"])]
    out = [f"# Lecture {lec} — {title}", "",
           "## Learning objectives", "By the end of this lecture you should be able to:", "",
           "\n".join(f"{i}. {g}{';' if i < len(goals) else '.'}" for i, g in enumerate(goals, 1)), ""]
    k = 0
    for t in ts:
        for h, r in t["theory"]:
            k += 1
            out.append(f"## {k}. {h}\n{r}\n")
    out.append("## Problem set\n")
    for t in ts:
        out.append((f"### {t['title']}\n" if len(ts) > 1 else "") + t["problems"] + "\n")
    out.append("## Computational lab\n")
    for t in ts:
        out.append((f"### {t['title']}\n" if len(ts) > 1 else "") + t["lab"] + "\n")
    reading = []
    for t in ts:
        reading += [r for r in t["reading"].splitlines() if r not in reading]
    out.append("## Reading\n" + "\n".join(reading))
    (OUT / "lectures" / f"{lec:02d}-{slug}.md").write_text("\n".join(out) + "\n")

if __name__ == "__main__":
    for sub in ("code", "data"):
        (OUT / sub).mkdir(exist_ok=True)
    used = sorted(n for v in EXISTING.values() for n in v) + [n for v in NEW.values() for n in v[2]]
    assert sorted(used) == list(range(1, 31)), "each of the 30 topics must be placed once"
    for lec, topics in EXISTING.items():
        existing(lec, topics)
    for lec, spec in NEW.items():
        new(lec, *spec)
