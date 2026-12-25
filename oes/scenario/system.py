"""Designed and implemented by Dr Tuhin Al Mamun.
OES equation systems: estimate the equations of a macro model, solve all of them together period by period, and compare scenarios.

    run_json(request) -> JSON      request: {"data": csv text, "equations": text, "sample": [from, to], "solve": [from, to], ...}

One equation per line. An equation with coefficients c(1), c(2), ... is estimated (least squares, or two-stage least squares when
instruments follow after @); an equation without coefficients is an identity. The first variable of an equation is the one it explains.
Lags: x(-1). Functions: log, exp, sqrt, abs, max, min, d(x), d(x,0,4), dlog(x), dlog(x,0,4), trend, q1 to q4.
Expressions go through the parser below, never through eval of the text itself. tools/test_scenario.py checks the results."""
import csv
import io
import json
import math
import re

import numpy as np
from scipy import optimize, stats

SPECIAL = {"trend", "q1", "q2", "q3", "q4"}


class SpecError(Exception):
    """Something to correct in the data or the equations."""


# ------------------------------------------------------------------ expressions
TOK = re.compile(r"\s*(?:(\d+\.?\d*(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?)|([A-Za-z_]\w*)|(\*\*|[-+*/^(),]))")
FUN = {"log": np.log, "ln": np.log, "exp": np.exp, "sqrt": np.sqrt, "abs": lambda x: np.where(np.real(x) >= 0, x, -np.asarray(x)),
       "max": lambda a, b: np.where(np.real(a) >= np.real(b), a, b), "min": lambda a, b: np.where(np.real(a) <= np.real(b), a, b)}


class Parser:
    """Text to a tree: ("num", v), ("var", name, lag), ("par", k), ("op", o, a, b), ("neg", a), ("fun", f, args)."""

    def __init__(self, text, where):
        self.where, self.text, self.toks, pos = where, text, [], 0
        text = text.rstrip()
        while pos < len(text):
            m = TOK.match(text, pos)
            if not m:
                raise SpecError(f"{where}: cannot read '{text[pos:pos + 15].strip()}'.")
            self.toks.append(("n", m.group(1)) if m.group(1) else ("id", m.group(2)) if m.group(2) else ("op", m.group(3))); pos = m.end()
        self.i = 0
        if not self.toks:
            raise SpecError(f"{where}: an expression is missing.")
        self.tree = self.sum()
        if self.i < len(self.toks):
            raise SpecError(f"{where}: unexpected '{self.toks[self.i][1]}'.")

    def peek(self):
        return self.toks[self.i][1] if self.i < len(self.toks) else None

    def take(self, want=None):
        if self.i >= len(self.toks) or want and self.toks[self.i][1] != want:
            raise SpecError(f"{self.where}: '{want or 'more text'}' is missing" + (f" before '{self.toks[self.i][1]}'." if self.i < len(self.toks) else " at the end."))
        self.i += 1
        return self.toks[self.i - 1]

    def sum(self):
        a = self.term()
        while self.peek() in ("+", "-"):
            o = self.take()[1]; a = ("op", o, a, self.term())
        return a

    def term(self):
        a = self.unary()
        while self.peek() in ("*", "/"):
            o = self.take()[1]; a = ("op", o, a, self.unary())
        return a

    def unary(self):
        if self.peek() == "-":
            self.take()
            return ("neg", self.unary())
        if self.peek() == "+":
            self.take()
            return self.unary()
        a = self.atom()
        if self.peek() in ("^", "**"):
            self.take()
            return ("op", "**", a, self.unary())
        return a

    def integer(self):
        s = -1 if self.peek() == "-" else 1
        if self.peek() in ("-", "+"):
            self.take()
        k = self.take()
        if k[0] != "n" or "." in k[1]:
            raise SpecError(f"{self.where}: a whole number is needed, for example x(-1).")
        return s * int(k[1])

    def atom(self):
        kind, t = self.take()
        if kind == "n":
            return ("num", float(t))
        if t == "(":
            a = self.sum(); self.take(")")
            return a
        if kind != "id":
            raise SpecError(f"{self.where}: unexpected '{t}'.")
        low = t.lower()
        if self.peek() != "(":
            return ("var", low if low in SPECIAL else t, 0)
        if low == "c" and self.i + 1 < len(self.toks) and self.toks[self.i + 1][0] == "n":
            self.take(); k = self.integer(); self.take(")")
            return ("par", k)
        if low in ("d", "dlog"):
            self.take(); a = self.sum(); n, s = 1, 0
            if self.peek() == ",":
                self.take(); n = self.integer()
                if self.peek() == ",":
                    self.take(); s = self.integer()
            self.take(")")
            if low == "dlog":
                a = ("fun", "log", [a])
            for _ in range(n):
                a = ("op", "-", a, shift(a, -1))
            if s:
                a = ("op", "-", a, shift(a, -s))
            return a
        if low in FUN:
            self.take(); args = [self.sum()]
            while self.peek() == ",":
                self.take(); args.append(self.sum())
            self.take(")")
            if len(args) != (2 if low in ("max", "min") else 1):
                raise SpecError(f"{self.where}: {low}() has the wrong number of arguments.")
            return ("fun", low, args)
        self.take(); k = self.integer(); self.take(")")
        if k > 0:
            raise SpecError(f"{self.where}: {t}({k}) is a lead. This solver works forward in time, so equations may use lags only.")
        return ("var", low if low in SPECIAL else t, k)


