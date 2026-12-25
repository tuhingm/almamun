#!/usr/bin/env python3
"""Cross-link course lectures with the method guides, OES models and each other.

Run after the page builders (it is safe to run repeatedly; it replaces its own marked blocks).

1. Every lecture of the courses in MAP gets a "Connected resources" box before its reading list,
   written into both the .md source and the generated .html, so a rebuild keeps it.
2. Each method guide page gets a "Taught in the courses" block listing the lectures that use it.
3. Lectures that are related across courses link to each other in both directions.

The only edits are the blocks between <!--course-links--> and <!--/course-links-->.
"""
import html, importlib.util, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
S, E = "<!--course-links-->", "<!--/course-links-->"
esc = html.escape

spec = importlib.util.spec_from_file_location("bc", ROOT / "tools/build_courses.py")
bc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bc)

COURSES = {
    "econometrics": "Econometrics", "statistics": "Statistics", "calculus": "Calculus",
    "advanced-macroeconomics": "Advanced Macroeconomics", "finance": "Finance",
    "monetary-economics": "Monetary Economics", "dsge-modelling": "DSGE Modelling",
}
E_, S_, C_, A_, F_, M_, D_ = ("econometrics", "statistics", "calculus", "advanced-macroeconomics",
                              "finance", "monetary-economics", "dsge-modelling")

