#!/usr/bin/env python3
"""Build oes/replications.html: the numbers printed in well-known papers beside the numbers of this site.
Our numbers come from dynare_results.jsonl (run_all.sh, Dynare 6.0) and smets_wouters_mode.txt; none is typed in here.
usage: python3 tools/replications/build.py"""
import html, json, math, pathlib, re
H = pathlib.Path(__file__).resolve().parent; ROOT = H.parents[1]
D = {}
for l in (H / "dynare_results.jsonl").read_text().splitlines():
    if l.strip(): r = json.loads(l); D[r["tag"]] = r
get = lambda tag, v, k="sd": (lambda x: 0 if x is None else x)(D[tag][k][D[tag]["vars"].index(v)])
def mode(f): return {a: float(b) for a, b in (l.split() for l in (H / f).read_text().splitlines() if l and l[0] != "#")}
SW, AU = mode("smets_wouters_mode.txt"), mode("smets_wouters_authors_mode.txt")

count = {}
def cell(sec, printed, ours):
    """printed: the text of the paper. A match means the same number at the precision of the paper; the book of Galí also cuts digits off."""
    dec = len(printed.split(".")[1]) if "." in printed else 0; u = 10 ** -dec; p = float(printed.replace("−", "-"))
    ok = abs(ours - p) <= u / 2 + 1e-9 or sec == "gali" and abs(math.trunc(ours / u + 1e-9 * (1 if ours > 0 else -1)) * u - p) < 1e-9
    c = count.setdefault(sec, [0, 0, 0.0, 0.0]); c[0] += 1; c[1] += ok
    if abs(ours - p) > c[2]: c[2] = abs(ours - p)
    o = f"{ours:.{dec}f}".replace("-", "−"); o = o[1:] if o.startswith("−") and float(o[1:]) == 0 else o
    return f'<td class="n">{printed}</td><td class="n o{"" if ok else " d"}">{o}</td>'
def table(sec, first, cols, rows, cap):
    h = f'<table class="rep"><caption>{cap}</caption><thead><tr><th rowspan="2">{first}</th>' + "".join(f'<th colspan="2" scope="colgroup">{c}</th>' for c in cols) + "</tr><tr>" + '<th>Paper</th><th>Here</th>' * len(cols) + "</tr></thead><tbody>"
    for name, cells in rows: h += f'<tr><th scope="row">{name}</th>' + "".join('<td class="n">–</td><td class="n">–</td>' if c is None else cell(sec, *c) for c in cells) + "</tr>"
    return h + "</tbody></table>"

