#!/usr/bin/env python3
"""Register extra causal-design guides (built from tools/causal_selector/guides/<slug>.md) in the Causal Inference Guide tool page.

Patches tools/causal_selector/template.html and causal-inference-guide/index.html in the same way (model card, a leaf "More
designs" under "How is treatment assigned?", a guided question), adds the new guide to the "All design guides" row of every
guide page, and appends its link-preview card to tools/og_cards_site.json. Idempotent.
usage: python3 tools/causal_selector/add_causal_model.py eventstudy [sdid ...]
"""
import json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CD = ROOT / "causal-inference-guide"

EXTRA = {
    "eventstudy": dict(key="ES", short="Event study",
                 name="Event study with pre-trend sensitivity", when="Dynamic effects around a policy, and how much a pre-trend would matter",
                 why="The question is how the effect evolves around adoption and whether it could be a pre-existing trend. Estimate event-time effects with an interaction-weighted estimator (Sun–Abraham) that does not mix cohorts, test the pre-trends and their power, and bound the post-treatment effects under smoothness restrictions on the violation.",
                 steps=["Event time and cohort coverage", "Conventional event study", "Sun–Abraham interaction-weighted estimator", "Pre-trend test and its power", "Sensitivity to violations of parallel trends"],
                 lec=[],
                 q=("I want dynamic effects around a policy and a check on pre-trends", "Event study with Sun–Abraham and sensitivity analysis")),
    "sdid": dict(key="SDID", short="Synthetic DiD",
                 name="Synthetic difference-in-differences", when="One or a few treated units; neither parallel trends nor a perfect synthetic-control fit is credible alone",
                 why="The treated unit differs in level from the comparison pool and the pre-treatment fit is imperfect. Synthetic DiD reweights comparison units and pre-treatment periods and then runs a weighted DiD, so it allows level differences and gives some protection against non-parallel trends. Compare it with DiD and synthetic control, and use placebo inference.",
                 steps=["Design and comparison pool", "DiD and synthetic control on the same data", "Unit and time weights", "Placebo inference", "Regularisation, in-time placebo and scale"],
                 lec=[],
                 q=("I have one treated unit and want to combine DiD with synthetic control", "Synthetic difference-in-differences")),
    "matching": dict(key="MATCH", short="Matching / IPW / DR",
                 name="Matching, IPW and doubly robust estimation", when="Treatment is not randomised but the covariates driving selection are observed",
                 why="You believe that, conditional on observed covariates, treated and untreated units are comparable. Build the propensity score, check overlap and balance, and compare matching, inverse-probability weighting, regression adjustment and the doubly robust estimator, with bootstrap standard errors and a sensitivity analysis for an omitted confounder.",
                 steps=["Estimand and assumptions", "Propensity score", "Overlap and covariate balance", "Matching, IPW, regression adjustment and AIPW", "Trimming and omitted-confounder sensitivity"],
                 lec=[],
                 q=("Treatment was not randomised, but I observe what drives selection", "Matching, IPW and doubly robust estimation")),
    "weak-iv": dict(key="WIV", short="Weak-IV robust",
                 name="Weak-instrument-robust IV inference", when="Instruments may be weak, and you need confidence sets that stay valid whatever the first-stage strength",
                 why="With weak instruments the 2SLS interval has the wrong coverage. The Anderson-Rubin, Lagrange multiplier and conditional likelihood ratio sets keep their size for any instrument strength, and the minimum of the AR statistic tests the overidentifying restrictions. Report them next to 2SLS and LIML when the first-stage F is low.",
                 steps=["Check the first stage", "One instrument: AR, LM and CLR coincide", "Several weak instruments: the sets diverge", "Overidentification and instrument validity", "Write the results"],
                 lec=[],
                 q=("My instruments may be weak", "Weak-instrument-robust IV inference")),
    "experiments": dict(key="EXP", short="Experiments",
                 name="Randomised experiments: balance, adjustment and randomisation inference", when="Treatment was assigned at random and you need the effect, a balance check, an adjusted estimate and a power statement",
                 why="With random assignment the difference in means is unbiased. Report covariate balance, the Neyman standard error, the Lin (2013) covariate-adjusted estimate, an exact randomisation test that does not rely on large samples, and the minimum detectable effect.",
                 steps=["Design and balance", "Difference in means, adjustment and Lin", "Randomisation inference and power", "Subgroups and multiple testing", "Write the results"],
                 lec=[],
                 q=("Treatment was randomised", "Randomised experiments: balance, adjustment, randomisation inference")),
    "mediation": dict(key="MED", short="Mediation",
                 name="Causal mediation analysis", when="A treatment works and you want to know how much of the effect runs through a channel, and how sensitive that split is",
                 why="Split the total effect into the average causal mediation effect (through the mediator) and the average direct effect, with bootstrap intervals and an interaction option. The split needs sequential ignorability, which randomising the treatment does not secure, so report the sensitivity analysis: the error correlation at which the mediated effect vanishes.",
                 steps=["Assumptions and the mediator", "ACME, ADE and the total effect", "Sensitivity to an unmeasured confounder", "Interaction between treatment and mediator", "Robustness and the write-up"],
                 lec=[],
                 q=("I want to know through which channel a treatment works", "Causal mediation analysis")),
    "lee-bounds": dict(key="LEE", short="Lee bounds",
                 name="Lee bounds for sample selection and attrition", when="The outcome is seen only for some units and treatment changes who is seen, as with wages, test scores or survey attrition",
                 why="Randomisation does not fix selection into the observed sample. Trim the arm with the higher selection rate to bound the effect for the always-selected, compare with worst-case bounds, and run a placebo on a pre-treatment outcome.",
                 steps=["Assumptions and selection", "Trimming bounds and bootstrap intervals", "Worst-case bounds for comparison", "Placebo on a pre-treatment outcome", "Write the results"],
                 lec=[],
                 q=("The outcome is observed only for some units, and treatment changes who", "Lee bounds for sample selection and attrition")),
    "quantile-effects": dict(key="QTE", short="Quantile effects",
                 name="Distributional effects: quantile treatment effects and KS tests", when="The average effect hides who gains, and you want the effect along the outcome distribution",
                 why="Estimate the treated-minus-control difference at each quantile with bootstrap intervals, add conditional quantile regressions with covariates, and test with Kolmogorov-Smirnov statistics whether the distributions differ and whether one dominates the other.",
                 steps=["Design and rank invariance", "Outcome distribution", "Quantile treatment effects", "Conditional quantile regression", "Distribution tests and robustness"],
                 lec=[],
                 q=("I want to know who gains, not only the average gain", "Distributional effects: quantile treatment effects")),
    "bartik": dict(key="BARTIK", short="Shift-share IV",
                 name="Shift-share (Bartik) instrumental variables", when="Regions differ in exposure to common industry shocks through initial shares",
                 why="Instrument a regional change with the exposure-weighted sum of national shocks. Show the first stage, compare OLS and 2SLS, and add what a modern shift-share paper needs: Rotemberg weights, exposure-robust standard errors, shock balance and pre-trend checks, and leave-one-out sensitivity.",
                 steps=["Identification logic: shares or shocks", "Build the instrument and look at the first stage", "OLS against 2SLS", "Rotemberg weights", "Exposure-robust inference", "Pre-trend, balance and leave-one-out checks"],
                 lec=[],
                 q=("Regions differ in exposure to common industry shocks", "Shift-share (Bartik) instrumental variables")),
    'continuous-did': dict(key='CDID', short='Non-binary DiD',
                 name="DiD with a non-binary treatment (de Chaisemartin-D'Haultfoeuille)", when='The treatment is a dial, not a switch: it takes several values, changes at different times and may change again',
                 why='Two-way fixed effects then puts negative weights on some effects. Measure those weights, compare each unit after its first treatment change with units at the same baseline that have not changed yet, normalise the effects per unit of treatment and test placebos before the change.',
                 steps=['Design and treatment paths', 'Two-way FE weights', 'Dynamic effects and normalised effects', 'Placebo and equality tests', 'Robustness and a second outcome'],
                 lec=[],
                 q=('My treatment takes several values or changes more than once', 'DiD with a non-binary treatment')),
    'fuzzy-did-cic': dict(key='FDID', short='Fuzzy DiD / CiC',
                 name='Fuzzy DiD and changes-in-changes', when='A policy changed treatment intensity more in one group, and you care about the whole outcome distribution',
                 why='Divide the outcome DiD by the treatment DiD to get the effect per unit of treatment (Wald-DiD), and estimate the changes-in-changes model of Athey and Imbens, which allows the time effect to differ along the distribution and gives quantile effects and bounds for discrete outcomes.',
                 steps=['First stage and composition', 'DiD and Wald-DiD', 'Changes-in-changes and quantile effects', 'Diagnostics', 'Robustness in another group'],
                 lec=[],
                 q=('Treatment intensity changed more in one group than in another', 'Fuzzy DiD and changes-in-changes')),
    'diff-in-disc': dict(key='DDISC', short='Diff-in-disc',
                 name='Difference in discontinuities', when='A reform changed what happens at a threshold where other things also change',
                 why='The jump at the cutoff before the reform measures everything else that changes there; the difference between the jumps after and before isolates the reform. Check sorting in both periods, use one bandwidth, run placebo cutoffs and a donut.',
                 steps=['Density and covariate checks', 'Common bandwidth', 'Jumps before and after, and their difference', 'Placebo cutoffs', 'Robustness and subgroups'],
                 lec=[],
                 q=('A reform changed what happens at a cutoff where other rules also apply', 'Difference in discontinuities')),
    'g-methods': dict(key='GMETH', short='G-methods',
                 name='G-methods: IP weighting, g-formula and g-estimation', when='Treatment is not randomised, the confounders are measured, and some outcomes are missing',
                 why='Estimate the average effect by weighting (a marginal structural model with stabilised and censoring weights), by modelling the outcome and standardising (the g-formula), and by g-estimation of a structural nested model, then check balance and the weights.',
                 steps=['Confounders, overlap and censoring', 'IP weighting', 'G-formula and g-estimation', 'Balance and weight diagnostics', 'Effect modification'],
                 lec=[],
                 q=('I want the average effect from observational data with censoring', 'G-methods: IP weighting, g-formula and g-estimation')),
    'late-diagnostics': dict(key='LATE', short='LATE diagnostics',
                 name='LATE diagnostics: IV validity, strata and compliers', when='Binary treatment and instrument, heterogeneous effects, and readers will ask whom the IV estimate describes',
                 why='Test the testable implications of exclusion and monotonicity, estimate the Wald and 2SLS effects with Anderson-Rubin sets, recover potential-outcome means for compliers, always-takers and never-takers, and describe compliers with kappa weights.',
                 steps=['First stage and balance', 'Testable implications of validity', 'Wald, 2SLS and Anderson-Rubin', 'Strata and overidentification', 'Complier characteristics'],
                 lec=[],
                 q=('I need to show what my IV estimate means and for whom', 'LATE diagnostics')),
    'many-instruments': dict(key='MIV', short='Many instruments',
                 name='Many-instrument IV: LIML, Fuller, JIVE and Bekker standard errors', when='Many instruments, each weak, for example an instrument interacted with region or cohort dummies',
                 why='2SLS with many weak instruments drifts toward OLS and its standard errors are too small. Compare LIML, Fuller, jackknife IV, split-sample IV and post-lasso IV with many-instrument standard errors, and trace the estimates as instruments are added.',
                 steps=['Instrument strength and the concentration parameter', '2SLS against LIML and Fuller', 'JIVE, split-sample and post-lasso IV', 'Bekker standard errors', 'Estimates by number of instruments'],
                 lec=[],
                 q=('I have many weak instruments', 'Many-instrument IV')),
    'plausibly-exogenous': dict(key='PEXO', short='Plausibly exogenous IV',
                 name='Plausibly exogenous IV and omitted-variable sensitivity', when='The instrument might affect the outcome directly, or OLS might miss a confounder, and you need to show how wrong the assumption would have to be',
                 why='Replace the exclusion restriction by a range or a prior for the direct effect of the instrument and report the union of intervals and the local-to-zero interval (Conley, Hansen and Rossi). For OLS, measure the confounding needed to remove the estimate with Oster\'s delta and the robustness values and benchmark bounds of Cinelli and Hazlett.',
                 steps=['First stage, reduced form and Hausman test', 'OLS, 2SLS, union of intervals and local-to-zero', 'Robustness values and Oster delta', 'Benchmark bounds', 'Breakdown direct effect and Rmax'],
                 lec=[],
                 q=('My instrument or my controls may not be fully valid', 'Plausibly exogenous IV and sensitivity analysis')),
    'marginal-treatment-effects': dict(key='MTE', short='Marginal treatment effects',
                 name='Marginal treatment effects by local IV', when='Effects differ across people, people choose on their gains, and you want ATE, ATT, ATU and policy-relevant effects from one curve',
                 why='Estimate the propensity score, check its support, fit the marginal treatment effect curve by local instrumental variables and derive ATE, ATT, ATU and policy-relevant effects as weighted averages of it. Test for essential heterogeneity and compare polynomial and normal specifications.',
                 steps=['Choice equation and support of the propensity score', 'Local IV fit of the MTE', 'ATE, ATT, ATU, MPRTE and PRTE', 'Test of essential heterogeneity', 'Weights and robustness to the specification'],
                 lec=[],
                 q=('Effects differ and people choose treatment on their gains', 'Marginal treatment effects')),
    'augmented-synthetic-control': dict(key='ASCM', short='Augmented SCM',
                 name='Augmented synthetic control with staggered adoption', when='Many units adopt at different dates, a never-treated pool exists, and parallel trends is doubtful',
                 why='Fit synthetic-control weights for every adopting unit with partial pooling of the average pre-adoption path, remove the remaining imbalance with a ridge outcome model, and average the gaps by event time with jackknife standard errors. Compare with two-way fixed effects and a never-treated DiD.',
                 steps=['Pre-trends and the donors\' convex hull', 'Pooling and augmentation', 'Event-time effects with jackknife errors', 'Fit and weight diagnostics', 'Pooling, augmentation and placebo checks'],
                 lec=[],
                 q=('Several units adopt at different dates and I want synthetic controls', 'Augmented synthetic control with staggered adoption')),
    'dose-response': dict(key='DOSE', short='Dose-response',
                 name='Dose-response with the generalized propensity score', when='The treatment is a continuous dose and you want the whole dose-response curve',
                 why='Model the dose given the covariates, compute the generalized propensity score, check balance by blocking and weighted correlations, and estimate the curve with the Hirano-Imbens GPS regression, stabilised IPW, subclassification and OLS, reading disagreement among them as part of the answer.',
                 steps=['Treatment model and normality', 'Balance before and after the GPS', 'GPS regression, IPW and subclassification', 'Outcome-model diagnostics', 'Marginal effects along the dose'],
                 lec=[],
                 q=('My treatment is a continuous dose', 'Dose-response with the generalized propensity score')),
    'iv-quantile': dict(key='IVQR', short='IV quantile regression',
                 name='IV quantile regression and complier quantile effects', when='The treatment is endogenous and you want effects at different points of the outcome distribution',
                 why='Estimate structural quantile effects by inverse quantile regression with weak-instrument-robust confidence sets, compare with exogenous quantile regression and 2SLS, and check with unconditional complier quantile effects that do not need rank similarity.',
                 steps=['First stage and non-compliance', 'Quantile regression and IVQR', 'Dual confidence sets', 'Complier quantile effects', 'Objective profile and robustness'],
                 lec=[],
                 q=('My treatment is endogenous and I care about the whole distribution', 'IV quantile regression')),
}