# lecture -> OES model ids (method guide + online tool), Statistics Division guide slugs,
# DSGE guide pages, whether to link the DSGE Lab, and related lectures in other courses.
MAP = {
    E_: {
        1: dict(oes="ols", rel=[(S_, 9), (C_, 8)]),
        2: dict(oes="ols wildboot", rel=[(S_, 3), (S_, 5)]),
        3: dict(oes="ols plm"),
        4: dict(oes="ols wildboot"),
        5: dict(oes="iv_gmm iv weakiv"),
        6: dict(oes="systems iv_gmm"),
        7: dict(oes="pols fe re cre twfe hausman_taylor", rel=[(S_, 12)]),
        8: dict(oes="diff_gmm sys_gmm"),
        9: dict(oes="arima forecast_eval"),
        10: dict(oes="unitroot bp kss_ur"),
        11: dict(oes="var svar lp proxy_svar maxshare_svar", rel=[(M_, 14)]),
        12: dict(oes="cointegration vecm ardl ardl_boot", rel=[(F_, 15)]),
        13: dict(oes="did staggered eventstudy scm rdd matching", rel=[(S_, 7)]),
        14: dict(oes="wildboot fdr experiment", rel=[(S_, 14), (S_, 3)]),
        15: dict(oes="logit_probit ivprobit paneldiscrete", rel=[(S_, 9)]),
        16: dict(oes="multinomial ordered choice", rel=[(S_, 9)]),
        17: dict(oes="count zero_count tobit heckman", rel=[(S_, 9)]),
        18: dict(stat="kaplan-meier cox-ph aft parametric-survival fine-gray"),
        19: dict(oes="spatial spatial_cs", rel=[(E_, 7)]),
        20: dict(oes="quantile pquant", rel=[(E_, 2)]),
        21: dict(oes="factors", stat="pca efa", rel=[(S_, 13)]),
    },
    S_: {
        3: dict(stat="bootstrap"),
        5: dict(oes="fdr"),
        6: dict(oes="bayes_reg bayes_shrink", rel=[(D_, 28)]),
        7: dict(oes="experiment", stat="power"),
        8: dict(oes="fdr", stat="anova-one-way anova-two-way ancova anova-repeated-measures"),
        9: dict(oes="ols logit_probit count glm"),
        10: dict(stat="mann-whitney wilcoxon kruskal-wallis friedman kendall-tau permutation bootstrap"),
        11: dict(oes="experiment", stat="power"),
        12: dict(oes="hier_panel", stat="lmm glmm gee icc"),
        13: dict(oes="factors", stat="pca efa cfa lda cca"),
        14: dict(oes="wildboot", stat="bootstrap permutation power"),
    },
    C_: {
        2: dict(rel=[(F_, 6)]),
        4: dict(rel=[(A_, 10), (D_, 22)]),
        9: dict(oes="portfolio", rel=[(A_, 1), (F_, 3)]),
        10: dict(oes="portfolio", rel=[(F_, 3), (A_, 1)]),
        12: dict(rel=[(S_, 1), (S_, 2)]),
        13: dict(rel=[(A_, 3), (D_, 4)]),
        14: dict(rel=[(A_, 6), (D_, 9)]),
    },
    A_: {
        1: dict(rel=[(D_, 4), (M_, 2)]),
        2: dict(oes="prodfun", rel=[(D_, 6)]),
        3: dict(oes="growth", rel=[(D_, 4)]),
        4: dict(dg="rbc", lab=1, rel=[(D_, 5), (M_, 3)]),
        5: dict(dg="nk", rel=[(D_, 8), (M_, 4)]),
        6: dict(dg="nk", lab=1, rel=[(D_, 8), (D_, 9), (M_, 5)]),
        7: dict(dg="optimal zlb", rel=[(D_, 10), (D_, 11), (D_, 24), (M_, 6), (M_, 7), (M_, 10)]),
        8: dict(rel=[(D_, 18), (M_, 11)]),
        9: dict(dg="soe", rel=[(D_, 12), (M_, 8)]),
        10: dict(dg="higher", lab=1, rel=[(D_, 3), (D_, 22), (D_, 25)]),
        11: dict(dg="estimation identification", oes="tvp_regression", rel=[(D_, 27), (D_, 28), (M_, 13)]),
        12: dict(rel=[(D_, 33), (M_, 12)]),
        13: dict(rel=[(D_, 33), (M_, 12)]),
        14: dict(dg="medium", rel=[(D_, 30), (D_, 32), (D_, 36)]),
    },
    F_: {
        2: dict(),
        3: dict(oes="portfolio"),
        4: dict(oes="capm ols", rel=[(E_, 1)]),
        5: dict(oes="capm"),
        6: dict(oes="nelson_siegel"),
        7: dict(oes="nelson_siegel"),
        12: dict(oes="connectedness tvp_connectedness"),
        13: dict(oes="var_es evt garch"),
        15: dict(oes="garch dcc vol_eval bubble cointegration forecast_eval", rel=[(E_, 9)]),
    },
    M_: {
        1: dict(oes="ucsv"),
        3: dict(rel=[(D_, 3)]),
        4: dict(rel=[(A_, 5), (D_, 8)]),
        5: dict(dg="nk", lab=1, rel=[(A_, 6), (D_, 8), (D_, 9)]),
        6: dict(dg="optimal", rel=[(A_, 7), (D_, 10)]),
        7: dict(dg="optimal", oes="hlw_rstar", rel=[(A_, 7), (D_, 9), (D_, 23)]),
        8: dict(dg="soe", rel=[(A_, 9), (D_, 12)]),
        9: dict(rel=[(D_, 15), (D_, 16)]),
        10: dict(dg="zlb", rel=[(A_, 7), (D_, 11), (D_, 24)]),
        11: dict(rel=[(A_, 8), (D_, 18)]),
        12: dict(rel=[(A_, 12), (A_, 13), (D_, 33), (D_, 20)]),
        13: dict(dg="estimation", oes="tvp_regression", rel=[(A_, 11), (D_, 27), (D_, 28)]),
        14: dict(oes="var svar proxy_svar lp lp_iv sign_bvar", rel=[(E_, 11)]),
        15: dict(oes="quantile ucsv hlw_rstar"),
    },
}
# Further reading: guides and OES models that go beyond what a lecture teaches (oes ids / stat-guide slugs).
MORE = {
    E_: {
        3: ("kernreg pspline", ""),
        5: ("ivprobit bartik bayes_iv sensitivity", ""),
        7: ("fd fedk pcse fgls ife pquant paneldiscrete spatial spatial_cs", ""),
        8: ("pmg mg amg csardl dpthresh", ""),
        9: ("unobserved bn_filter bsts forecast_comb forecast_race mcs seasonal spectral longmemory wavelet midas dfm_nowcast", ""),
        10: ("ms_reg ms_ar persistence tar str pstr pthresh changepoint bayes_ms bayes_mc punitroot", ""),
        11: ("svar_het svar_ica svar_hist pvar gvar qvar plp granger_ty dh_causality tvar tvar_copula msvar mspvar", ""),
        12: ("nardl qardl fourier_coint tar_coint pcoint pfmols panel_nardl asym_causality", ""),
        13: ("did_imputation did_switching did_continuous lpdid diff_disc rkd bunching mte its gsc sdid bayes_scm mediation leebounds qte hetero", ""),
        14: ("spec_curve nnet rf xgb svr krls stacking interpret classify dml_plr dml_irm dml_iv causal_forest", ""),
    },
    S_: {
        6: ("bma bayes_qr bayes_binary bayes_count changepoint", ""),
        8: ("", "manova mancova"),
        9: ("lasso ridge enet dsel ordered multinomial tobit heckman zero_count choice", "kaplan-meier cox-ph aft fine-gray parametric-survival"),
        10: ("kde robreg", ""),
        13: ("cluster classify", "correspondence-analysis sem"),
        14: ("", "meta-fixed meta-random"),
    },
    C_: {
        4: ("opt_soc opt_golden opt_newton", ""),
        8: ("opt_newton opt_gd opt_bfgs opt_nm", ""),
        9: ("opt_lagrange opt_envelope", ""),
        10: ("opt_nlp opt_qp opt_barrier opt_dual opt_lp", ""),
        13: ("opt_control", ""),
        14: ("opt_dp opt_lqr", ""),
    },
    A_: {
        2: ("sfa dea prodfn markup", ""),
        3: ("malmquist dev_accounting convergence_clubs", ""),
        4: ("ms_dfm okun", ""),
        5: ("nkpc", ""),
        7: ("policy_rule opt_loss opt_frontier opt_zlb opt_lqr", ""),
        8: ("fiscal_reaction", ""),
        9: ("uip saving_investment", ""),
        10: ("opt_dp opt_lqr", ""),
        12: ("inequality", ""),
        11: ("bvar favar mabvar mfbvar", ""),
    },
    F_: {
        3: ("opt_qp", ""),
        4: ("fama_macbeth portfolio_sorts", ""),
        11: ("predictive fin_event", ""),
        12: ("covar mes_srisk early_warning cross_quantilogram qvar", ""),
        13: ("covar mes_srisk cross_quantilogram", ""),
        15: ("har garch_midas figarch longmemory wavelet qq freq_causality granger_ty", ""),
    },
    M_: {
        1: ("seasonal", ""),
        4: ("nkpc", ""),
        6: ("opt_loss opt_frontier", ""),
        7: ("policy_rule opt_lqr", ""),
        8: ("uip", ""),
        10: ("opt_zlb", ""),
        11: ("fiscal_reaction", ""),
        12: ("inequality", ""),
        13: ("bvar", ""),
        14: ("bvar favar blp tvpvar mabvar", ""),
        15: ("mfbvar dfm_nowcast midas ms_tvtp", ""),
    },
}