def shift(a, k):
    kind = a[0]
    if kind == "var":
        return ("var", a[1], a[2] + k)
    if kind in ("num", "par"):
        return a
    if kind == "op":
        return ("op", a[1], shift(a[2], k), shift(a[3], k))
    if kind == "neg":
        return ("neg", shift(a[1], k))
    return ("fun", a[1], [shift(x, k) for x in a[2]])


def walk(a):
    yield a
    for x in {"op": a[2:], "neg": a[1:], "fun": a[2] if a[0] == "fun" else ()}.get(a[0], ()):
        yield from walk(x)


def code(a, var):
    kind = a[0]
    if kind == "num":
        return repr(a[1])
    if kind == "par":
        return f"p[{a[1]}]"
    if kind == "var":
        return var(a[1], a[2])
    if kind == "neg":
        return f"(-{code(a[1], var)})"
    if kind == "op":
        return f"({code(a[2], var)}{a[1]}{code(a[3], var)})"
    return f"_{a[1]}({','.join(code(x, var) for x in a[2])})"


def function(args, codes):
    env = {"_" + k: v for k, v in FUN.items()}; env["__builtins__"] = {}
    exec(compile(f"def f({args}):\n return [{','.join(codes)}]", "<system>", "exec"), env)              # codes are written by code() only
    return env["f"]


class Equation:
    def __init__(self, line, text):
        self.line, where = line, f"Line {line}"
        name = re.match(r"\s*([A-Za-z][\w ]*?)\s*:\s*(?!=)", text)
        self.name = name.group(1) if name else ""
        body = text[name.end():] if name else text
        body, at, inst = body.partition("@"); self.text = " ".join(body.split())
        sides = body.split("=")
        if len(sides) != 2:
            raise SpecError(f"{where}: an equation needs exactly one '=' sign.")
        self.left, self.right = Parser(sides[0], where).tree, Parser(sides[1], where).tree
        self.tree = ("op", "-", self.left, self.right)
        first = [q for q in walk(self.left) if q[0] == "var" and q[2] == 0 and q[1] not in SPECIAL]
        if not first:
            raise SpecError(f"{where}: the left side needs the variable that the equation explains, in the current period.")
        self.dep = first[0][1]; self.pars = sorted({q[1] for q in walk(self.tree) if q[0] == "par"})
        self.vars = {(q[1], q[2]) for q in walk(self.tree) if q[0] == "var"}
        self.inst = [Parser(x, where + ", instruments").tree for x in _split(inst)] if at else None
        if self.inst is not None and not self.pars:
            raise SpecError(f"{where}: instruments are given, but the equation has no coefficients c(1), c(2), ...")
        self.name = self.name or self.dep


def _split(s):
    """Instruments: separated by spaces or commas outside parentheses."""
    out, depth, cur = [], 0, ""
    for ch in s + " ":
        depth += (ch == "(") - (ch == ")")
        if depth == 0 and ch in " ,\t":
            if cur:
                out.append(cur)
            cur = ""
        else:
            cur += ch
    return out


