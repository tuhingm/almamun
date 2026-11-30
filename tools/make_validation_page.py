#!/usr/bin/env python3
"""Build validation/index.html from the stored validation results.

Every number on the page is read from stat-validation/ (ledger.json, mc_*.json,
benchmark_log.txt) or counted from the test files. Nothing is typed by hand.
Run from the repository root:  python3 tools/make_validation_page.py
"""
import glob
import html
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SV = ROOT / "stat-validation"

ledger = json.loads((SV / "results" / "ledger.json").read_text())
status_count = Counter(x["status"] for x in ledger)
total_reps = sum(x["reps"] or 0 for x in ledger)
n_mc = sum(1 for x in ledger if x.get("mc"))

log = (SV / "results" / "benchmark_log.txt").read_text()
bench_pass = len(re.findall(r"^PASS", log, re.M))
bench_fail = len(re.findall(r"^FAIL", log, re.M))

# Monte Carlo coverage of nominal 95% intervals (scenarios with a true value)
cov, cells = [], 0
for f in glob.glob(str(SV / "results" / "mc_*.json")):
    m = json.loads(Path(f).read_text())
    for s in m.get("scenarios", []):
        for r in s["results"]:
            cells += 1
            if r.get("coverage") is not None and s.get("h0_true") is None:
                cov.append(r["coverage"])
import statistics
cov_med = statistics.median(cov) if cov else float("nan")
cov_within = sum(1 for c in cov if 0.925 <= c <= 0.975)

def count_tests(pattern):
    n = 0
    for f in glob.glob(str(ROOT / pattern)):
        n += len(re.findall(r"^\s*def test", Path(f).read_text(), re.M))
    return n

n_stat_tests = count_tests("stat-validation/tests/*.py")
n_oes_tests = count_tests("oes-validation/tests/*.py")

BADGE = {
    "Validated": "ok",
    "Validated, small-study tests unchecked": "warn",
    "Validated with a documented deviation": "warn",
    "Partially validated": "warn",
}

rows = []
for x in sorted(ledger, key=lambda r: (r["group"], r["name"])):
    cls = BADGE.get(x["status"], "warn")
    rows.append(
        "<tr><td>{g}</td><td>{n}</td><td><span class='b {c}'>{s}</span></td>"
        "<td class='num'>{r}</td><td class='why'>{why}</td></tr>".format(
            g=html.escape(x["group"]), n=html.escape(x["name"]), c=cls,
            s=html.escape(x["status"]), r=("{:,}".format(x["reps"]) if x["reps"] else "&mdash;"), why=html.escape(x["reason"]))
    )

stats = [
    (f"{len(ledger)}", "statistical methods validated"),
    (f"{total_reps:,}", "Monte Carlo replications run"),
    (f"{bench_pass}", f"benchmark comparisons passed ({bench_fail} failed)"),
    (f"{n_stat_tests + n_oes_tests}", "automated test functions"),
    (f"{cov_med*100:.1f}%", f"median coverage of nominal 95% intervals ({len(cov)} scenario cells)"),
]
stat_html = "".join(
    f"<div class='stat'><strong>{a}</strong><span>{html.escape(b)}</span></div>" for a, b in stats)

