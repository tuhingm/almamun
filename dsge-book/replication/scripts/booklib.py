"""Shared helpers for the book's Python scripts: figures, number macros, tables, log parsing."""
import re, os, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES, FIG, TAB, OUT = [os.path.join(ROOT, d) for d in ("results", "figs", "tables", "outputs")]
for d in (FIG, TAB): os.makedirs(d, exist_ok=True)
COL = ["#1F6F8B", "#B5651D", "#6A4C93", "#2E7D4F", "#B03A2E", "#555555"]
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.prop_cycle": matplotlib.cycler(color=COL), "lines.linewidth": 1.8,
                     "figure.dpi": 150, "axes.grid": True, "grid.alpha": 0.25})
def irf(tag, shock): return pd.read_csv(os.path.join(RES, f"irf_{tag}_{shock}.csv"))
def mom(tag): return pd.read_csv(os.path.join(RES, f"mom_{tag}.csv")).set_index("name")
class Nums:
    """collect numbers computed from runs; written as \\val{key} macros so the text never retypes them"""
    def __init__(self, name): self.name, self.d = name, {}
    def set(self, key, x, nd=2, signed=False):
        if isinstance(x, (str,)): s = x
        else:
            r = round(float(x), nd)
            if r == 0: r = 0.0
            s = f"{abs(r):.{nd}f}"
            if r < 0: s = f"$-{s}$"
            elif signed: s = f"$+{s}$"
        self.d[key] = s
        self.d["m:" + key] = s.replace("$", "") if isinstance(x, str) is False else s  # math-mode form (no dollar signs)
        return s
    def write(self):
        with open(os.path.join(TAB, f"nums_{self.name}.tex"), "w") as f:
            for k, v in self.d.items(): f.write("\\expandafter\\def\\csname v:%s\\endcsname{%s}\n" % (k, v))
def table(name, header, rows, align=None, note=None):
    n = len(header); align = align or "l" + "r" * (n - 1)
    L = ["\\begin{center}", "\\small", "\\renewcommand{\\arraystretch}{1.2}", "\\begin{adjustbox}{max width=\\textwidth}", f"\\begin{{tabular}}{{{align}}}", "\\toprule",
         " & ".join(header) + " \\\\", "\\midrule"]
    for r in rows: L.append(" & ".join(str(c) for c in r) + " \\\\")
    L += ["\\bottomrule", "\\end{tabular}", "\\end{adjustbox}", "\\end{center}"]
    open(os.path.join(TAB, name + ".tex"), "w").write("\n".join(L) + "\n")
def eig_block(logfile, outfile, model=None):
    """copy the real Dynare eigenvalue block (for model number `model`, 1-based) into outputs/"""
    txt = open(os.path.join(OUT, logfile)).read()
    blocks = re.findall(r"(EIGENVALUES:.*?(?:rank condition[^\n]*|Blanchard[^\n]*|\n\n\n))", txt, flags=re.S)
    i = (model or 1) - 1
    b = blocks[i].strip() if i < len(blocks) else "(block not found)"
    open(os.path.join(OUT, outfile), "w").write(b + "\n"); return b
def irf_fig(path, panels, series, xlab="quarters", ncol=None, size=None):
    """panels: list of (title, variable); series: list of (label, df_or_dict_by_var_func)"""
    ncol = ncol or len(panels); nrow = int(np.ceil(len(panels) / ncol))
    fig, ax = plt.subplots(nrow, ncol, figsize=size or (3.0 * ncol, 2.3 * nrow), squeeze=False)
    for k, (title, var) in enumerate(panels):
        a = ax[k // ncol][k % ncol]
        for lab, df, *st in series:
            y = df[var].values if hasattr(df, "columns") else df(var)
            a.plot(np.arange(1, len(y) + 1), y, label=lab, **(st[0] if st else {}))
        a.axhline(0, color="k", lw=0.6); a.set_title(title, fontsize=9)
        if k // ncol == nrow - 1: a.set_xlabel(xlab)
    ax[0][0].legend(fontsize=7, frameon=False)
    fig.tight_layout(); fig.savefig(path); plt.close(fig)
def brk_extract(log, key, outfile, pat=r"Equation number +\d+: .*NaN|ERROR|ERRMSG|eigenvalue\(s\)|rank condition|STEADY|incompatible|Check whether|Warning|WARNING|Error|error"):
    """copy the REAL error lines of a deliberately broken run (between BRKSTART/BRKEND markers) to outputs/outfile"""
    t = open(os.path.join(OUT, log)).read()
    m = re.search(r"BRKSTART %s\n(.*?)BRKEND %s" % (key, key), t, flags=re.S)
    body = m.group(1) if m else "(not found)"
    lines = [l for l in body.splitlines() if re.search(pat, l) and "X13" not in l]
    if not lines and "solved without error" in body: lines = ["(solved without error)"]
    open(os.path.join(OUT, outfile), "w").write("\n".join(lines) + "\n"); return lines
def grab(logfile, start, nlines, outfile, occurrence=1):
    """copy nlines of the real log starting at the occurrence-th line containing `start`"""
    L = open(os.path.join(OUT, logfile)).read().splitlines(); idx = [i for i, l in enumerate(L) if start in l]
    i = idx[occurrence - 1]; open(os.path.join(OUT, outfile), "w").write("\n".join(L[i:i + nlines]) + "\n")