# Interactive tools that fit a lecture: "maker:<preset>" opens the Model Maker with that starting model, "lab:<id>" a model of the
# DSGE Lab library, "hank", "scenario" and "clean" the other labs. DSGE lectures get the library models that belong to them by themselves.
TOOLS = {
    D_: {5: "maker:rbc", 6: "maker:rbc", 7: "lab:c-rbc", 8: "maker:nk", 9: "maker:nk", 10: "lab:m-ramsey lab:m-disc", 11: "maker:nk", 12: "maker:small", 13: "maker:trade maker:euro",
         15: "maker:credit", 16: "maker:credit", 18: "maker:medium", 20: "maker:tank hank", 21: "maker:green", 22: "lab:m-risk", 23: "lab:m-osr", 24: "lab:m-zlb", 26: "lab:m-ident",
         28: "lab:m-as", 29: "maker:medium", 30: "maker:medium", 31: "lab:m-as", 33: "hank lab:m-hank", 36: "maker:medium"},
    A_: {4: "lab:c-rbc maker:rbc", 5: "maker:nk", 6: "lab:c-nk3 maker:nk", 7: "lab:m-osr lab:m-ramsey", 8: "lab:c-fiscal", 9: "lab:c-soe_ditr maker:small", 10: "lab:m-risk", 11: "lab:m-as lab:m-ident",
         12: "hank lab:m-hank maker:tank", 13: "hank lab:m-hank", 14: "maker:medium scenario"},
    M_: {2: "maker:cash", 3: "maker:cash", 4: "maker:nk", 5: "lab:c-nk3 maker:nk", 6: "lab:c-ramsey_commit lab:m-disc", 7: "lab:m-osr maker:nk", 8: "lab:c-soe_peg maker:small", 9: "lab:c-fa_bgg maker:credit",
         10: "lab:m-zlb lab:c-fg_base", 11: "lab:c-fiscal", 12: "hank lab:m-hank maker:tank", 13: "lab:m-as", 15: "scenario lab:m-cond"},
    E_: {1: "clean", 6: "scenario", 7: "clean", 9: "clean scenario"},
    S_: {13: "clean"},
    F_: {15: "clean"},
}
PRESET = {"rbc": "real business cycle", "nk": "basic New Keynesian", "medium": "medium-scale New Keynesian", "tank": "two-agent economy", "credit": "financial accelerator", "green": "energy and carbon tax",
          "small": "small open economy", "trade": "two countries and tariffs", "euro": "currency union", "cash": "money"}