# ------------------------------------------------------------------ data
def to_text(raw):
    """Bytes of a CSV or Excel file (first sheet) as CSV text."""
    if raw[:2] != b"PK":
        return raw.decode("utf-8-sig", "replace")
    import zipfile
    from xml.etree import ElementTree as ET
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}; T = "{%s}t" % ns["m"]
    z = zipfile.ZipFile(io.BytesIO(raw)); names = z.namelist()
    text = ["".join(t.text or "" for t in si.iter(T)) for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", ns)] if "xl/sharedStrings.xml" in names else []
    sheets = sorted((n for n in names if re.match(r"xl/worksheets/sheet\d+\.xml$", n)), key=lambda n: int(re.search(r"(\d+)\.xml", n).group(1)))
    if not sheets:
        raise SpecError("The Excel file has no sheet.")
    rows = []
    for r in ET.fromstring(z.read(sheets[0])).iter("{%s}row" % ns["m"]):
        row = {}
        for c in r.findall("m:c", ns):
            col = 0
            for ch in re.match(r"[A-Z]+", c.get("r", "A1")).group(0):
                col = col * 26 + ord(ch) - 64
            v, kind = c.find("m:v", ns), c.get("t")
            row[col - 1] = text[int(v.text)] if kind == "s" and v is not None else "".join(t.text or "" for t in c.iter(T)) if kind == "inlineStr" else v.text if v is not None else ""
        rows.append([row.get(i, "") for i in range(max(row, default=-1) + 1)])
    head = next((i for i, h in enumerate(rows[0]) if str(h).strip().lower() in ("date", "time", "period", "observation_date")), None) if rows else None
    if head is not None:                                           # Excel stores dates as day numbers
        import datetime
        for r in rows[1:]:
            if head < len(r) and re.fullmatch(r"\d{5}(\.\d+)?", r[head] or ""):
                r[head] = (datetime.date(1899, 12, 30) + datetime.timedelta(days=int(float(r[head])))).isoformat()
    out = io.StringIO(); csv.writer(out, lineterminator="\n").writerows(rows)
    return out.getvalue()


def look(text):
    """What the page shows about a data file."""
    try:
        dates, data = read_data(text)
        return json.dumps({"ok": True, "dates": dates, "names": list(data), "missing": {k: int(np.sum(~np.isfinite(v))) for k, v in data.items()}})
    except SpecError as e:
        return json.dumps({"ok": False, "error": str(e)})


def check(text, equations):
    """The parsed system: what every equation explains, and the variables from outside."""
    try:
        dates, data = read_data(text); s = System(equations, dates, data)
        return json.dumps({"ok": True, "equations": [{"name": e.name, "dep": e.dep, "coefficients": len(e.pars), "instruments": e.inst is not None} for e in s.eqs], "endogenous": s.endo, "exogenous": s.exo, "lags": s.lag})
    except SpecError as e:
        return json.dumps({"ok": False, "error": str(e)})


def read_data(text):
    """Dates and columns. The date is a column named date, time, period, year (with quarter or month), or the row number."""
    head = text.lstrip("\ufeff").split("\n", 1)[0]; sep = max(",;\t", key=head.count)
    rows = [r for r in csv.reader(io.StringIO(text.lstrip("\ufeff")), delimiter=sep) if any(c.strip() for c in r)]
    if len(rows) < 3:
        raise SpecError("The data need a first row with names and at least two rows of numbers.")
    names = [c.strip() for c in rows[0]]; cols = {n: [r[i].strip() if i < len(r) else "" for r in rows[1:]] for i, n in enumerate(names) if n}
    low = {n.lower(): n for n in cols}; fmt = lambda s: str(int(float(s))) if re.fullmatch(r"\d+(\.0*)?", s) else s
    if "year" in low and ("quarter" in low or "month" in low):
        k = "quarter" if "quarter" in low else "month"; q = "Q" if k == "quarter" else "M"
        dates = [f"{fmt(a)}{q}{int(float(b)):0{1 if q == 'Q' else 2}d}" for a, b in zip(cols[low["year"]], cols[low[k]])]; drop = {low["year"], low[k]}
    else:
        d = next((low[k] for k in ("date", "time", "period", "year", "quarter", "month", "obs", "observation_date") if k in low), None)
        dates, drop = ([_date(fmt(v)) for v in cols[d]], {d}) if d else ([str(i + 1) for i in range(len(rows) - 1)], set())

    def num(x):
        try:
            return float(x.replace(",", ".") if sep == ";" else x)
        except ValueError:
            return math.nan
    data = {n: np.array([num(x) for x in v]) for n, v in cols.items() if n not in drop and re.fullmatch(r"[A-Za-z_]\w*", n)}
    data = {n: v for n, v in data.items() if np.isfinite(v).any()}
    if not data:
        raise SpecError("No column with numbers was found.")
    return dates, data


def _date(s):
    m = re.fullmatch(r"(\d{4})[-/:. ]?[qQ]([1-4])", s) or re.fullmatch(r"[qQ]([1-4])[-/ ](\d{4})", s)
    if m:
        a, b = m.groups()
        return f"{a}Q{b}" if len(a) == 4 else f"{b}Q{a}"
    return s


def _next_dates(dates, k):
    """Dates after the last one, for the periods beyond the data."""
    s, out = dates[-1], []
    m = re.fullmatch(r"(\d{4})(Q|M)(\d+)", s)
    iso = re.fullmatch(r"(\d{4})-(\d\d)(-\d\d)?", s)
    step = 12
    if iso and len(dates) > 1 and re.fullmatch(r"(\d{4})-(\d\d)(-\d\d)?", dates[-2]):
        a, b = [int(x[:4]) * 12 + int(x[5:7]) for x in dates[-2:]]; step = b - a if 0 < b - a <= 12 else 1
    for i in range(1, k + 1):
        if m:
            per = 4 if m.group(2) == "Q" else 12; n = int(m.group(1)) * per + int(m.group(3)) - 1 + i
            out.append(f"{n // per}{m.group(2)}{n % per + 1:0{1 if per == 4 else 2}d}")
        elif iso:
            n = int(iso.group(1)) * 12 + int(iso.group(2)) - 1 + i * step; out.append(f"{n // 12}-{n % 12 + 1:02d}{iso.group(3) or ''}")
        elif re.fullmatch(r"-?\d+", s):
            out.append(str(int(s) + i))
        else:
            out.append(f"+{i}")
    return out


# ------------------------------------------------------------------ the system
class System:
    def __init__(self, text, dates, data):
        self.eqs = []
        for i, line in enumerate(text.split("\n")):
            for part in re.sub(r"(//|#|').*$", "", line).split(";"):
                if part.strip():
                    self.eqs.append(Equation(i + 1, part))
        if not self.eqs:
            raise SpecError("Write at least one equation.")
        self.endo, seen = [], {}
        for e in self.eqs:
            if e.dep in seen:
                raise SpecError(f"Line {e.line}: {e.dep} is already explained by the equation on line {seen[e.dep]}. Every variable needs one equation; the first variable of an equation is the one it explains.")
            seen[e.dep] = e.line; self.endo.append(e.dep)
        self.dates, self.n = list(dates), len(dates); T = self.n
        q = [int(m.group(1)) if (m := re.search(r"Q([1-4])$", d)) else (int(d[5:7]) - 1) // 3 + 1 if re.match(r"\d{4}-\d\d", d) else (int(m2.group(1)) - 1) // 3 + 1 if (m2 := re.search(r"M(\d+)$", d)) else 0 for d in dates]
        self.data = {**data, "trend": np.arange(1.0, T + 1), **{f"q{k}": np.array([float(v == k) for v in q]) for k in range(1, 5)}}
        for e in self.eqs:
            for v, _ in sorted(e.vars | {(x[1], x[2]) for t in (e.inst or []) for x in walk(t) if x[0] == "var"}):
                if v not in self.data:
                    close = [n for n in data if n.lower() == v.lower()]
                    if v in self.endo and not close:
                        self.data[v] = None                              # an identity can define a new variable
                    else:
                        raise SpecError(f"Line {e.line}: {v} is not a column of the data." + (f" Did you mean {close[0]}?" if close else f" The data have: {', '.join(list(data)[:25])}."))
        self.build_new()
        self.names = [v for v in self.data if v in {q for e in self.eqs for q, _ in e.vars} | set(self.endo)]; self.at = {v: i for i, v in enumerate(self.names)}
        self.exo = [v for v in self.names if v not in self.endo and v not in SPECIAL]
        self.lag = max((-k for e in self.eqs for _, k in e.vars), default=0)
        self.coef = {}
        idx = {v: j for j, v in enumerate(self.endo)}
        now = lambda v, k: f"y[{idx[v]}]" if k == 0 and v in idx else f"X[{self.at[v]}][t{k:+d}]" if k else f"X[{self.at[v]}][t]"
        self.f = function("y,X,t,P,a", [f"({code(e.tree, now).replace('p[', f'P[{i}][')}-a[{i}])" for i, e in enumerate(self.eqs)])
        self.uses = [[idx[v] for v, k in e.vars if k == 0 and v in idx] for e in self.eqs]
        rows = {}
        for r, u in enumerate(self.uses):
            for j in u:
                rows.setdefault(j, set()).add(r)
        self.groups = []
        for j in sorted(rows, key=lambda k: -len(rows[k])):
            for g in self.groups:
                if not g[1] & rows[j]:
                    g[0].append(j); g[1].update(rows[j])
                    break
            else:
                self.groups.append(([j], set(rows[j])))
        self.groups = [[(j, sorted(rows[j])) for j in g[0]] for g in self.groups]
        self.positive = {q[1] for e in self.eqs for f in walk(e.tree) if f[0] == "fun" and f[1] in ("log", "ln", "sqrt") for q in walk(f[2][0]) if q[0] == "var" and f[2][0][0] == "var"}

    def build_new(self):
        """Variables that are not in the data come from their identity, solved for the left side when that is the variable alone."""
        new = [e for e in self.eqs if self.data.get(e.dep) is None]
        for _ in range(len(new) + 1):
            left = [e for e in new if self.data[e.dep] is None]
            for e in left:
                if e.pars:
                    raise SpecError(f"Line {e.line}: {e.dep} is not in the data, so its equation cannot be estimated.")
                if e.left != ("var", e.dep, 0) or any(v == e.dep for v, _ in {(x[1], x[2]) for x in walk(e.right) if x[0] == "var"}):
                    raise SpecError(f"Line {e.line}: {e.dep} is not in the data. Define it alone on the left side, for example {e.dep} = ...")
                if all(self.data.get(v) is not None for v, _ in e.vars if v != e.dep):
                    self.data[e.dep] = self.series(e.right, {})
        left = [e for e in new if self.data[e.dep] is None]
        if left:
            raise SpecError(f"Line {left[0].line}: {left[0].dep} is not in the data and cannot be computed from the other variables.")

    def series(self, tree, p, data=None):
        """An expression for all periods; NaN where a lag is missing."""
        D = data or self.data

        def var(v, k):
            return f"g({v!r},{k})"

        def g(v, k):
            x = D[v]
            return x if k == 0 else np.concatenate([np.full(min(-k, len(x)), np.nan), x[:k]])
        env = {"_" + k: v for k, v in FUN.items()}; env.update(g=g, p=p, __builtins__={})
        with np.errstate(all="ignore"):
            r = eval(compile(code(tree, var), "<series>", "eval"), env)                                 # written by code() only
        return np.broadcast_to(np.asarray(r), (self.n,)).copy()

    # -------------------------------------------------------------- estimation
    def estimate(self, first, last):
        """Least squares or two-stage least squares, equation by equation, on the periods first..last (positions)."""
        out = []
        for e in self.eqs:
            if not e.pars:
                r = self.series(e.tree, {}); ok = np.isfinite(r); w = np.zeros(self.n, bool); w[first:last + 1] = True
                size = np.nanmax(np.abs(self.data[e.dep][ok])) if ok.any() else 1
                gap = float(np.max(np.abs(r[ok & w]))) if (ok & w).any() else 0.0
                out.append({"name": e.name, "dep": e.dep, "kind": "identity", "text": e.text, "gap": gap, "holds": bool(gap <= 1e-6 * max(1, size))}); self.coef[e.dep] = {}
                continue
            k = len(e.pars); zero = {q: 0.0 for q in e.pars}
            base = self.series(e.tree, zero)
            part = lambda b, h: np.column_stack([self.series(e.tree, {**{q: complex(v) for q, v in zip(e.pars, b)}, q0: complex(b[i], 1e-20)}).imag / 1e-20 for i, q0 in enumerate(e.pars)])
            G0 = part(np.zeros(k), 0); start = np.full(k, 0.1); G1 = part(start, 0)
            ok = np.all(np.isfinite(G1), axis=1); ok[:first] = False; ok[last + 1:] = False
            r1 = self.series(e.tree, dict(zip(e.pars, start))); ok &= np.isfinite(r1)
            linear = np.isfinite(base[ok]).all() and np.isfinite(G0[ok]).all() and np.allclose(G0[ok], G1[ok], rtol=1e-9, atol=1e-12 * max(1, np.abs(G1[ok]).max(initial=0)))
            Z = None
            if e.inst is not None:
                Z = np.column_stack([np.ones(self.n)] + [self.series(z, {}) for z in e.inst]); ok &= np.all(np.isfinite(Z), axis=1)
                Z = Z[ok]; keep = [0]
                for j in range(1, Z.shape[1]):
                    if np.linalg.matrix_rank(Z[:, keep + [j]]) > len(keep):
                        keep.append(j)
                Z = Z[:, keep]
                if Z.shape[1] < k:
                    raise SpecError(f"Line {e.line}: {Z.shape[1]} instruments (with the constant) for {k} coefficients. At least as many instruments are needed.")
            n = int(ok.sum())
            if n <= k:
                raise SpecError(f"Line {e.line}: only {n} periods have data for {k} coefficients.")
            proj = (lambda M: M) if Z is None else (lambda M, Q=np.linalg.qr(Z)[0]: Q @ (Q.T @ M))
            if linear:
                A, y = -G0[ok], base[ok]
                if np.linalg.matrix_rank(A) < k:
                    raise SpecError(f"Line {e.line}: the regressors of the {e.name} equation are collinear.")
                Ah = proj(A); b = np.linalg.solve(Ah.T @ A, Ah.T @ y); u = y - A @ b
            else:
                b = start.copy()
                fun = lambda b: proj(np.real(self.series(e.tree, dict(zip(e.pars, b))))[ok]); jac = lambda b: proj(part(b, 0)[ok])
                try:
                    s = optimize.least_squares(fun, b, jac, method="trf", x_scale="jac", max_nfev=2000, xtol=1e-12, ftol=1e-12, gtol=1e-12)
                except ValueError:
                    raise SpecError(f"Line {e.line}: the {e.name} equation cannot be computed at the starting values (0.1 for every coefficient).")
                b = s.x; u = np.real(self.series(e.tree, dict(zip(e.pars, b))))[ok]; A = part(b, 0)[ok]; Ah = proj(A)
            s2 = float(u @ u) / (n - k); V = s2 * np.linalg.inv(Ah.T @ Ah); se = np.sqrt(np.diag(V)); t = b / se
            left = self.series(e.left, dict(zip(e.pars, b)))[ok] if not any(q[0] == "par" for q in walk(e.left)) else None
            self.coef[e.dep] = dict(zip(e.pars, map(float, b)))
            out.append({"name": e.name, "dep": e.dep, "kind": "estimated", "text": e.text, "method": ("Nonlinear " if not linear else "") + ("two-stage least squares" if Z is not None else "least squares"), "n": n,
                        "sample": [self.dates[int(np.argmax(ok))], self.dates[self.n - 1 - int(np.argmax(ok[::-1]))]],
                        "coefficients": [{"name": f"c({q})", "term": term(e, q), "value": float(v), "se": float(a), "t": float(c), "p": float(2 * stats.t.sf(abs(c), n - k))} for q, v, a, c in zip(e.pars, b, se, t)],
                        "r2": float(1 - u @ u / np.sum((left - left.mean()) ** 2)) if left is not None and np.ptp(left) > 0 else None, "sigma": math.sqrt(s2), "dw": float(np.sum(np.diff(u) ** 2) / (u @ u)) if u @ u > 0 else None})
            if self.cov_keep:
                self.V[e.dep] = V
        return out
    cov_keep, V = False, {}

    # -------------------------------------------------------------- solution
    def errors(self, data=None):
        """Residuals of all equations at the data (equations x periods)."""
        return np.array([np.real(self.series(e.tree, self.coef[e.dep], data)) for e in self.eqs])

    def solve(self, X, add, first, last, fixed=None, start=None):
        """Solves periods first..last one after another. X: all variables (changed in place); add: residuals added to each equation;
        fixed: {variable: array} for variables set by the user, whose equation is left out."""
        P = [self.coef[e.dep] for e in self.eqs]; n = len(self.endo); at = [self.at[v] for v in self.endo]
        fixed = fixed or {}
        pos = np.array([v in self.positive for v in self.endo])
        for t in range(first, last + 1):
            held = [j for j, v in enumerate(self.endo) if v in fixed and np.isfinite(fixed[v][t])]; free = np.array([j for j in range(n) if j not in held], int)
            for j in held:
                X[at[j]][t] = fixed[self.endo[j]][t]
            y = np.array([X[a][t] if np.isfinite(X[a][t]) else X[a][t - 1] for a in at]) if start is None else np.array([X[a][t - 1] for a in at])
            for j in held:
                y[j] = fixed[self.endo[j]][t]
            a = add[:, t]

            def F(y):
                return np.real(np.array(self.f(y, X, t, P, a), dtype=complex))
            with np.errstate(all="ignore"):
                r = F(y); done = False
                scale = np.maximum(1e-12, 1e-11 * np.maximum(1, np.abs(y)))
                for it in range(100):
                    if not np.all(np.isfinite(r[free])):
                        break
                    J = np.zeros((n, n))
                    for g in self.groups:
                        c = y.astype(complex)
                        for j, _ in g:
                            c[j] += 1e-20j
                        d = self.f(c, X, t, P, a)
                        for j, rows in g:
                            for q in rows:
                                J[q, j] = np.imag(d[q]) / 1e-20
                    try:
                        s = np.zeros(n); s[free] = np.linalg.solve(J[np.ix_(free, free)], -r[free])
                    except np.linalg.LinAlgError:
                        break
                    if np.all(np.abs(s) <= scale):
                        y = y + s; done = True
                        break
                    k = 1.0
                    while k > 1e-8:
                        z = y + k * s
                        bad = pos & (z <= 0); z[bad] = y[bad] / 10
                        r2 = F(z)
                        if np.all(np.isfinite(r2[free])) and (np.sum(r2[free] ** 2) < np.sum(r[free] ** 2) * (1 + 1e-9) or np.max(np.abs(r2[free])) < 1e-9):
                            break
                        k /= 2
                    else:
                        break
                    y, r = z, r2
            if not done and not (np.all(np.isfinite(r[free])) and np.max(np.abs(r[free]), initial=0) < 1e-8):
                raise SpecError(f"The system has no solution in {self.dates[t] if t < len(self.dates) else t}. The equations may be unstable, or a scenario is too strong.")
            for j in range(n):
                X[at[j]][t] = y[j]
        return X


def term(e, k):
    """What a coefficient multiplies, for the table: the text next to c(k)."""
    m = re.search(rf"c\(\s*{k}\s*\)\s*\*\s*((?:[A-Za-z_]\w*)?(?:\((?:[^()]|\([^()]*\))*\))?)", e.text, re.I)
    return m.group(1) if m and m.group(1) else "constant" if re.search(rf"(^|[=+\-])\s*c\(\s*{k}\s*\)\s*($|[+\-])", e.text.split("=", 1)[1] if "=" in e.text else e.text, re.I) or re.search(rf"=\s*c\(\s*{k}\s*\)\s*($|[+\-])", e.text, re.I) else ""


# ------------------------------------------------------------------ one request of the page
def run(q):
    dates, data = read_data(q["data"]); s = System(q["equations"], dates, data); n = s.n
    where = lambda d, default: dates.index(_date(str(d).strip())) if d and _date(str(d).strip()) in dates else default if not d else _bad(d, dates)
    a, b = where((q.get("sample") or [None, None])[0], 0), where((q.get("sample") or [None, None])[1], n - 1)
    s.cov_keep, s.V = True, {}
    eqs = s.estimate(a, b)
    ahead = int(q.get("ahead") or 0)
    if not 0 <= ahead <= 200:
        raise SpecError("The number of periods beyond the data must lie between 0 and 200.")
    all_dates = dates + _next_dates(dates, ahead); N = n + ahead
    # the last period in which every variable of the system has data
    ends = {v: int(np.where(np.isfinite(s.data[v]))[0][-1]) for v in s.names}
    X = {v: np.concatenate([s.data[v], np.full(ahead, np.nan)]) for v in s.names}
    rule = q.get("exogenous") or "growth"
    for v in s.names:
        e, x = ends[v], X[v]
        if v == "trend":
            X[v] = np.arange(1.0, N + 1)
        elif v in SPECIAL:
            per = [int(d[-1]) if re.search(r"Q\d$", d) else (int(d[5:7]) - 1) // 3 + 1 if re.match(r"\d{4}-\d\d", d) else 0 for d in all_dates]; X[v] = np.array([float(p == int(v[1])) for p in per])
        elif v in s.exo and e < N - 1:
            k = min(8, e); step = x[e] / x[e - k] if k and np.isfinite(x[e - k]) and x[e] * x[e - k] > 0 else None
            for t in range(e + 1, N):
                x[t] = x[t - 1] * step ** (1 / k) if rule == "growth" and step and abs(step ** (1 / k) - 1) < 0.2 else x[t - 1]
    res = np.concatenate([s.errors(), np.full((len(s.eqs), ahead), np.nan)], axis=1); seen = np.isfinite(res)
    begin = max(s.lag, max(int(np.argmax(np.isfinite(s.data[v]))) for v in s.names) + s.lag)
    dset = q.get("solve") or [None, None]
    find = lambda d, default: all_dates.index(_date(str(d).strip())) if d and _date(str(d).strip()) in all_dates else default if not d else _bad(d, all_dates)
    first, last = max(find(dset[0], begin), begin), find(dset[1], N - 1)
    if first > last:
        raise SpecError("The solution must start before it ends.")
    keep = q.get("residuals", "history") == "history"
    add = np.where(seen & keep, np.nan_to_num(res), 0.0)
    M0 = np.array([X[v] for v in s.names]); base = s.solve(M0.copy(), add, first, last)
    out = {"ok": True, "dates": all_dates, "equations": eqs, "endogenous": s.endo, "exogenous": s.exo, "first": first, "last": last, "data_end": n - 1}
    clean = lambda v: [None if not math.isfinite(x) else float(x) for x in v]
    out["series"] = {v: {"data": clean(np.concatenate([s.data[v], np.full(ahead, np.nan)])), "baseline": clean(base[s.at[v]])} for v in s.endo + s.exo}
    # how well the model tracks the data on its own: dynamic solution without residuals, over the periods with data
    stop = min(n - 1, min(ends[v] for v in s.names), last)
    if stop >= first:
        try:
            own = s.solve(M0.copy(), np.zeros_like(add), first, stop); fit = []
            for v in s.endo:
                x, y = s.data[v][first:stop + 1], own[s.at[v]][first:stop + 1]; ok = np.isfinite(x) & np.isfinite(y); e = y[ok] - x[ok]
                if ok.any():
                    pct = np.all(x[ok] > 0) and np.min(np.abs(x[ok])) > 0.02 * np.max(np.abs(x[ok])); fit.append({"name": v, "rmse": float(np.sqrt(np.mean(e ** 2))), "percent": float(100 * np.sqrt(np.mean((e / x[ok]) ** 2))) if pct else None, "mean_error": float(e.mean()),
                              "theil": float(np.sqrt(np.mean(e ** 2)) / (np.sqrt(np.mean(x[ok] ** 2)) + np.sqrt(np.mean(y[ok] ** 2))))})
            out["fit"] = {"rows": fit, "from": all_dates[first], "to": all_dates[stop]}
            for v in s.endo:
                out["series"][v]["own"] = clean(np.concatenate([np.full(first, np.nan), own[s.at[v]][first:stop + 1], np.full(N - stop - 1, np.nan)]))
        except SpecError as e:
            out["fit"] = {"error": str(e)}
    changes = q.get("scenario") or []
    if changes:
        def scenario(M, add, sims=None):
            M, add2, fixed = M.copy(), add.copy(), {}
            for c in changes:
                v, kind, size = str(c.get("variable", "")).strip(), c.get("kind", "add"), float(c.get("value"))
                t0, t1 = max(find(c.get("from"), first), first), min(find(c.get("to"), last), last)
                if v not in s.names or v in SPECIAL:
                    raise SpecError(f"{v} is not a variable of the system.")
                span = slice(t0, t1 + 1)
                if kind == "equation":
                    if v not in s.endo:
                        raise SpecError(f"{v} has no equation; change the variable itself.")
                    add2[s.endo.index(v), span] += size
                    continue
                x = (sims if sims is not None and v in s.endo else M)[s.at[v]]
                new = x[span] + size if kind == "add" else x[span] * (1 + size / 100) if kind == "percent" else np.full(t1 - t0 + 1, size)
                if v in s.endo:
                    fixed.setdefault(v, np.full(N, np.nan))[span] = new
                else:
                    M[s.at[v]][span] = new
            return M, add2, fixed
        M1, add1, fixed = scenario(M0, add, base); alt = s.solve(M1, add1, first, last, fixed)
        for v in s.endo + s.exo:
            out["series"][v]["scenario"] = clean(alt[s.at[v]])
        draws = int(q.get("draws") or 0)
        if draws:
            rng = np.random.default_rng(int(q.get("seed") or 1)); full = np.where(np.all(np.isfinite(res), axis=0))[0]; est = [i for i, e in enumerate(s.eqs) if e.pars]; keepc = {k: dict(v) for k, v in s.coef.items()}; D, B, fail = [], [], 0
            for _ in range(min(draws, 1000)):
                pick = rng.choice(full, N); a0 = add.copy()
                for i in est:                                      # residuals of one quarter are drawn together
                    a0[i, first:last + 1] = (add[i, first:last + 1] if keep else 0) + (0 if not q.get("shock_draws", True) else res[i][pick][first:last + 1]) * (np.arange(first, last + 1) >= n if keep else 1)
                    if q.get("coefficient_draws", True):
                        e = s.eqs[i]; s.coef[e.dep] = dict(zip(e.pars, rng.multivariate_normal([keepc[e.dep][k] for k in e.pars], s.V[e.dep], method="cholesky")))
                try:
                    if keep and q.get("coefficient_draws", True):
                        r2 = np.concatenate([s.errors(), np.full((len(s.eqs), ahead), np.nan)], axis=1); hist = np.isfinite(r2) & seen; a0 = np.where(hist, np.nan_to_num(r2), a0)
                    b0 = s.solve(M0.copy(), a0, first, last); m1, a1, f1 = scenario(M0, a0, b0); b1 = s.solve(m1, a1, first, last, f1); D.append(b1 - b0); B.append(b0)
                except SpecError:
                    fail += 1
            s.coef = keepc
            if len(D) >= 20:
                lo, hi = np.percentile(np.array(D), [5, 95], axis=0); blo, bhi = np.percentile(np.array(B), [5, 95], axis=0)
                for v in s.endo:
                    j = s.at[v]; out["series"][v].update(low=clean(lo[j]), high=clean(hi[j]), base_low=clean(blo[j]), base_high=clean(bhi[j]))
            out["draws"] = {"done": len(D), "failed": fail}
    return out


def _bad(d, dates):
    raise SpecError(f"The date {d} is not in the data ({dates[0]} to {dates[-1]}). Write it as in the data.")


def run_json(text):
    try:
        return json.dumps(run(json.loads(text)))
    except SpecError as e:
        return json.dumps({"ok": False, "error": str(e)})
    except (np.linalg.LinAlgError, ZeroDivisionError, OverflowError, FloatingPointError) as e:
        return json.dumps({"ok": False, "error": f"The computation failed: {e}."})