page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OES Validation | Tuhin G. M. Al Mamun</title>
<meta name="description" content="How the Open Econometric Systems (OES) statistical methods are validated: reference-software benchmarks, Monte Carlo studies and automated tests, all reproducible from the repository.">
<link rel="canonical" href="https://tuhingm.github.io/almamun/validation/">
<style>
:root{{--blue:#0033A0;--deep:#00205B;--ink:#17233b;--muted:#596780;--paper:#f3f6fb;--line:#dbe3ef;--ok:#0b5a3a;--okbg:#e4f5ec;--warn:#633806;--warnbg:#fff3d6}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font:15px/1.7 'DM Sans',system-ui,sans-serif}}
a{{color:var(--blue)}}.wrap{{max-width:1100px;margin:0 auto;padding:0 22px}}
header{{background:linear-gradient(125deg,var(--blue),var(--deep));color:#fff;padding:34px 0 46px}}
header a{{color:#cfe4ff;font-size:13px;text-decoration:none}}
h1{{font-size:clamp(28px,4vw,42px);line-height:1.15;margin:14px 0 10px}}header p{{max-width:760px;margin:0;opacity:.92}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;margin:-26px 0 30px}}
.stat{{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px 18px;box-shadow:0 8px 24px rgba(0,32,91,.08)}}
.stat strong{{display:block;font-size:28px;color:var(--blue);line-height:1.1}}.stat span{{font-size:12.5px;color:var(--muted)}}
section{{padding:10px 0 22px}}h2{{font-size:24px;margin:26px 0 8px}}
.grid3{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px}}
.card{{background:#fff;border:1px solid var(--line);border-radius:12px;padding:20px 22px}}.card h3{{margin:0 0 6px;font-size:17px}}.card p{{margin:0;font-size:14px;color:#33405a}}
.tablewrap{{overflow-x:auto;background:#fff;border:1px solid var(--line);border-radius:12px}}
table{{border-collapse:collapse;width:100%;font-size:13.5px}}th,td{{padding:9px 12px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}}
th{{background:#eef3fb;font-size:12px;letter-spacing:.05em;text-transform:uppercase;color:var(--deep)}}td.num{{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}}
td.why{{color:#44516b;font-size:12.5px;min-width:280px}}
.b{{display:inline-block;font-size:11px;font-weight:700;padding:3px 9px;border-radius:20px;white-space:nowrap}}.b.ok{{background:var(--okbg);color:var(--ok)}}.b.warn{{background:var(--warnbg);color:var(--warn)}}
pre{{background:#0e1b3d;color:#dbe8ff;padding:16px 18px;border-radius:12px;overflow-x:auto;font-size:13px;line-height:1.55}}
.note{{font-size:13px;color:var(--muted)}}footer{{padding:26px 0 40px;font-size:13px;color:var(--muted)}}
</style></head><body>
<header><div class="wrap">
<a href="../index.html">&larr; Tuhin G. M. Al Mamun</a>
<h1>How the OES statistical methods are validated</h1>
<p>Open Econometric Systems runs its methods in the browser. This page shows the evidence that they return the right answer: comparison with reference software on identical data, Monte Carlo studies of bias, coverage and power, and automated tests. Every figure below is read from the files in the repository, not typed by hand.</p>
</div></header>
<main class="wrap">
<div class="stats">{stat_html}</div>

<section><h2>Three kinds of evidence</h2><div class="grid3">
<div class="card"><h3>1. Reference-software benchmarks</h3><p>Each method is run on the same data as SciPy, statsmodels, scikit-learn, lifelines, pingouin, scikit-posthocs or semopy, and the two outputs are printed side by side. {bench_pass} comparisons are logged, with {bench_fail} failures.</p></div>
<div class="card"><h3>2. Monte Carlo studies</h3><p>{total_reps:,} simulated datasets across {n_mc} methods check bias, RMSE, standard-error ratio, confidence-interval coverage and power against known truth. Each replication is seeded, so any cell can be rerun.</p></div>
<div class="card"><h3>3. Automated tests</h3><p>{n_stat_tests} tests for the Statistics Division (registry integrity, regression against stored references, reproducibility, invalid input, edge cases) and {n_oes_tests} for the econometric models.</p></div>
</div></section>

<section><h2>Status of every statistical method</h2>
<p class="note">Methods that are not fully validated say so. {status_count.get('Validated',0)} of {len(ledger)} are fully validated; the other {len(ledger)-status_count.get('Validated',0)} carry a stated limitation, shown in the last column.</p>
<div class="tablewrap"><table><thead><tr><th>Group</th><th>Method</th><th>Status</th><th>Replications</th><th>Basis / limitation</th></tr></thead><tbody>
{''.join(rows)}
</tbody></table></div></section>

<section><h2>Reproduce it yourself</h2>
<pre>git clone https://github.com/tuhingm/almamun &amp;&amp; cd almamun
pip install numpy pandas scipy statsmodels pytest
python -m pytest stat-validation/tests -q
python stat-validation/mc/run_all.py --ids stat_cox --reps 2000
for f in stat-validation/benchmarks/bench_*.py; do python $f; done</pre>
<p class="note">Browser-runtime versions (Pyodide 0.27: NumPy 2.0.2, pandas 2.2.3, SciPy 1.14.1, statsmodels 0.14.4) were used for the tests and simulations. Full protocol: <a href="https://github.com/tuhingm/almamun/tree/main/stat-validation">stat-validation/README</a>. Coverage is summarised over {len(cov)} scenario cells with a known true value: {cov_within} fall between 92.5% and 97.5% and {len(cov)-cov_within} fall outside that band. Every cell, including those, is in <code>stat-validation/results/mc_*.json</code>.</p></section>
</main>
<footer><div class="wrap">Generated by <code>tools/make_validation_page.py</code> from <code>stat-validation/results</code>. &copy; Tuhin G. M. Al Mamun.</div></footer>
</body></html>
"""
out = ROOT / "validation"
out.mkdir(exist_ok=True)
(out / "index.html").write_text(page)
print("wrote", out / "index.html", "| reps", total_reps, "| bench", bench_pass, bench_fail,
      "| tests", n_stat_tests, n_oes_tests, "| cov", round(cov_med, 4), len(cov), cov_within)