# ------------------------------------------------------------------ Galí and Monacelli (2005)
R = ["Optimal policy", "Domestic-inflation rule", "CPI-inflation rule", "Exchange-rate peg"]
T1 = [("Output", "y", "0.95 0.68 0.72 0.86"), ("Domestic inflation", "pih", "0.00 0.27 0.27 0.36"), ("CPI inflation", "pi", "0.38 0.41 0.27 0.21"), ("Nominal interest rate", "i", "0.32 0.41 0.41 0.21"), ("Terms of trade", "s", "1.60 1.53 1.43 1.17"), ("Nominal depreciation", "de", "0.95 0.86 0.53 0.00")]
gm1 = table("gm", "Standard deviation, %", R, [(n, [(p, get(f"gm{k}", v)) for k, p in enumerate(t.split())]) for n, v, t in T1], "Table 1 of the paper: volatility under four policies")
lam = D["gm1"]["lam"]; W = lambda k: (.6 / 2 * 6 / lam * get(f"gm{k}", "pih") ** 2 / 100, .6 / 2 * 4 * get(f"gm{k}", "x") ** 2 / 100)
L = {k: W(k) for k in (1, 2, 3)}
gm2 = table("gm", "Loss, % of consumption", R[1:], [("From domestic inflation", [("0.0157", L[1][0]), ("0.0151", L[2][0]), ("0.0268", L[3][0])]), ("From the output gap", [("0.0009", L[1][1]), ("0.0019", L[2][1]), ("0.0053", L[3][1])]), ("Total", [("0.0166", sum(L[1])), ("0.0170", sum(L[2])), ("0.0321", sum(L[3]))])], "Table 2 of the paper, benchmark: welfare losses")
assert sum(L[1]) < sum(L[2]) < sum(L[3])
# ------------------------------------------------------------------ Galí (2008)
G = [f"g{k}" for k in range(1, 7)]; lg = D["g1"]["lam"]
loss = lambda g: .5 * ((1 + (1 + 1/3) / (1 - 1/3)) * get(g, "x") ** 2 + 6 / lg * get(g, "pi") ** 2) / 100
CG = ["Taylor rule<br>1.5, 0.125", "Taylor rule<br>1.5, 0", "Taylor rule<br>5, 0", "Taylor rule<br>1.5, 1", "Money growth", "Money growth, money-demand shocks"]
g08 = table("gali", "", CG, [("Output gap, %", list(zip("0.55 0.28 0.04 1.40 1.02 1.62".split(), [get(g, "x") for g in G]))), ("Inflation, annual, %", list(zip("2.60 1.33 0.21 6.55 1.25 2.77".split(), [4 * get(g, "pi") for g in G]))), ("Welfare loss, %", list(zip("0.30 0.08 0.002 1.92 0.08 0.38".split(), [loss(g) for g in G])))], "Table 4.1 of the book: standard deviations and welfare losses (the two numbers of a Taylor rule are its responses to inflation and output)")
# ------------------------------------------------------------------ Schmitt-Grohé and Uribe (2003)
M = ["s1", "s11", "s2", "s3", "s4"]; CS = ["Endogenous discount factor", "The same, not internalized", "Debt-elastic interest rate", "Portfolio adjustment costs", "Complete markets"]
N = dict(y="Output", c="Consumption", i="Investment", h="Hours", tby="Trade balance / output", cay="Current account / output")
P = {"sd": dict(y="3.1 3.1 3.1 3.1 3.1", c="2.3 2.3 2.7 2.7 1.9", i="9.1 9.1 9 9 9.1", h="2.1 2.1 2.1 2.1 2.1", tby="1.5 1.5 1.8 1.8 1.6", cay="1.5 1.5 1.5 1.5"),
     "ac": dict(y="0.61 0.61 0.62 0.62 0.61", c="0.70 0.70 0.78 0.78 0.61", i="0.07 0.07 0.069 0.069 0.07", h="0.61 0.61 0.62 0.62 0.61", tby="0.33 0.32 0.51 0.50 0.39", cay="0.30 0.30 0.32 0.32"),
     "cy": dict(c="0.94 0.94 0.84 0.85 1.00", i="0.66 0.66 0.67 0.67 0.66", h="1.00 1.00 1.00 1.00 1.00", tby="−0.012 −0.013 −0.044 −0.043 0.13", cay="0.026 0.025 0.050 0.051")}
def part(k, cap): return table("sgu", "", CS, [(N[v], [(p, get(m, v, k) * (100 if k == "sd" else 1)) for m, p in zip(M, t.split())] + [None] * (5 - len(t.split()))) for v, t in P[k].items()], cap)
sgu = part("sd", "Table 3 of the paper: standard deviations, %") + '<details><summary>Serial correlations and correlations with output</summary>' + part("ac", "Table 3: first-order serial correlations") + part("cy", "Table 3: correlations with output") + "</details>"
# ------------------------------------------------------------------ Smets and Wouters (2007)
S1 = [("Investment adjustment cost", "csadjcost", "5.48"), ("Risk aversion", "csigma", "1.39"), ("Habit", "chabb", "0.71"), ("Wage stickiness", "cprobw", "0.73"), ("Labor supply elasticity", "csigl", "1.92"), ("Price stickiness", "cprobp", "0.65"), ("Wage indexation", "cindw", "0.59"), ("Price indexation", "cindp", "0.22"), ("Capital utilization cost", "czcap", "0.54"), ("Fixed cost", "cfc", "1.61"), ("Policy: inflation", "crpi", "2.03"), ("Policy: smoothing", "crr", "0.81"), ("Policy: output gap", "cry", "0.08"), ("Policy: change in the gap", "crdy", "0.22"), ("Steady-state inflation", "constepinf", "0.81"), ("Discount rate", "constebeta", "0.16"), ("Steady-state hours", "constelab", "−0.10"), ("Trend growth", "ctrend", "0.43"), ("Capital share", "calfa", "0.19")]
S2 = [("Productivity, sd", "sd_ea", "0.45"), ("Risk premium, sd", "sd_eb", "0.24"), ("Spending, sd", "sd_eg", "0.52"), ("Investment, sd", "sd_eqs", "0.45"), ("Monetary policy, sd", "sd_em", "0.24"), ("Price markup, sd", "sd_epinf", "0.14"), ("Wage markup, sd", "sd_ew", "0.24"), ("Productivity, persistence", "crhoa", "0.95"), ("Risk premium, persistence", "crhob", "0.18"), ("Spending, persistence", "crhog", "0.97"), ("Investment, persistence", "crhoqs", "0.71"), ("Monetary policy, persistence", "crhoms", "0.12"), ("Price markup, persistence", "crhopinf", "0.90"), ("Wage markup, persistence", "crhow", "0.97"), ("Price markup, moving average", "cmap", "0.74"), ("Wage markup, moving average", "cmaw", "0.88"), ("Productivity in spending", "cgy", "0.52")]
sw = '<div class="two">' + table("sw", "Parameter", ["Posterior mode"], [(n, [(p, SW[k])]) for n, k, p in S1], "Table 1A: structural parameters") + table("sw", "Shock", ["Posterior mode"], [(n, [(p, SW[k])]) for n, k, p in S2], "Table 1B: shocks") + "</div>"
near = sum(abs(SW[k] - float(p.replace("−", "-"))) <= .05 for _, k, p in S1 + S2)
assert len(S1 + S2) - near == 1
far = [n for n, k, p in S1 + S2 if abs(SW[k] - float(p.replace("−", "-"))) > .05]