LIB = json.loads((ROOT / "oes/dsge/library.json").read_text())
LABM = {m["id"]: m for m in LIB["models"] + LIB["methods"]}


def tool_row(c, n, up):
    """Links to the interactive tools for one lecture, in the order lab, maker, others."""
    page = f'teaching/{c}/lectures/{LEC[(c, n)]["base"]}.html'
    keys = ["lab:" + m["id"] for m in LIB["models"] if m.get("page") == page] + TOOLS.get(c, {}).get(n, "").split()
    out = []
    for k in dict.fromkeys(keys):
        a, _, b = k.partition(":")
        if a == "lab":
            out.append(f'<a href="{up}oes/dsge/index.html#model={b}">{esc(LABM[b]["name"])}</a> (DSGE Lab)')
        elif a == "maker":
            out.append(f'<a href="{up}oes/model-maker.html#preset={b}">Build your own: {PRESET[b]}</a> (Model Maker)')
        else:
            out.append({"hank": f'<a href="{up}oes/hank/index.html">HANK Lab</a>', "scenario": f'<a href="{up}oes/scenario/index.html">Equation systems and scenarios</a>',
                        "clean": f'<a href="{up}oes/data-cleaning.html">Data Cleaning Lab</a>'}[a])
    return " · ".join(out)


DG = {"rbc": "RBC model", "nk": "New Keynesian model", "optimal": "Optimal monetary policy",
      "soe": "Small open economy", "higher": "Higher-order solutions", "zlb": "Zero lower bound",
      "identification": "Identification", "estimation": "Bayesian estimation", "medium": "Medium-scale model"}

CAT = json.loads((ROOT / "oes/engine/catalog.json").read_text())["models"]
CATD = {m["id"]: m for m in CAT}
STAT = {pathlib.Path(m["guide"]).stem: m for m in json.loads((ROOT / "oes/engine/stat_catalog.json").read_text())["models"]}

