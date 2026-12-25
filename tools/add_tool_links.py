#!/usr/bin/env python3
"""Connect the guides, courses and labs of the site. Run after the page builders and add_course_links.py. Safe to run repeatedly.

1. Every Dynare file offered for download in the DSGE Guide and the DSGE course gets a "Run online" link that opens it in the DSGE Lab.
   The files in NOT_ALONE need a script of their lecture and get none (all others were run in Dynare 7).
2. Guide pages and hubs get a line "Work with it online" that leads to the tool that fits.
3. The labs, the book and the handbook get a line that leads back to the guides and lectures.
"""
import html, os, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[1]
RS, RE_ = "<!--run-online-->", "<!--/run-online-->"
S, E = "<!--tool-links-->", "<!--/tool-links-->"
NOT_ALONE = {"est_sm.mod", "housing.mod", "housing_nd.mod", "nkw_zlb.mod"}
esc = html.escape
rel = lambda frm, to: os.path.relpath(ROOT / to.split("#")[0], (ROOT / frm).parent).replace(os.sep, "/") + ("#" + to.split("#")[1] if "#" in to else "")

# ---- 1. run online
runs = 0
for f in sorted([*(ROOT / "dsge-guide").glob("*.html"), *(ROOT / "teaching/dsge-modelling").rglob("*.html")]):
    s = old = f.read_text(encoding="utf-8")
    s = re.sub(re.escape(RS) + r".*?" + re.escape(RE_), "", s, flags=re.S)
    page = f.relative_to(ROOT).as_posix()

    def add(m):
        global runs
        if "${" in m[1]:
            return m[0]
        target = (f.parent / m[1]).resolve()
        if not target.exists():
            print("missing file:", page, m[1]); return m[0]
        if target.name in NOT_ALONE:
            return m[0]
        runs += 1
        to = rel(page, "oes/dsge/index.html") + "#file=" + target.relative_to(ROOT).as_posix()
        return f'{m[0]}{RS} <a href="{to}" aria-label="Run {target.name} online" style="font-size:.86em;white-space:nowrap">Run online</a>{RE_}'

    s = re.sub(r'<a\b[^>]*?href="([^"]+\.mod)"[^>]*>.*?</a>', add, s, flags=re.S)
    if s != old:
        f.write_text(s, encoding="utf-8")