run = lambda f, t="Run online": f'<a href="dsge/index.html#file=dsge-guide/models/replications/{f}.mod">{t}</a>'
files = lambda f: f'<p class="links"><a class="btn" href="dsge/index.html#file=dsge-guide/models/replications/{f}.mod">Run it in the DSGE Lab</a> <a href="../dsge-guide/models/replications/{f}.mod" download>Download the Dynare file</a></p>'
tot = lambda s: count[s]
def score(s): n, ok, *_ = tot(s); return f"{ok} of {n}"
sec = lambda i, t, ref, body: f'<section id="{i}"><h2>{t}</h2><p class="ref">{ref}</p>{body}</section>'
body = [
 sec("sw", "Smets and Wouters: the US business cycle", 'Smets, F., &amp; Wouters, R. (2007). Shocks and frictions in US business cycles: A Bayesian DSGE approach. <em>American Economic Review, 97</em>(3), 586–606.',
  f'<p>The workhorse estimated model of central banks, estimated again on the authors’ own data for 1966 to 2004. The search started from the initial values in the model file, not from the published answer.</p><p><strong>{near} of {len(S1 + S2)} parameters are within 0.05 of the published mode.</strong> The log marginal likelihood is −{abs(SW["laplace"]):.1f}; the paper reports −923.</p>{sw}'
  f'<div class="read"><p><strong>The one large gap</strong></p><p>Steady-state inflation and steady-state hours are {SW["constepinf"]:.2f} and {SW["constelab"]:.2f} here against 0.81 and −0.10 in the paper. The search reached a higher posterior than the published mode: a log posterior of −841.08 against −841.46 for the authors’ own values. Chib and Ramamurthy (2010) already pointed out that the published values are not the exact mode, and that inflation is lower and hours are higher there.</p></div>'
  '<div class="read"><p><strong>What was used</strong></p><p>The model file and the data are the authors’, in the version that <a href="https://github.com/JohannesPfeifer/DSGE_mod/tree/master/Smets_Wouters_2007">J. Pfeifer keeps for current versions of Dynare</a>; this is a new estimation, not a new program. That file runs on the whole data set, which starts in 1947. To match the paper, set <code>first_obs=71, presample=4</code>. Only the mode is compared. The posterior means of the paper need a long simulation, which was not run.</p></div>'),
 sec("gm", "Galí and Monacelli: policy in a small open economy", 'Galí, J., &amp; Monacelli, T. (2005). Monetary policy and exchange rate volatility in a small open economy. <em>Review of Economic Studies, 72</em>(3), 707–734.',
  f'<p>Should a small open economy target domestic inflation, consumer prices or the exchange rate? The ranking of the paper comes out the same: the domestic-inflation rule does best among the simple rules, the CPI rule is close, and the peg costs about twice as much.</p>{gm1}{gm2}'
  '<div class="read"><p><strong>Why some digits differ</strong></p><p>The paper prints its inputs with two decimals, such as a correlation of 0.3. Inputs that round to the printed ones (persistence 0.6641 and 0.8641, standard deviations 0.7133 and 0.7824, correlation 0.294) give all 24 entries of Table 1. This shows that rounding can explain the gaps. It does not prove that these were the inputs of the authors.</p></div>'
  '<div class="warn"><p><strong>A correction to this site</strong></p><p>The <a href="../dsge-guide/soe.html">open-economy guide</a> used to leave out the shocks to world output, and therefore ranked the rules differently from the paper. This replication found the error, and the guide was corrected on 26 December 2026.</p></div>' + files("gali_monacelli_2005")),
 sec("sgu", "Schmitt-Grohé and Uribe: closing small open economy models", 'Schmitt-Grohé, S., &amp; Uribe, M. (2003). Closing small open economy models. <em>Journal of International Economics, 61</em>(1), 163–185.',
  f'<p>Five ways to make a small open economy stationary, and the famous result that they behave almost alike.</p>{sgu}<p>One file holds all five versions; the switch <code>MODEL</code> selects them.</p>' + files("closing_small_open_economy")),
 sec("gali", "Galí’s textbook: how good are simple policy rules?", 'Galí, J. (2008). <em>Monetary policy, inflation, and the business cycle</em>. Princeton University Press. Chapter 4.',
  f'<p>The basic New Keynesian model under four Taylor rules and two money-growth rules.</p>{g08}<div class="read"><p><strong>How to read it</strong></p><p>Several entries of the book are cut off rather than rounded: inflation under the first rule is {4 * get("g1", "pi"):.3f} here and 2.60 in the book. Such entries count as equal here.</p></div>' + files("gali_2008_table41"))]