# lecture directory
LEC = {}
for c in COURSES:
    for f in sorted((ROOT / f"teaching/{c}/lectures").glob("*.md")):
        n = int(f.name[:2])
        t = re.sub(r"^#\s*(Lecture|Week)\s+\d+\s*[—-]\s*", "", f.read_text().split("\n")[0]).strip()
        LEC[(c, n)] = dict(title=t, base=f.stem, md=f, html=f.with_suffix(".html"))

# symmetric related-lecture relation
REL = {}
for c, lecs in MAP.items():
    for n, d in lecs.items():
        for r in d.get("rel", []):
            assert r in LEC, (c, n, r)
            REL.setdefault((c, n), set()).add(r)
            REL.setdefault(r, set()).add((c, n))

OLD_H = re.compile(re.escape(S) + r".*?" + re.escape(E) + r"\n?", re.S)
READ_MD = re.compile(r"\n## (Further reading|Reading)\n")
READ_HTML = re.compile(r'<section class="box reading"><h2 id="(?:further-)?reading">')
OLD = re.compile(r"\n*" + re.escape(S) + r".*?" + re.escape(E) + r"\n*", re.S)


def lec_link(c, n, frm):
    L = LEC[(c, n)]
    return f'<a href="{frm}../../{c}/lectures/{L["base"]}.html">{esc(COURSES[c])}, Lecture {n}: {esc(L["title"])}</a>'


def block(c, n, d, lec_rel):
    """HTML for one lecture's box; links are relative to teaching/<c>/lectures/."""
    up = "../../../"
    rows = []
    tools = []
    for i in d.get("oes", "").split():
        m = CATD[i]
        tools.append(f'<a href="{up}{m["guide"]}">{esc(m["name"])}</a> (<a href="{up}oes/index.html#{i}">run online</a>)' if m.get("guide") else f'<a href="{up}oes/index.html#{i}">{esc(m["name"])}</a>')
    if tools:
        rows.append(("Method guides and online tools", " · ".join(tools)))
    st = [f'<a href="{up}stat-guide/{s}.html">{esc(STAT[s]["name"])}</a>' for s in d.get("stat", "").split()]
    if st:
        rows.append(("Statistics Division guides", " · ".join(st)))
    mo, sm = MORE.get(c, {}).get(n, ("", ""))
    more = [f'<a href="{up}{CATD[i]["guide"]}">{esc(CATD[i]["name"])}</a>' for i in mo.split() if CATD[i].get("guide")]
    only = [f'<a href="{up}oes/index.html#{i}">{esc(CATD[i]["name"])}</a>' for i in mo.split() if not CATD[i].get("guide")]
    more += [f'<a href="{up}stat-guide/{x}.html">{esc(STAT[x]["name"])}</a>' for x in sm.split()]
    if more:
        rows.append(("Further reading in the guides", " · ".join(more)))
    if only:
        rows.append(("More models to run online", " · ".join(only)))
    run = tool_row(c, n, up)
    if run:
        rows.append(("Work with it online", run))
    dg = [f'<a href="{up}dsge-guide/{g}.html">{DG[g]}</a>' for g in d.get("dg", "").split()]
    if dg:
        rows.append(("DSGE Guide", " · ".join(dg)))
    if lec_rel:
        rows.append(("Related lectures" if c != D_ else "Lectures", " · ".join(f'<a href="../../{rc}/lectures/{LEC[(rc, rn)]["base"]}.html">{esc(COURSES[rc])}, Lecture {rn}: {esc(LEC[(rc, rn)]["title"])}</a>'
                                                  for rc, rn in sorted(lec_rel, key=lambda x: (list(COURSES).index(x[0]), x[1])))))
    title = "Related lectures in other courses" if c == D_ and len(rows) == bool(lec_rel) else "Connected resources"
    inner = f"<p><strong>{title}</strong></p>" + "".join(f"<p><strong>{k}:</strong> {v}</p>" for k, v in rows)
    return f'<div class="remark">{inner}</div>'