# ---- 2 and 3. one line of links
LAB, MAKER, HANK, SCEN, CLEAN, OES = "oes/dsge/index.html", "oes/model-maker.html", "oes/hank/index.html", "oes/scenario/index.html", "oes/data-cleaning.html", "oes/index.html"
DG, COURSE = "dsge-guide/index.html", "teaching/dsge-modelling/index.html"
L = "teaching/dsge-modelling/lectures/"
clean = (CLEAN, "Get and clean data in the Data Cleaning Lab")
LINES = {
    # hubs
    "time-series-guide/index.html": [clean, (SCEN, "Equation systems and scenarios"), (DG, "DSGE Guide: a model behind the data"), ("teaching/econometrics/index.html", "Econometrics course")],
    "panel-data-guide/index.html": [clean, ("teaching/econometrics/index.html", "Econometrics course")],
    "causal-inference-guide/index.html": [clean, ("teaching/econometrics/index.html", "Econometrics course")],
    "ml-guide/index.html": [clean, ("teaching/econometrics/index.html", "Econometrics course")],
    "microeconometrics-guide/index.html": [clean, ("teaching/econometrics/index.html", "Econometrics course")],
    "finance-guide/index.html": [clean, ("teaching/finance/index.html", "Finance course"), ("teaching/stock-market-analysis/index.html", "Stock Market Analysis course")],
    "markov-guide/index.html": [clean, (L + "34-regimes-and-changing-variance.html", "Regimes in DSGE models (lecture)")],
    "bayesian-guide/index.html": [clean, (LAB + "#model=m-as", "Bayesian estimation of a DSGE model online"), ("dsge-guide/estimation.html", "Bayesian estimation in the DSGE Guide")],
    "nonparametric-guide/index.html": [clean, ("teaching/statistics/index.html", "Statistics course")],
    "productivity-guide/index.html": [clean, ("teaching/advanced-macroeconomics/index.html", "Advanced Macroeconomics course")],
    "stat-guide/index.html": [clean, ("teaching/statistics/index.html", "Statistics course")],
    "optimization-guide/index.html": [("teaching/calculus/index.html", "Calculus course"), ("dsge-guide/optimal.html", "Optimal monetary policy in the DSGE Guide"), (LAB + "#model=m-osr", "Best simple rule online")],
    # single guides that meet a lab
    "microeconometrics-guide/systems-sur-3sls.html": [(SCEN, "Solve a system and compare scenarios")],
    "time-series-guide/var.html": [(LAB + "#model=c-nk3", "Impulse responses of a small New Keynesian model"), (SCEN, "Equation systems and scenarios")],
    "time-series-guide/svar.html": [(LAB + "#model=c-nk3", "Compare with the shocks of a New Keynesian model")],
    "time-series-guide/lp.html": [(LAB + "#model=c-nk3", "Compare with the shocks of a New Keynesian model")],
    "time-series-guide/hlw-rstar.html": [("dsge-guide/zlb.html", "The zero lower bound in the DSGE Guide")],
    "bayesian-guide/bvar.html": [(LAB + "#model=m-as", "Estimate a DSGE model on the same kind of data")],
    "bayesian-guide/sign-bvar.html": [(MAKER + "#preset=medium", "See which signs a DSGE model implies")],
    "optimization-guide/loss.html": [(LAB + "#model=m-osr", "Best simple rule in Dynare"), ("dsge-guide/optimal.html", "DSGE Guide")],
    "optimization-guide/zlb.html": [(LAB + "#model=m-zlb", "Zero lower bound in Dynare"), ("dsge-guide/zlb.html", "DSGE Guide")],
    "optimization-guide/frontier.html": [(LAB + "#model=m-osr", "Best simple rule in Dynare"), (L + "11-the-policy-frontier-and-forward-guidance.html", "Lecture on the policy frontier")],
    "optimization-guide/lqr.html": [(LAB + "#model=m-ramsey", "Optimal policy in Dynare"), (L + "10-optimal-monetary-policy.html", "Lecture on optimal policy")],
    "optimization-guide/dp.html": [(L + "25-global-methods.html", "Lecture on global methods"), (LAB + "#model=c-ramsey", "Ramsey growth model in Dynare")],
    "optimization-guide/control.html": [(L + "04-the-ramsey-model.html", "Lecture on the Ramsey model"), (LAB + "#model=c-ramsey", "Ramsey growth model in Dynare")],
    # labs, book, handbook
    LAB: [(DG, "DSGE Guide"), (COURSE, "DSGE Modelling course"), (MAKER, "Model Maker"), (HANK, "HANK Lab"), ("dsge-book/index.html", "Book")],
    MAKER: [(COURSE, "DSGE Modelling course"), (DG + "#guides", "Step-by-step guides"), (LAB, "DSGE Lab"), (CLEAN, "Data Cleaning Lab")],
    HANK: [(L + "33-heterogeneous-households.html", "Lecture: heterogeneous households"), (L + "20-two-kinds-of-households.html", "Lecture: two kinds of households"),
           ("teaching/advanced-macroeconomics/lectures/13-hank-distribution.html", "Lecture: HANK and the distribution"), ("teaching/monetary-economics/lectures/12-hank-monetary-transmission.html", "Lecture: monetary transmission in HANK"),
           (LAB + "#model=m-hank", "A HANK model in Dynare"), (MAKER + "#preset=tank", "Two-agent model (TANK)")],
    SCEN: [("teaching/econometrics/lectures/06-simultaneous-equations.html", "Lecture: simultaneous equations"), ("microeconometrics-guide/systems-sur-3sls.html", "Guide: SUR and 3SLS"), (OES + "#systems", "SUR and 3SLS in OES"), (CLEAN, "Data Cleaning Lab")],
    CLEAN: [("time-series-guide/index.html", "Time Series Guide"), ("panel-data-guide/index.html", "Panel Data Guide"), (DG, "DSGE Guide: prepare data for estimation"), (SCEN, "Equation systems and scenarios"), ("teaching/econometrics/index.html", "Econometrics course")],
    "dsge-book/index.html": [(LAB, "Run the models in the DSGE Lab"), (MAKER, "Build your own in the Model Maker"), (HANK, "HANK Lab"), (DG, "DSGE Guide")],
    "handbook/index.html": [(OES, "Run the methods in OES"), clean, (LAB, "DSGE Lab"), ("teaching/index.html", "Courses")],
    COURSE: [(LAB, "DSGE Lab"), (MAKER, "Model Maker"), (HANK, "HANK Lab"), (DG, "DSGE Guide")],
    "teaching/econometrics/index.html": [(OES, "Run the methods in OES"), clean, (SCEN, "Equation systems and scenarios")],
    "teaching/statistics/index.html": [("stat-guide/index.html", "Statistics Division guides"), (OES, "Run the methods in OES"), clean],
    "teaching/advanced-macroeconomics/index.html": [(LAB, "DSGE Lab"), (MAKER, "Model Maker"), (HANK, "HANK Lab"), (DG, "DSGE Guide")],
    "teaching/monetary-economics/index.html": [(LAB, "DSGE Lab"), (MAKER, "Model Maker"), (HANK, "HANK Lab"), (DG, "DSGE Guide")],
    "teaching/finance/index.html": [("finance-guide/index.html", "Finance Guide"), (OES + "#capm", "CAPM and factor models in OES"), clean],
    "teaching/calculus/index.html": [("optimization-guide/index.html", "Optimization Guide"), (OES + "#opt_lagrange", "Optimization models in OES")],
    "teaching/stock-market-analysis/index.html": [("finance-guide/index.html", "Finance Guide"), ("teaching/finance/index.html", "Finance course"), (CLEAN, "Get price data in the Data Cleaning Lab")],
}
BACK = {LAB, MAKER, HANK, SCEN, CLEAN}
done = 0
for page, items in LINES.items():
    f = ROOT / page
    s = old = f.read_text(encoding="utf-8")
    s = re.sub(re.escape(S) + r".*?" + re.escape(E), "", s, flags=re.S)
    for to, _ in items:
        assert (ROOT / to.split("#")[0]).exists(), (page, to)
    row = " · ".join(f'<a href="{rel(page, to)}" style="color:#0033a0;text-decoration:underline;text-underline-offset:2px">{esc(t)}</a>' for to, t in items)
    label = "Learn the methods:" if page in BACK - {CLEAN} else "Continue with:" if page == CLEAN else "Work with it online:" if not page.startswith(("dsge-book", "handbook")) else "Use it online:"
    block = f'{S}<div class="wrap" style="padding:8px 0 24px;font-size:14px"><strong>{label}</strong> {row}</div>{E}'
    k = s.rfind("<footer") if "<footer" in s else s.rfind("</body>")
    if k < 0:
        print("no footer:", page); continue
    s = s[:k] + block + s[k:]
    if s != old:
        f.write_text(s, encoding="utf-8")
    done += 1
print("run-online links:", runs, "| pages with a line of links:", done)