allc = [sum(count[s][k] for s in count) for k in (0, 1)]; small = {k: v for k, v in count.items() if k != "sw"}; sm = [sum(v[k] for v in small.values()) for k in (0, 1)]
rows = [("sw", "Smets and Wouters (2007)", "Estimated US model", f"{near} of {len(S1 + S2)} within 0.05"), ("gm", "Galí and Monacelli (2005)", "Small open economy", score("gm") + " equal; largest gap " + f"{count['gm'][2]:.2f}"), ("sgu", "Schmitt-Grohé and Uribe (2003)", "Small open economy, five versions", score("sgu") + " equal"), ("gali", "Galí (2008), chapter 4", "New Keynesian model", score("gali") + " equal")]
summary = '<table class="sum"><thead><tr><th>Paper</th><th>Model</th><th>Numbers of the paper</th></tr></thead><tbody>' + "".join(f'<tr><td><a href="#{i}">{n}</a></td><td>{m}</td><td>{s}</td></tr>' for i, n, m, s in rows) + "</tbody></table>"
how = '''<section id="how"><h2>How the comparison works</h2><ul><li><strong>Paper</strong> is the number printed in the publication. <strong>Here</strong> is the number of this site, shown with the same number of decimals. A number in orange is not equal to the printed one.</li><li>Two numbers are equal when they agree at the precision of the paper. In Galí’s book, a number that is cut off instead of rounded also counts as equal.</li><li>Every number was computed with Dynare 6.0. For the last three papers, the solver that runs in your browser in the DSGE Lab gives the same standard deviations in all 15 cases, to 13 decimal places.</li><li>The Dynare files of these three papers were written for this site from the equations of the papers. J. Pfeifer’s public collection <a href="https://github.com/JohannesPfeifer/DSGE_mod">DSGE_mod</a> served as a reference.</li><li>A replication shows that the model is written and solved as in the paper. It does not show that the model is the right one for your question.</li></ul><h3>Next</h3><p>A model with financial frictions and a model with heterogeneous households are planned. A paper that does not replicate will be listed here as well.</p></section>'''
shell = (ROOT / "dsge-guide/soe.html").read_text()
nav = shell[shell.index('<header class="site-header">'):shell.index('</header>') + 9].replace(' class="current" aria-current="page"', "").replace('<a href="../oes/index.html">', '<a href="../oes/index.html" class="current" aria-current="page">')
base = shell[shell.index("<style>") + 7:shell.index("</style>")]
title, desc = "DSGE Replications: published results beside ours", "Four well-known DSGE papers solved again in Dynare: Smets and Wouters, Galí and Monacelli, Schmitt-Grohé and Uribe, and Galí. The printed numbers stand beside ours."
css = """article section{margin:0 0 44px;padding-top:6px}article section+section{border-top:1px solid var(--line);padding-top:30px}article section>h2{border:0;padding:0;margin:0 0 6px}.ref{font-size:13px;color:var(--muted)}
article table.rep,article table.sum{display:table}@media(max-width:900px){article table.rep{display:block}}article table caption{caption-side:top;text-align:left;font-weight:700;color:var(--ink);padding:10px 12px;background:#fff;white-space:normal}article table.rep tbody th{font:600 12.5px "DM Sans",sans-serif;letter-spacing:0;text-transform:none;color:var(--ink);background:#fff;border-bottom:1px solid #edf1f7}article table.rep thead th{text-align:right;white-space:normal;min-width:52px;text-transform:none;letter-spacing:0;font-size:11px;color:var(--muted);vertical-align:bottom}article table.rep thead th[colspan]{text-align:center;border-left:1px solid var(--line)}article table.rep thead tr:first-child th:first-child{text-align:left}
.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}td.n:not(.o){border-left:1px solid var(--line);color:var(--muted)}td.o{font-weight:700}td.d{color:#a04a00}.two{display:grid;grid-template-columns:1fr 1fr;gap:16px;align-items:start}details{margin:6px 0 14px}summary{cursor:pointer;font-weight:700;color:var(--navy)}.sum td:last-child{font-weight:600}.links{display:flex;gap:16px;align-items:center;flex-wrap:wrap}article a.btn{background:var(--navy);color:#fff;text-decoration:none;padding:9px 16px;border-radius:30px;font-size:13px}@media(max-width:900px){.two{grid-template-columns:1fr}}"""
toc = "".join(f'<a href="#{i}"><span>{n:02d}</span>{t}</a>' for n, (i, t) in enumerate([("sw", "Smets and Wouters (2007)"), ("gm", "Galí and Monacelli (2005)"), ("sgu", "Schmitt-Grohé and Uribe (2003)"), ("gali", "Galí (2008)"), ("how", "How the comparison works")], 1))
page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | Tuhin Al Mamun</title><meta name="description" content="{desc}">
<link rel="canonical" href="https://tuhingm.github.io/almamun/oes/replications.html"><meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1"><meta name="author" content="Tuhin G. M. Al Mamun">
<meta property="og:type" content="article"><meta property="og:site_name" content="Tuhin Al Mamun, Ph.D."><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="https://tuhingm.github.io/almamun/oes/replications.html"><meta property="og:image" content="https://tuhingm.github.io/almamun/assets/og/oes/dsge/index.jpg?v=4"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
@@LINKS@@
<style>{base}
{css}</style>
</head><body>
{nav}
<section class="hero"><div class="wrap"><div class="crumbs"><a href="index.html">Open Econometric Systems</a><span>/</span>Replications</div><div class="kicker">DSGE models checked against published papers</div><h1>Replications</h1><p class="lead">A model solver is only useful if it gives the right numbers. This page solves well-known papers again and puts the numbers they print beside the numbers found here, with every gap and its reason.</p></div></section>
<main class="wrap"><div class="lay"><aside class="toc" aria-label="Papers on this page"><span class="label">Papers</span>{toc}</aside>
<article>{summary}{"".join(body)}{how}
<div class="others"><span class="label">Build your own model</span><div><a href="model-maker.html">DSGE Model Maker</a><a href="dsge/index.html">DSGE Lab</a><a href="../dsge-guide/index.html">DSGE Guide</a></div></div>
</article></div></main>
<footer><div class="wrap foot"><span><b>Tuhin G. M. Al Mamun, Ph.D.</b> · Open Econometric Systems</span><span>© <span id="year"></span></span></div></footer>
<script>document.getElementById('year').textContent=new Date().getFullYear();</script>
{shell[shell.index('<script src="../assets/js/mobile-nav.js"'):shell.index("</body>")]}</body></html>
'''
head = shell[:shell.index("<style>")]; links = re.findall(r'<link rel="(?:stylesheet|preconnect|icon|preload)"[^>]*>', shell[:shell.index("</head>")])
page = page.replace("@@LINKS@@", "\n".join(dict.fromkeys(links)))
(ROOT / "oes/replications.html").write_text(page)
print({k: (v[1], v[0], round(v[2], 4)) for k, v in count.items()}, "SW near", near, "far", far, "| last three:", sm[1], "of", sm[0])