def js(s):
    return "'" + s.replace("\\", "\\\\").replace("'", "\\'") + "'"


def patch_tool(path, slug):
    e = EXTRA[slug]; k = e["key"]
    s = path.read_text()
    if f"\n {k}:{{name:" in s:
        if f"{k}:{js(slug)}" not in s:
            s = re.sub(r"(const GUIDE=\{[^}]*)\};", lambda m: m.group(1) + f",{k}:{js(slug)}}};", s, count=1)
            path.write_text(s)
        return False
    lec = "[" + ",".join(f"[{js(a)},{js(b)}]" for a, b in e["lec"]) + "]"
    steps = "[" + ",".join(js(x) for x in e["steps"]) + "]"
    s = s.replace("\n};\nconst $=s=>document", f",\n {k}:{{name:{js(e['name'])},short:{js(e['short'])},when:{js(e['when'])},why:{js(e['why'])},steps:{steps},lec:{lec}}}\n}};\nconst $=s=>document", 1)
    s = re.sub(r"(const GUIDE=\{[^}]*)\};", lambda m: m.group(1) + f",{k}:{js(slug)}}};", s, count=1)
    first = "oth:[" not in s
    if first:
        s = s.replace("as:[380,92,200,'How is treatment assigned?'],", "as:[380,92,200,'How is treatment assigned?'],oth:[380,160,124,'More designs',1],", 1)
        s = s.replace("['as','ot'],['cut','rdc']", "['as','ot'],['as','oth'],['cut','rdc']", 1)
        s = s.replace("TL={start:'Your design',", "TL={oth:'More designs',start:'Your design',", 1)
        s = s.replace("function pathTo(m){const S=['start','as'];", "const OTHER=[/*OTHER*/];\nfunction pathTo(m){const S=['start','as'];if(OTHER.includes(m))return S.concat(['oth']);", 1)
        s = s.replace("'NT',['start','as','ot']]]},", "'NT',['start','as','ot']],['Something else: event-study dynamics, matching, shift-share, synthetic DiD','Other designs','qx',['start','as','oth']]]},\n qx:{t:'What is the goal?',o:[/*QX*/]},", 1)
    s = s.replace("/*OTHER*/", f"{js(k)},/*OTHER*/", 1)
    s = s.replace("/*QX*/", f"[{js(e['q'][0])},{js(e['q'][1])},{js(k)}],/*QX*/", 1)
    path.write_text(s)
    return True