changed = 0
used_more = {}
used = {}   # guide path -> list of (course, n)
for c in COURSES:
    keys = sorted(set(MAP.get(c, {})) | set(MORE.get(c, {})) | {n for (cc, n) in REL if cc == c} | set(TOOLS.get(c, {})) | {n for (cc, n) in LEC if cc == c and tool_row(c, n, "")})
    for n in keys:
        d = MAP.get(c, {}).get(n, {})
        rel = REL.get((c, n), set())
        if not (d.get("oes") or d.get("stat") or d.get("dg") or d.get("lab") or rel or MORE.get(c, {}).get(n) or tool_row(c, n, "")):
            continue
        L = LEC[(c, n)]
        blk = block(c, n, d, rel)
        for i in d.get("oes", "").split():
            CATD[i].get("guide") and used.setdefault(CATD[i]["guide"], []).append((c, n))
        for s in d.get("stat", "").split():
            used.setdefault(f"stat-guide/{s}.html", []).append((c, n))
        for g in d.get("dg", "").split():
            used.setdefault(f"dsge-guide/{g}.html", []).append((c, n))
        mo, sm = MORE.get(c, {}).get(n, ("", ""))
        for i in mo.split():
            CATD[i].get("guide") and used_more.setdefault(CATD[i]["guide"], []).append((c, n))
        for x in sm.split():
            used_more.setdefault(f"stat-guide/{x}.html", []).append((c, n))
        # markdown source
        md = OLD.sub("\n\n", L["md"].read_text())
        mm = READ_MD.search(md)
        assert mm and len(READ_MD.findall(md)) == 1, L["md"]
        text = md[:mm.start()].rstrip("\n") + f"\n\n{S}\n\n{blk}\n\n{E}\n" + md[mm.start():]
        if text != L["md"].read_text():
            L["md"].write_text(text); changed += 1
        # generated html (same fragment a rebuild would produce)
        h = L["html"].read_text()
        h = OLD_H.sub("", h)
        frag = bc.md_to_html(f"{S}\n\n{blk}\n\n{E}\n")
        hm = READ_HTML.search(h)
        assert hm and len(READ_HTML.findall(h)) == 1, L["html"]
        new = h[:hm.start()] + frag.strip() + h[hm.start():]
        if new != L["html"].read_text():
            L["html"].write_text(new)

# guide pages: "Taught in the courses"
def put(path, blockhtml, anchors):
    f = ROOT / path
    s = OLD_H.sub("", f.read_text(encoding="utf-8"))
    for a in anchors:
        if a in s:
            f.write_text(s.replace(a, blockhtml + a, 1), encoding="utf-8"); return True
    print("anchor missing:", path); return False


order = list(COURSES)
pages = sorted(set(used) | set(used_more))
for page in pages:
    if page.startswith("dsge-guide/"):
        continue   # already links to the DSGE lectures
    rel = "../"
    parts = []
    for label, src in (("Taught in the courses", used), ("Further reading in the courses", used_more)):
        lecs = sorted(set(src.get(page, [])), key=lambda x: (order.index(x[0]), x[1]))
        if lecs:
            parts.append((label, [f'<a href="{rel}teaching/{c}/lectures/{LEC[(c, n)]["base"]}.html">{esc(COURSES[c])}, Lecture {n}: {esc(LEC[(c, n)]["title"])}</a>' for c, n in lecs]))
    if page.startswith("stat-guide/"):
        b = S + "".join(f"<section><h2>{l}</h2><ul>" + "".join(f"<li>{x}</li>" for x in xs) + "</ul></section>" for l, xs in parts) + E
        put(page, b, ["</div></main>"])
    else:
        b = S + "".join(f'<div class="others"><span class="label">{l}</span><div>' + "".join(xs) + "</div></div>" for l, xs in parts) + E + "\n"
        put(page, b, ["</article></div></main>"])
print("lectures changed:", changed, "guide pages:", len([p for p in pages if not p.startswith("dsge-guide/")]))