def patch_others(slug):
    e = EXTRA[slug]; link = f'<a class="" href="{slug}.html">{e["short"]}</a>'
    for p in sorted(CD.glob("*.html")):
        if p.name in ("index.html", f"{slug}.html"):
            continue
        s = p.read_text()
        i = s.find('<div class="others">')
        if i < 0 or f'href="{slug}.html"' in s[i:i + 3000]:
            continue
        j = s.find("</div></div>", i)
        p.write_text(s[:j] + link + s[j:])


def add_card(slug):
    f = ROOT / "tools" / "og_cards_site.json"
    cards = json.loads(f.read_text())
    out = f"assets/og/causal-inference-guide/{slug}.jpg"
    if any(c["out"] == out for c in cards):
        return
    head = (HERE / "guides" / f"{slug}.md").read_text().split("\n---\n", 1)[0]
    meta = {k.strip(): v.strip() for k, v in (l.split(":", 1) for l in head.strip().splitlines())}
    cards.append(dict(out=out, kicker="Causal Inference Guide · Model guide", title=meta["title"], sub="A step-by-step guide to writing the empirical paper, with Python code, real output and sample text."))
    f.write_text(json.dumps(cards, ensure_ascii=False, indent=1))


def main():
    for slug in sys.argv[1:]:
        add_card(slug)
        for f in (HERE / "template.html", CD / "index.html"):
            patch_tool(f, slug)
        patch_others(slug)
        print("registered", slug)


if __name__ == "__main__":
    main()
