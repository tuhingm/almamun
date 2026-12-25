# Copyright (c) 2026 Tuhin G. M. Al Mamun. All rights reserved. Not open source: see oes/dsge/LICENSE.
"""OES DSGE solver: reads a Dynare .mod file and solves it to first order with NumPy and SciPy, in the browser (Pyodide).

    solve(text) -> dict with the same fields as the Dynare service (oes-dynare/app.py)

Covers: var / varexo / parameters, predetermined_variables, the macro language (@#define, @#if, @#for, lists and ranges), model blocks (linear or nonlinear, local # variables, any
leads and lags, STEADY_STATE), initval, steady_state_model, shocks (stderr, variances, covariances, correlations),
steady, check, stoch_simul (first order; irf, hp_filter, ar, loglinear) and ramsey_model for linear-quadratic problems.
Anything else raises NeedsDynare with a plain explanation. Expressions go through the small parser below, never through
eval of the user's text, so a model file received as a link cannot run other code.

Method: complex-step Jacobian, static variables removed by QR, ordered generalized Schur (QZ) decomposition and the
Blanchard-Kahn rank conditions as in Klein (2000) and Dynare; moments from the Lyapunov equation, or the spectral density
for the HP filter. tools/test_dsge_solver.py compares every model of the library with Dynare 6."""
import cmath
import math
import re

import numpy as np
from scipy import linalg
from scipy.special import erf as _erf, ndtr as _ndtr

QZ = 1 + 1e-6            # Dynare's qz_criterium


class ModError(Exception):
    """Something to correct in the model file."""


class NeedsDynare(Exception):
    """Valid Dynare code that this solver does not cover."""


# ------------------------------------------------------------------ text: comments, macro, statements
def _blank(m):
    return re.sub(r"[^\n]", " ", m.group(0))


_MACRO_FUNCS = {"max": max, "min": min, "mod": lambda a, b: a % b, "abs": abs, "floor": math.floor, "ceil": math.ceil, "round": round, "sqrt": math.sqrt,
                "exp": math.exp, "log": math.log, "ln": math.log, "power": pow, "sum": lambda a: math.fsum(a), "length": len, "isempty": lambda a: not a}


def _macro_value(expr, defs):
    """Value of a macro expression: number, text, array (list) or tuple."""
    expr = re.sub(r"defined\s*\(\s*(\w+)\s*\)", lambda m: "1" if m.group(1) in defs else "0", expr.strip())
    toks = re.findall(r'"[^"]*"|\d+\.?\d*(?:[eE][+-]?\d+)?|[A-Za-z_]\w*|&&|\|\||[=!<>]=|[<>!+\-*/^()\[\],:|&]', expr)
    if "".join(toks).replace(" ", "") != re.sub(r"\s+", "", expr):
        raise NeedsDynare(f"The macro expression '{expr}' needs full Dynare.")
    pos = 0
    number = lambda x: isinstance(x, (int, float))

    def peek():
        return toks[pos] if pos < len(toks) else None

    def need(t):
        nonlocal pos
        if peek() != t:
            raise ModError(f"The macro expression '{expr}' is not complete: '{t}' is missing.")
        pos += 1

    def plus(a, b):
        return a + b

    def minus(a, b):
        return [x for x in a if x not in b] if isinstance(a, list) else a - b

    def times(a, b):
        return [(x, y) for x in a for y in b] if isinstance(a, list) else a * b

    def level(ops, below):
        def run():
            nonlocal pos
            a = below()
            while peek() in ops:
                o = toks[pos]; pos += 1
                b = below()
                a = {"||": lambda: float(bool(a) or bool(b)), "&&": lambda: float(bool(a) and bool(b)), "==": lambda: float(a == b), "!=": lambda: float(a != b),
                     "<": lambda: float(a < b), ">": lambda: float(a > b), "<=": lambda: float(a <= b), ">=": lambda: float(a >= b), "in": lambda: float(a in b),
                     "|": lambda: a + [x for x in b if x not in a], "&": lambda: [x for x in a if x in b],
                     "+": lambda: plus(a, b), "-": lambda: minus(a, b), "*": lambda: times(a, b), "/": lambda: a / b}[o]()
            return a
        return run

    def items(close):
        nonlocal pos
        out = []
        while peek() != close:
            out.append(top())
            if peek() == ",":
                pos += 1
            elif peek() != close:
                raise NeedsDynare(f"The macro expression '{expr}' needs full Dynare.")
        pos += 1
        return out

    def atom():
        nonlocal pos
        t = peek()
        if t is None:
            raise ModError(f"Incomplete macro expression: {expr}")
        pos += 1
        if t == "(":
            v = items(")")
            v = v[0] if len(v) == 1 else tuple(v)
        elif t == "[":
            v = items("]")
        elif t == "!":
            return float(not power())
        elif t in "+-":
            return power() if t == "+" else -power()
        elif t[0] == '"':
            v = t[1:-1]
        elif t[0].isdigit():
            v = float(t)
        elif peek() == "(" and t in _MACRO_FUNCS:
            pos += 1
            v = _MACRO_FUNCS[t](*items(")"))
            v = float(v)
        elif t in defs:
            v = defs[t]
        elif t in ("true", "false"):
            v = float(t == "true")
        else:
            raise ModError(f"The macro variable {t} is not defined.")
        while peek() == "[" and isinstance(v, (list, str)):
            pos += 1
            k = items("]")[0]
            try:
                v = [v[int(q) - 1] for q in k] if isinstance(k, list) else v[int(k) - 1]
            except IndexError:
                raise ModError(f"The macro expression '{expr}' asks for an element that does not exist.")
        return v

    def power():
        nonlocal pos
        a = atom()
        if peek() == "^":
            pos += 1
            return a ** power()
        return a

    def span():
        nonlocal pos
        a = add()
        if peek() != ":":
            return a
        ends = [a]
        while peek() == ":":
            pos += 1
            ends.append(add())
        lo, step, hi = (ends[0], 1.0, ends[1]) if len(ends) == 2 else ends[:3]
        if step == 0:
            raise ModError(f"The step of the macro range '{expr}' is zero.")
        return [lo + step * k for k in range(max(0, int(math.floor((hi - lo) / step + 1e-9)) + 1))]
    add = level(("+", "-"), level(("*", "/"), power))
    top = level(("||",), level(("&&",), level(("==", "!="), level(("<", ">", "<=", ">="), level(("in",), level(("|",), level(("&",), span)))))))
    try:
        v = top()
    except (TypeError, ValueError, ZeroDivisionError, OverflowError):
        raise ModError(f"The macro expression '{expr}' mixes values that do not fit together.")
    if pos < len(toks):
        raise NeedsDynare(f"The macro expression '{expr}' needs full Dynare.")
    return v


def _no_comments(t):
    """Blanks in place of the comments; //, % and /* inside quotes or TeX names are text."""
    out, i, n = [], 0, len(t)
    while i < n:
        c, two = t[i], t[i:i + 2]
        if two == "/*":
            j = t.find("*/", i + 2); j = n if j < 0 else j + 2; out.append(re.sub(r"[^\n]", " ", t[i:j])); i = j
        elif two == "//" or c == "%":
            j = t.find("\n", i); j = n if j < 0 else j; out.append(" " * (j - i)); i = j
        elif c in '"$' or c == "'" and not re.match(r"[\w)\]'.}]", t[i - 1:i] or " "):
            j, end = t.find(c, i + 1), t.find("\n", i); j = i if j < 0 or 0 <= end < j else j; out.append(t[i:j + 1]); i = j + 1
        else:
            out.append(c); i += 1
    return "".join(out)


def _preprocess(text):
    """Text after the macro commands. The number of lines stays the same: a loop is written out on its first line."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = _no_comments(text)
    lines, defs, size = text.split("\n"), {}, 0
    for i, t in enumerate(lines):                  # a command goes on after a backslash at the end of the line
        while re.match(r"\s*@#", lines[i]) and lines[i].rstrip().endswith("\\") and i + 1 < len(lines):
            k = next((q for q in range(i + 1, len(lines)) if lines[q].strip()), None)
            if k is None:
                break
            lines[i] = lines[i].rstrip()[:-1] + " " + lines[k].strip(); lines[k] = ""
    command = [re.match(r"\s*@#\s*(\w+)\s*(.*?)\s*$", t) for t in lines]

    def close(i, end):
        """The lines of the branches and of the end of the @#if or @#for on line i."""
        kind, depth, parts = ("for", 0, []) if command[i].group(1) == "for" else ("if", 0, [])
        opens = ("for",) if kind == "for" else ("if", "ifdef", "ifndef")
        for k in range(i + 1, end):
            c = command[k].group(1) if command[k] else ""
            if c in opens:
                depth += 1
            elif c == "end" + kind:
                if depth == 0:
                    return parts, k
                depth -= 1
            elif depth == 0 and kind == "if" and c in ("else", "elseif"):
                parts.append(k)
        raise ModError(f"Line {i + 1}: @#{command[i].group(1)} has no @#end{kind}.")

    def fill(t):
        return re.sub(r"@\{([^{}]*)\}", lambda k: _show(_macro_value(k.group(1), defs), k.group(1)), t)

    def go(i, end):
        nonlocal size
        out = {}
        while i < end:
            m = command[i]
            if not m:
                out[i] = fill(lines[i]); size += len(out[i]); i += 1
                if size > 3_000_000:
                    raise ModError("The macro loops make the file too long.")
                continue
            cmd, arg = m.groups()
            if cmd in ("if", "ifdef", "ifndef"):
                parts, last = close(i, end)
                edges = [i] + parts + [last]
                for a, b in zip(edges, edges[1:]):
                    c, x = command[a].groups()
                    if c == "else" or (c in ("ifdef", "ifndef") and (x in defs) == (c == "ifdef")) or (c in ("if", "elseif") and bool(_macro_value(x, defs))):
                        out.update(go(a + 1, b))
                        break
                i = last + 1
            elif cmd == "for":
                _, last = close(i, end)
                f = re.match(r"\(?\s*(\w+(?:\s*,\s*\w+)*)\s*\)?\s+in\s+(.+?)(?:\s+when\s+(.+))?$", arg)
                if not f:
                    raise ModError(f"Line {i + 1}: write a macro loop as '@#for x in list'.")
                names, over, text = re.findall(r"\w+", f.group(1)), _macro_value(f.group(2), defs), []
                if not isinstance(over, list):
                    raise ModError(f"Line {i + 1}: '{f.group(2)}' is not a list, so the loop cannot run over it.")
                for v in over:
                    if len(names) > 1 and not (isinstance(v, tuple) and len(v) == len(names)):
                        raise ModError(f"Line {i + 1}: the loop has {len(names)} names, but the list does not have that many values in each element.")
                    defs.update(zip(names, v if len(names) > 1 else (v,)))
                    if not f.group(3) or _macro_value(f.group(3), defs):
                        body = go(i + 1, last)
                        text += [body[k].strip() for k in sorted(body) if body[k].strip()]
                out[i] = " ".join(text)
                i = last + 1
            elif cmd == "define":
                d = re.match(r"(\w+)\s*(?:=\s*(.+))?$", arg)
                if not d:
                    raise NeedsDynare(f"The macro '@#define {arg}' needs full Dynare.")
                defs[d.group(1)] = _macro_value(d.group(2), defs) if d.group(2) else 1.0
                i += 1
            elif cmd == "error":
                raise ModError(f"The file stops itself with this message: {arg.strip(chr(34))}")
            elif cmd in ("echo", "echomacrovars"):
                i += 1
            elif cmd in ("else", "elseif", "endif", "endfor"):
                raise ModError(f"Line {i + 1}: @#{cmd} without @#{'for' if cmd == 'endfor' else 'if'}.")
            else:
                raise NeedsDynare(f"The macro command @#{cmd} needs full Dynare.")
        return out
    done = go(0, len(lines))
    return "\n".join(done.get(k, "") for k in range(len(lines)))


def _show(v, k):
    if isinstance(v, (list, tuple)):
        raise ModError(f"The macro @{{{k}}} is a list; use one element of it.")
    return v if isinstance(v, str) else repr(int(v) if v == int(v) else v)


class _Script:
    """Reads a file as Dynare does: its own commands go up to a semicolon, everything else is MATLAB code and goes up to the end of the line."""

    def __init__(self, text):
        self.t, self.i = text, 0

    def line(self, i):
        return self.t.count("\n", 0, i) + 1

    def more(self):
        while self.i < len(self.t) and (self.t[self.i].isspace() or self.t[self.i] == ";"):
            self.i += 1
        return self.i < len(self.t)

    def look(self):
        """(line, first word, "=" when the word gets a value)"""
        m = re.compile(r"([A-Za-z_]\w*)?[ \t]*(=(?!=))?").match(self.t, self.i)
        return self.line(self.i), m.group(1) or "", m.group(2) or ""

    def cut(self, stop):
        """The end of the text from here: at a character in stop, outside quotes, TeX names and (for MATLAB lines) open brackets."""
        q, depth, i, t = None, 0, self.i, self.t
        while i < len(t):
            c = t[i]
            if q:
                if c == q or c == "\n" and stop != ";" and q != "$":
                    q = None
            elif c == "$" and stop == ";" or c in "'\"" and not re.match(r"[\w)\]'.}]", t[i - 1:i] or " "):
                q = c
            elif c in "([{":
                depth += 1
            elif c in ")]}":
                depth = max(0, depth - 1)
            elif c == ";" and stop == ";":
                return i
            elif c == "\n" and stop != ";" and depth == 0 and not t[self.i:i].rstrip().endswith("..."):
                return i
            i += 1
        return i

    def statement(self):
        a, b = self.i, self.cut(";"); self.i = b + 1
        return self.line(a), self.t[a:b].strip()

    def native(self):
        """The MATLAB statements on this line."""
        a, b = self.i, self.cut("\n"); self.i = b + 1; out, k, depth, q = [], a, 0, None
        for i in range(a, b + 1):
            c = self.t[i] if i < b else ";"
            if q and i < b:
                q = None if c == q else q
            elif c in "'\"" and not re.match(r"[\w)\]'.}]", self.t[i - 1:i] or " "):
                q = c
            elif c in "([{":
                depth += 1
            elif c in ")]}":
                depth = max(0, depth - 1)
            elif (c == ";" or c == "," and re.match(r"\s*(if|for|while|try|end|else)\b", self.t[k:i])) and depth == 0 or i == b:
                if self.t[k:i].strip():
                    out.append((self.line(k + len(self.t[k:i]) - len(self.t[k:i].lstrip())), self.t[k:i].strip()))
                k = i + 1
        return out

    def block(self, line, head):
        """The statements up to 'end;'."""
        out = []
        if head == "verbatim":                                 # MATLAB code: only a line "end;" closes it
            m = re.compile(r"^[ \t]*end[ \t]*;", re.M | re.I).search(self.t, self.i)
            if not m:
                raise ModError(f"Line {line}: the {head} block has no 'end;'.")
            self.i = m.end()
            return out
        while self.more():
            ln, s = self.statement()
            if s.lower() == "end":
                return out
            if s:
                out.append((ln, s))
        raise ModError(f"Line {line}: the {head} block has no 'end;'.")


def _options(s):
    """'order=1, irf=40, nograph' -> dict"""
    parts, depth, cur = [], 0, ""
    for c in s:
        depth += (c in "([") - (c in ")]")
        if c == "," and depth == 0:
            parts.append(cur); cur = ""
        else:
            cur += c
    parts.append(cur)
    return {k.strip(): (v.strip() if e else True) for k, e, v in (p.partition("=") for p in parts) if k.strip()}


# ------------------------------------------------------------------ expressions
TOK = re.compile(r"\s*(?:(\d+\.?\d*(?:[eEdD][+-]?\d+)?|\.\d+(?:[eEdD][+-]?\d+)?)|([A-Za-z_]\w*)|(==|!=|<=|>=|[-+*/^()<>,]))")


def _pow(a, b):
    a, b = complex(a), complex(b)
    if b.imag == 0 and b.real == int(b.real) and abs(b.real) <= 100:
        return a ** int(b.real)
    if a == 0:
        return 0j if b.real > 0 else complex(math.nan)
    if a.real < 0:
        return complex(math.nan)
    return cmath.exp(b * cmath.log(a))


def _log(a):
    a = complex(a)
    return cmath.log(a) if a.real > 0 else complex(math.nan)


_C = lambda f: (lambda a: complex(f(complex(a))))
FUN = {"exp": _C(cmath.exp), "log": _log, "ln": _log, "log10": lambda a: _log(a) / math.log(10), "log2": lambda a: _log(a) / math.log(2),
       "sqrt": lambda a: _pow(a, 0.5), "cbrt": lambda a: _pow(a, 1 / 3), "abs": lambda a: a if complex(a).real >= 0 else -a,
       "sign": lambda a: complex(np.sign(complex(a).real)), "sin": _C(cmath.sin), "cos": _C(cmath.cos), "tan": _C(cmath.tan),
       "asin": _C(cmath.asin), "acos": _C(cmath.acos), "atan": _C(cmath.atan), "sinh": _C(cmath.sinh), "cosh": _C(cmath.cosh), "tanh": _C(cmath.tanh),
       "asinh": _C(cmath.asinh), "acosh": _C(cmath.acosh), "atanh": _C(cmath.atanh),
       "max": lambda a, b: a if complex(a).real >= complex(b).real else b, "min": lambda a, b: a if complex(a).real <= complex(b).real else b,
       "normcdf": lambda x, m=0, s=1: complex(_ndtr(complex((x - m) / s))), "normpdf": lambda x, m=0, s=1: cmath.exp(-((x - m) / s) ** 2 / 2) / (s * math.sqrt(2 * math.pi)),
       "erf": lambda a: complex(_erf(complex(a)))}


class Expr:
    """Recursive-descent parser that writes Python source built only from numbers, FUN and the names given by resolve()."""

    def __init__(self, text, resolve, line):
        self.toks, pos = [], 0
        text = text.rstrip()
        while pos < len(text):
            m = TOK.match(text, pos)
            if not m:
                raise ModError(f"Line {line}: cannot read '{text[pos:pos + 20].strip()}'.")
            self.toks.append(m.group(1) and ("n", m.group(1)) or m.group(2) and ("id", m.group(2)) or ("op", m.group(3)))
            pos = m.end()
        self.i, self.resolve, self.line, self.text = 0, resolve, line, " ".join(text.split())
        self.code = self.compare()
        if self.i < len(self.toks):
            self.fail(self.toks[self.i][1])

    def fail(self, near):
        raise ModError(f"Line {self.line}: unexpected '{near}' in: {self.text[:90]}")

    def peek(self):
        return self.toks[self.i][1] if self.i < len(self.toks) else None

    def take(self):
        if self.i >= len(self.toks):
            self.fail("end of expression")
        self.i += 1
        return self.toks[self.i - 1]

    def compare(self):
        a = self.sum()
        while self.peek() in ("==", "!=", "<=", ">=", "<", ">"):
            o = self.take()[1]
            a = f"complex(({a}).real{o}({self.sum()}).real)"
        return a

    def sum(self):
        a = self.term()
        while self.peek() in ("+", "-"):
            o = self.take()[1]
            a = f"({a}{o}{self.term()})"
        return a

    def term(self):
        a = self.unary()
        while self.peek() in ("*", "/"):
            o = self.take()[1]
            a = f"({a}{o}{self.unary()})"
        return a

    def unary(self):
        if self.peek() in ("+", "-"):
            o = self.take()[1]
            return f"({o}{self.unary()})"
        return self.power()

    def power(self):
        a = self.atom()
        while self.peek() == "^":
            self.take()
            sign = ""
            while self.peek() in ("+", "-"):
                sign += self.take()[1]
            a = f"_pow({a},{sign}{self.atom()})"
        return a

    def atom(self):
        kind, t = self.take()
        if kind == "n":
            return f"complex({float(re.sub('[dD]', 'e', t))!r})"
        if t == "(":
            a = self.compare()
            if self.take()[1] != ")":
                self.fail("missing )")
            return a
        if kind == "op":
            self.fail(t)
        if self.peek() != "(":
            return self.resolve(t, 0, self.line)
        self.take()
        if t in FUN:
            args = [self.compare()]
            while self.peek() == ",":
                self.take(); args.append(self.compare())
            if self.take()[1] != ")":
                self.fail("missing )")
            return f"_f_{t}({','.join(args)})"
        if t.lower() == "steady_state":
            name = self.take()[1]
            if self.take()[1] != ")":
                raise NeedsDynare(f"Line {self.line}: STEADY_STATE of an expression needs full Dynare; use it on one variable.")
            return self.resolve(name, "ss", self.line)
        if t.lower() in ("expectation", "diff", "adl", "pac_expectation", "var_expectation"):
            raise NeedsDynare(f"Line {self.line}: the operator {t} needs full Dynare.")
        sign, k = 1, self.take()                       # x(-1), x(+1)
        while k[1] in ("+", "-"):
            sign *= -1 if k[1] == "-" else 1
            k = self.take()
        if k[0] != "n" or "." in k[1] or self.take()[1] != ")":
            raise ModError(f"Line {self.line}: '{t}(' is neither a known function nor a lead or lag such as {t}(-1).")
        return self.resolve(t, sign * int(k[1]), self.line)


def _func(args, codes):
    env = {"_f_" + k: v for k, v in FUN.items()}
    env.update(_pow=_pow, complex=complex, __builtins__={})
    exec(compile(f"def f({args}):\n return [{','.join(codes)}]", "<model>", "exec"), env)       # codes are written by Expr only
    return env["f"]


# ------------------------------------------------------------------ the model file
BLOCKS = {"model", "initval", "endval", "histval", "steady_state_model", "shocks", "estimated_params", "estimated_params_init", "estimated_params_bounds", "homotopy_setup",
          "mshocks", "optim_weights", "osr_params_bounds", "occbin_constraints", "moment_calibration", "irf_calibration", "verbatim", "epilogue", "ramsey_constraints", "matched_moments",
          "shock_groups", "conditional_forecast_paths", "heteroskedastic_shocks", "generate_irfs", "perfect_foresight_controlled_paths"}
# solved in methods.py
LATER = {"identification", "simul", "perfect_foresight_setup", "perfect_foresight_solver", "estimation", "varobs", "occbin_setup", "occbin_solver", "occbin_graph", "osr", "osr_params", "discretionary_policy", "conditional_forecast", "plot_conditional_forecast"}
LATER_BLOCKS = {"endval", "histval", "mshocks", "estimated_params", "estimated_params_init", "estimated_params_bounds", "optim_weights", "osr_params_bounds", "occbin_constraints", "conditional_forecast_paths"}
DYNARE_ONLY = {"perfect_foresight_with_expectation_errors_setup": "a perfect-foresight simulation with expectation errors", "perfect_foresight_controlled_paths": "controlled paths", "ramsey_policy": "ramsey_policy (use ramsey_model with stoch_simul)",
               "dynare_sensitivity": "sensitivity analysis", "sensitivity": "sensitivity analysis", "method_of_moments": "the method of moments", "extended_path": "the extended path method",
               "markov_switching": "Markov switching", "ms_estimation": "Markov switching", "varexo_det": "deterministic exogenous variables", "forecast": "forecasts", "shock_decomposition": "a shock decomposition",
               "evaluate_planner_objective": "planner welfare", "homotopy_setup": "homotopy", "change_type": "change_type", "trend_var": "trend variables", "bvar_density": "BVARs"}
IGNORED = {"resid", "model_info", "model_diagnostics", "write_latex_dynamic_model", "write_latex_static_model", "write_latex_original_model", "write_latex_definitions", "write_latex_parameter_table",
           "save_params_and_steady_state", "print_bytecode_dynamic_model", "collect_latex_files", "dynatype", "dynasave"}


COMMANDS = BLOCKS | LATER | LATER_BLOCKS | set(DYNARE_ONLY) | IGNORED | {"var", "varexo", "parameters", "predetermined_variables", "stoch_simul", "ramsey_model", "steady", "check", "planner_objective"}
FLOW = {"for", "while", "if", "switch", "try", "parfor", "function"}                                                                     # MATLAB, up to an "end"
NATIVE = {"close", "clc", "clear", "clearvars", "warning", "disp", "figure", "format", "tic", "toc", "hold", "global", "else", "elseif", "otherwise", "case", "catch", "pause", "more", "echo", "return", "load", "rng", "more", "drawnow", "pkg"}


class Model:
    def __init__(self, text):
        self.endo, self.exo, self.par, self.tex = [], [], {}, {}
        self.eqs, self.init, self.ssm, self.cov = [], [], [], {}
        self.linear, self.locals, self.sim, self.varlist, self.ramsey, self.objective = False, {}, None, [], None, None
        self.check, self.notes, self.predetermined, self.mults, self.welfare = False, [], set(), [], False
        self.regime, self.steps, self.later, self.tags, self.timed, self.surprise = set(), [], {}, [], [], []      # for methods.py: the order of the commands and what they ask for
        src, early, flow, self.runs = _Script(_preprocess(text)), [], 0, []
        while src.more():
            line, head, sign = src.look()
            known = head in self.endo or head in self.exo or head in self.par; low = head.lower()
            if sign == "=":
                for ln, s in src.native() if head not in self.par else [src.statement()]:
                    q = re.match(r"([A-Za-z_]\w*)\s*=(?!=)(.*)$", s, re.S)
                    if not q:
                        continue
                    if flow and q.group(1) in self.par and not self.runs:
                        raise NeedsDynare(f"Line {ln}: the parameter {q.group(1)} gets its value inside MATLAB code (a loop or a condition), which needs full Dynare.")
                    if not self.runs and not self.later:
                        self.assign(q.group(1), q.group(2), ln)
                    elif not flow:                                  # after a solution: MATLAB code about its results, or a new value for the next solution
                        try:
                            self.assign(q.group(1), q.group(2), ln)
                        except (ModError, NeedsDynare):
                            self.skipped(ln)
                continue
            if known or low not in COMMANDS:
                for ln, s in src.native():
                    if known:
                        raise ModError(f"Line {ln}: cannot read '{s.split(chr(10))[0][:60]}'. Is a semicolon missing on the line before?")
                    word = (re.match(r"[A-Za-z_]\w*", s) or [""])[0]; own = re.match(r"(oo_|M_|options_)\s*\.\s*([\w.]+)[^=]*=(?!=)", s)
                    if own and own.group(1) != "options_" and "perfect_foresight_setup" in self.later and "perfect_foresight_solver" not in self.later:
                        raise NeedsDynare(f"Line {ln}: MATLAB code changes the simulation before it is solved ({' '.join(s.split())[:40]}), which needs full Dynare.")
                    if own and own.group(1) == "M_" and re.match(r"params|Sigma_e", own.group(2)) and not self.runs and not self.later:
                        raise NeedsDynare(f"Line {ln}: M_.{own.group(2)} gets its value in MATLAB code, which needs full Dynare. Write the value of the parameter instead.")
                    if own and own.group(1) == "options_" and re.match(r"(order|irf|ar|hp_filter|periods|loglinear|relative_irf|qz_criterium|qz_zero_threshold|pruning)$", own.group(2)) and not self.runs and not any("options_" in n for n in self.notes):
                        self.notes.append(f"Line {ln}: settings in options_ are not used here. Write them as options of the command, for example stoch_simul(order=1, irf=40).")
                    q = re.match(r"set_param_value\s*\(\s*['\"](\w+)['\"]\s*,\s*(.+)\)$", s, re.S)
                    if q and q.group(1) in self.par and not flow:
                        self.assign(q.group(1), q.group(2), ln)
                    elif q and not self.runs:
                        raise NeedsDynare(f"Line {ln}: the parameter {q.group(1)} gets its value inside MATLAB code (a loop or a condition), which needs full Dynare.")
                    elif word in FLOW:
                        flow += 1; self.loops = getattr(self, "loops", []) + [ln]
                    elif word in ("end", "endif", "endfor", "endwhile"):
                        flow = max(0, flow - 1)
                    elif self.runs or self.check or self.later:
                        self.skipped(ln)
                    elif not flow and word and word not in NATIVE and not re.match(r"\w+\s*[(.]", s):
                        raise ModError(f"Line {ln}: cannot read '{s.split(chr(10))[0][:60]}'. Is a semicolon missing on the line before?")
                continue
            line, s = src.statement(); rest = s[len(head):].strip(); head = low                  # Dynare reads its keywords in any case
            if head in BLOCKS:
                body = src.block(line, head)
                if head in DYNARE_ONLY:
                    raise NeedsDynare(f"Line {line}: this file uses {DYNARE_ONLY[head]}, which needs full Dynare.")
                self.steps.append(head)
                if head in LATER_BLOCKS:
                    self.later.setdefault(head, []).append((line, _options(rest.strip("()")) if rest else {}, body))
                else:
                    self.block(head, rest, body, line)
            elif head in ("var", "varexo", "parameters"):
                self.declare(head, rest, line)
            elif head == "predetermined_variables":
                early.append((line, re.findall(r"[A-Za-z_]\w*", rest)))
            elif head in ("stoch_simul", "ramsey_model", "steady", "check"):
                m = re.match(r"(?:\((.*)\))?\s*(.*)$", rest, re.S)
                opt = _options(m.group(1) or "")
                self.steps.append(head)
                if head == "stoch_simul":
                    self.sim, self.varlist = opt, re.findall(r"[A-Za-z_]\w*", re.sub(r"\$[^$]*\$", " ", m.group(2)))
                    self.runs.append((self.sim, self.varlist, dict(self.par), dict(self.cov)))
                elif head == "ramsey_model":
                    self.ramsey = opt
                elif head == "check":
                    self.check = True
            elif head == "planner_objective":
                self.objective = (line, rest)
            elif head in LATER:
                m = re.match(r"(?:\((.*)\))?\s*(.*)$", rest, re.S)
                self.steps.append(head); self.later.setdefault(head, []).append((line, _options(m.group(1) or ""), re.findall(r"[A-Za-z_]\w*", re.sub(r"\$[^$]*\$", " ", m.group(2)))))
            elif head == "evaluate_planner_objective" and self.ramsey is not None:
                self.welfare = True
            elif head == "shock_decomposition" and "estimation" in self.later:
                continue                                        # every estimation comes with it
            elif head in ("evaluate_planner_objective", "shock_decomposition", "forecast", "dynare_sensitivity", "sensitivity") and (self.runs or self.later):
                self.notes.append(f"Line {line}: {DYNARE_ONLY[head]} is not computed here.")
            elif head in DYNARE_ONLY:
                raise NeedsDynare(f"Line {line}: this file uses {DYNARE_ONLY[head]}, which needs full Dynare.")
        if getattr(self, "loops", None) and self.runs:
            self.notes.append(f"Line {self.loops[0]}: MATLAB loops and conditions are not followed here; the Dynare commands inside them run once.")
        if self.runs and not self.later:                            # values given after the last stoch_simul do not belong to it
            self.par, self.cov = dict(self.runs[-1][2]), dict(self.runs[-1][3])
        if not self.endo:
            raise ModError("No endogenous variables: the file needs a 'var' statement.")
        if not self.eqs:
            raise ModError("No model block found: the file needs 'model; ... end;'.")
        for line, names in early:
            for n in names:
                if n not in self.endo:
                    raise ModError(f"Line {line}: {n} in predetermined_variables is not declared in var.")
                self.predetermined.add(n)
        self.parse_equations()

    def skipped(self, line):
        """One note for all MATLAB lines that come after the solution."""
        self.matlab = getattr(self, "matlab", []) + [line]; t = "MATLAB code after the model was solved is not run here"
        self.notes = [n for n in self.notes if t not in n] + [f"Line {self.matlab[0]}" + (f" and later" if len(self.matlab) > 1 else "") + f": {t}."]

    def declare(self, kind, rest, line):
        for n, tex, opt in re.findall(r"([A-Za-z_]\w*)\s*(?:\$([^$]*)\$)?\s*(?:\(((?:[^()'\"]|'[^'\n]*'|\"[^\"\n]*\")*)\))?", rest):
            q = re.search(r"long_name\s*=\s*(?:'([^'\n]*)'|\"([^\"\n]*)\")", opt)
            if tex.strip() or q:
                self.tex[n] = (tex.strip(), (q.group(1) or q.group(2) or "").strip() if q else "")
        rest = re.sub(r"\$[^$]*\$", " ", re.sub(r"'[^'\n]*'|\"[^\"\n]*\"", " ", rest)); depth, text = 0, ""
        for ch in rest:                                        # options and long names stand in parentheses
            depth += ch == "("; text += ch if depth == 0 else " "; depth -= ch == ")"
        for n in re.findall(r"[^\s,]+", text):
            if n.lower() in COMMANDS and n not in self.par:
                raise ModError(f"Line {line}: '{n}' stands inside the {kind} statement. Is a semicolon missing before it?")
            if not re.fullmatch(r"[A-Za-z_]\w*", n):
                raise ModError(f"Line {line}: '{n}' is not a valid name in the {kind} statement.")
            if n in self.endo or n in self.exo or n in self.par:
                raise ModError(f"Line {line}: {n} is declared twice.")
            if kind == "parameters":
                self.par[n] = math.nan
            else:
                (self.endo if kind == "var" else self.exo).append(n)

    def number(self, text, line, extra=None):
        extra = extra or {}

        def resolve(n, k, ln):
            if k not in (0, "ss"):
                raise ModError(f"Line {ln}: leads and lags are not allowed here ({n}).")
            v = extra.get(n, self.par.get(n))
            if v is None and n in ("pi", "Inf", "inf", "NaN", "nan", "true", "false", "eps"):
                v = {"pi": math.pi, "true": 1.0, "false": 0.0, "eps": 2.0 ** -52}.get(n, math.inf if n.lower() == "inf" else math.nan)
            if v is None and n in getattr(self, "texts", {}):
                raise NeedsDynare(f"Line {ln}: {n} is MATLAB text, a matrix or a structure (line {self.texts[n]}), which needs full Dynare.")
            if v is None:
                raise ModError(f"Line {ln}: {n} has no value yet.")
            if isinstance(v, float) and math.isnan(v) and n in self.par and n not in extra:
                raise ModError(f"Line {ln}: parameter {n} is used before it has a value.")
            return f"complex({float(v)!r})" if math.isfinite(v) else f"complex('{v}')"
        try:
            v = _func("", [Expr(text, resolve, line).code])()[0]
        except (OverflowError, ZeroDivisionError):
            return math.nan
        return v.real

    def assign(self, name, text, line):
        if name in self.endo or name in self.exo:
            raise ModError(f"Line {line}: {name} is a variable; give starting values inside initval.")
        self.par_extra = getattr(self, "par_extra", {})
        if name not in self.par and re.search(r"[\['\"{@]|[A-Za-z_)]\.[A-Za-z_(]", text):       # text, matrices and structures only matter where they are used
            self.texts = getattr(self, "texts", {}); self.texts[name] = line
            return
        if "[" in text or "'" in text:
            raise NeedsDynare(f"Line {line}: MATLAB matrices or text need full Dynare.")
        try:
            v = self.number(text, line, self.par_extra)
        except (ModError, NeedsDynare) as e:
            if name in self.par and "neither a known function" in str(e):
                raise NeedsDynare(f"Line {line}: the value of {name} comes from MATLAB code ({' '.join(text.split())[:40]}), which needs full Dynare. Write the number instead.")
            if name in self.par:
                raise
            self.texts = getattr(self, "texts", {}); self.texts[name] = line                 # a MATLAB variable: an error only where the model uses it
            return
        (self.par if name in self.par else self.par_extra)[name] = v

    def block(self, head, rest, body, line):
        opt = _options(rest.strip("()")) if rest else {}
        if head == "model":
            if "block" in opt or "bytecode" in opt:
                pass
            self.linear = "linear" in opt
            for ln, s in body:
                tag = re.match(r"\s*\[([^\]]*)\]", s)
                tags = dict((a, b) for a, _, b in re.findall(r"(\w+)\s*=\s*(['\"])(.*?)\2", tag.group(1))) if tag else {}
                s = s[tag.end():].strip() if tag else s.strip()
                if s.startswith("#"):
                    n, _, e = s[1:].partition("=")
                    self.locals[n.strip()] = (ln, e)
                else:
                    self.eqs.append((ln, s)); self.tags.append(tags)
        elif head in ("initval", "steady_state_model"):
            for ln, s in body:
                n, eq, e = s.partition("=")
                if not eq or not re.fullmatch(r"\s*[A-Za-z_]\w*\s*", n):
                    raise NeedsDynare(f"Line {ln}: a steady state found by a MATLAB function needs full Dynare.")
                (self.init if head == "initval" else self.ssm).append((ln, n.strip(), e))
        elif head == "shocks":
            self.shocks(body, "surprise" in opt)
        elif head == "verbatim":
            self.notes.append(f"Line {line}: the verbatim block (MATLAB code) is not run here.")

    def shocks(self, body, surprise=False):
        cur, periods = None, None
        val = lambda t, ln: self.number(t, ln, getattr(self, "par_extra", {}))
        for ln, s in body:
            c = re.match(r"(var|corr)\s+(\w+)\s*(?:,\s*(\w+)\s*)?(?:=\s*(.+))?$", s, re.S)
            if c:
                k, a, b, v = c.groups()
                for x in (a, b):
                    if x and x not in self.exo:
                        raise ModError(f"Line {ln}: {x} in the shocks block is not declared in varexo.")
                cur = a
                if v is not None:
                    self.cov[(k, a, b or a)] = val(v, ln)
            elif s.startswith("stderr") and cur:
                self.cov[("var", cur, cur)] = val(s[6:], ln) ** 2
            elif s.startswith("periods") and cur:
                periods = [(int(a), int(b or a)) for a, b in re.findall(r"(\d+)(?:\s*:\s*(\d+))?", s[7:])]
            elif s.startswith("values") and periods:
                given = self.value_list(s[6:], ln)
                if len(given) not in (1, len(periods)):
                    raise ModError(f"Line {ln}: {len(periods)} periods but {len(given)} values for {cur}. Give one value for each period or range of periods.")
                (self.surprise if surprise else self.timed).append((cur, periods, given * (len(periods) if len(given) == 1 else 1), False)); periods = None
            else:
                raise ModError(f"Line {ln}: cannot read '{s[:40]}' in the shocks block.")

    def value_list(self, text, ln):
        """Numbers after 'values': separated by spaces or commas; expressions stand in parentheses."""
        parts, depth, cur = [], 0, ""
        for c in text.strip() + " ":
            depth += (c == "(") - (c == ")")
            if depth == 0 and c in " ,\n\t":
                if cur:
                    parts.append(cur)
                cur = ""
            else:
                cur += c
        return [self.number(x, ln, getattr(self, "par_extra", {})) for x in parts]

    def parse_equations(self):
        """Python functions for the residuals; auxiliary variables carry leads and lags longer than one period."""
        self.names, self.aux, self.aux_exo = list(self.endo) + self.mults, {}, {}
        extra_eq, uses = [], set()
        idx = {n: i for i, n in enumerate(self.names)}
        p = {n: i for i, n in enumerate(self.par)}

        def add(name, base, code):
            idx[name] = len(self.names); self.names.append(name); self.aux[name] = base
            extra_eq.append(code(idx[name]))

        def ref(i, k):
            uses.add((i, k))
            return f"{'l' if k < 0 else 'f' if k > 0 else 'y'}[{i}]"

        def resolve(n, k, ln, seen=()):
            if n in self.locals:
                if k not in (0, "ss"):
                    raise ModError(f"Line {ln}: the local variable {n} cannot have a lead or lag. Dynare does not allow it: write the expression out, or declare {n} in var and give it an equation.")
                if n in seen:
                    raise ModError(f"Line {ln}: the local variable {n} is defined by itself.")
                l2, e = self.locals[n]
                return Expr(e, lambda a, b, c: resolve(a, k if k == "ss" and a not in p else b, c, seen + (n,)), l2).code
            if n in idx and n not in self.aux:
                if k == "ss":
                    return f"s[{idx[n]}]"
                if n in self.predetermined:
                    k -= 1                                  # its date is the end of the quarter before
                step, cur = (1 if k > 0 else -1), n
                for j in range(1, abs(k)):
                    nm = f"AUX_{n}_{'lead' if step > 0 else 'lag'}_{j}"
                    if nm not in idx:
                        prev = idx[cur]
                        add(nm, n, lambda me, prev=prev: f"({ref(me, 0)}-{ref(prev, step)})")
                    cur = nm
                return ref(idx[cur], 0 if k == 0 else step)
            if n in self.exo:
                if k == "ss":
                    return "complex(0.0)"
                j = self.exo.index(n)
                if k == 0:
                    return f"e[{j}]"
                cur = f"AUX_{n}_0"                                    # a variable equal to the shock carries its leads and lags
                if cur not in idx:
                    add(cur, None, lambda me: f"({ref(me, 0)}-e[{j}])"); self.aux_exo[cur] = n
                for m in range(1, k):
                    nm = f"AUX_{n}_lead_{m}"
                    if nm not in idx:
                        prev = idx[cur]
                        add(nm, None, lambda me, prev=prev: f"({ref(me, 0)}-{ref(prev, 1)})"); self.aux_exo[nm] = n
                    cur = nm
                if k > 0:
                    return ref(idx[cur], 1)
                for m in range(1, -k):
                    nm = f"AUX_{n}_{m}"
                    if nm not in idx:
                        prev = idx[cur]
                        add(nm, None, lambda me, prev=prev: f"({ref(me, 0)}-{ref(prev, -1)})"); self.aux_exo[nm] = n
                    cur = nm
                return ref(idx[cur], -1)
            if n in p:
                return f"p[{p[n]}]"
            if n == "pi":
                return f"complex({math.pi!r})"
            raise ModError(f"Line {ln}: {n} is not declared as a variable, shock or parameter.")

        bounded = any("lmmcp" in o for k in ("perfect_foresight_solver", "simul", "perfect_foresight_setup") for _, o, _ in self.later.get(k, []))
        codes, words = [], lambda t: {w.strip() for w in t.split(",") if w.strip()}
        self.used = [i for i, t in enumerate(self.tags) if words(t.get("bind", "")) <= self.regime and not words(t.get("relax", "")) & self.regime]       # OccBin: the equations of this regime
        for ln, s in [self.eqs[i] for i in self.used]:
            sides = re.split(r"(?<![=<>!])=(?!=)", s)
            if len(sides) > 2:
                raise ModError(f"Line {ln}: this equation has two '=' signs. Is a semicolon missing?  {' '.join(s.split())[:80]}")
            c = [Expr(x, resolve, ln).code for x in sides]
            codes.append(f"({c[0]}-{c[1]})" if len(c) == 2 else c[0])
            tag = self.tags[self.used[len(codes) - 1]].get("mcp") if bounded else None
            if tag:                                                 # complementarity: the equation holds, or the variable is at its bound
                b = re.match(r"\s*(\w+)\s*(<|>)=?\s*(.+)$", tag)
                if not b or b.group(1) not in self.endo:
                    raise NeedsDynare(f"Line {ln}: the tag mcp = '{tag}' needs full Dynare. One bound such as i > 0 works here.")
                codes[-1] = f"_f_{'min' if b.group(2) == '>' else 'max'}({codes[-1]},{resolve(b.group(1), 0, ln)}-({Expr(b.group(3), resolve, ln).code}))"
        n, m = len(self.endo) + len(self.mults), len(codes)
        if n != m and not ((self.ramsey is not None or "discretionary_policy" in self.later) and m < n):
            raise ModError(f"The model has {m} equation{'s' * (m != 1)} for {n} endogenous variable{'s' * (n != 1)}. They must be equal.")
        self.codes, self.grouped = codes + extra_eq, {}
        self.f = _func("l,y,f,e,p,s", self.codes)
        # which numbers each equation uses: columns that share no equation are differentiated together
        self.powers = sorted({int(j) for c in codes + extra_eq for j in re.findall(r"[lyfs]\[(\d+)\]\s*\)?\s*\*\*|/\(?[lyfs]\[(\d+)\]|log\([lyfs]\[(\d+)\]", c) for j in j if j})
        self.uses = [{(w, int(j)) for w, j in re.findall(r"\b([lyfse])\[(\d+)\]", c)} for c in codes + extra_eq]
        self.lagged = sorted({i for i, k in uses if k < 0}); self.leading = sorted({i for i, k in uses if k > 0})

    def groups(self, kinds, n):
        """Columns (numbers of the kinds) in groups whose members never meet in one equation; with the rows of each column."""
        if kinds in self.grouped:
            return self.grouped[kinds]
        rows = {}
        for r, u in enumerate(self.uses):
            for w, j in u:
                if w in kinds:
                    rows.setdefault(j, set()).add(r)
        out = []
        for j in sorted(rows, key=lambda k: -len(rows[k])):
            for g in out:
                if not g[1] & rows[j]:
                    g[0].append(j); g[1] |= rows[j]
                    break
            else:
                out.append([[j], set(rows[j])])
        self.grouped[kinds] = [[(j, sorted(rows[j])) for j in g[0]] for g in out]
        return self.grouped[kinds]

    def mixed_groups(self):
        """As groups, for past, present and future variables and shocks together: (kind, number, rows)."""
        if "mixed" not in self.grouped:
            rows, out = {}, []
            for r, u in enumerate(self.uses):
                for q in u:
                    if q[0] != "s":
                        rows.setdefault(q, set()).add(r)
            for q in sorted(rows, key=lambda k: (-len(rows[k]), k)):
                for g in out:
                    if not g[1] & rows[q]:
                        g[0].append(q); g[1] |= rows[q]
                        break
                else:
                    out.append([[q], set(rows[q])])
            self.grouped["mixed"] = [[(w, j, sorted(rows[(w, j)])) for w, j in g[0]] for g in out]
        return self.grouped["mixed"]

    # -------------------------------------------------------------- steady state
    def params(self):
        return [complex(v) for v in self.par.values()]

    def steady(self, entries=None, before=None, search=True):
        """Steady state from initval (or the entries of endval, on top of the values in before). It also sets exo0, the values of the shocks there."""
        n, ne = len(self.names), len(self.exo)
        idx = {k: i for i, k in enumerate(self.names)}
        z = np.zeros(n)
        vals = dict(getattr(self, "par_extra", {}))
        vals.update({v: 0.0 for v in self.exo})
        vals.update(before or {})
        entries = self.init if entries is None else entries
        for ln, name, e in entries:
            if name in self.exo:
                vals[name] = self.number(e, ln, vals)
        if self.ssm and search:
            for ln, name, e in self.ssm:
                v = self.number(e, ln, vals)
                if name in self.par:
                    self.par[name] = v
                vals[name] = v
        else:
            for ln, name, e in entries:
                vals[name] = self.number(e, ln, vals)
        for i, name in enumerate(self.names):
            z[i] = vals.get(self.aux.get(name, name) or self.aux_exo.get(name, ""), 0.0)
        self.exo0 = [vals[v] for v in self.exo]
        used = {int(j) for c in self.codes for j in re.findall(r"\bp\[(\d+)\]", c)}
        missing = [k for i, (k, v) in enumerate(self.par.items()) if math.isnan(v) and i in used]
        if missing:
            raise ModError("These parameters have no value: " + ", ".join(missing) + "." + ("" if self.ssm else " If a separate _steadystate.m file computes them, put its equations into a steady_state_model block."))
        if not search:
            return z
        p, e0 = self.params(), [complex(v) for v in self.exo0]

        def F(x):
            c = [complex(v) for v in x]
            try:
                return np.array([v.real for v in self.f(c, c, c, e0, p, c)])
            except (OverflowError, ZeroDivisionError):
                return np.full(len(self.uses), np.nan)

        def J(x):
            out = np.zeros((len(self.uses), n))
            for g in together:
                c = [complex(v) for v in x]
                for j, _ in g:
                    c[j] += 1e-20j
                v = self.f(c, c, c, e0, p, c)
                for j, rows in g:
                    for r in rows:
                        out[r, j] = v[r].imag / 1e-20
            return out
        together = self.groups("lyfs", n)
        r = F(z)
        good = lambda r: np.all(np.isfinite(r)) and np.max(np.abs(r)) < 1e-9
        if self.ramsey is not None:
            if not good(r):
                raise NeedsDynare("Optimal policy is solved here only for models whose steady state is zero.")
            return z
        if not good(r):
            if self.ssm:
                k = int(np.nanargmax(np.abs(r))) if np.any(np.isfinite(r)) else 0
                if not (np.all(np.isfinite(r)) and np.max(np.abs(r)) < 1e-5):
                    ln, s = self.eqs[self.used[min(k, len(self.used) - 1)]]
                    raise ModError(f"The steady_state_model block does not solve the model. The equation on line {ln} has residual {r[k]:.4g}: {' '.join(s.split())[:80]}")
                return z
            z = self.newton(F, J, z, good)
        z[np.abs(z) < 1e-15] = 0.0
        return z

    def newton(self, F, J, z, good):
        """Newton steps with a line search. When they stall, the starting residuals are removed little by little (homotopy)."""
        P = np.array([j for j in self.powers if z[j] > 0], dtype=int)      # divided by or raised to a power: kept positive

        def move(x, d):
            y = x + d
            y[P] = x[P] * np.exp(np.clip(d[P] / x[P], -2, 2))
            return y

        def run(G, x, ok, most):
            r, slow = G(x), 0
            if not np.all(np.isfinite(r)):
                return None
            for _ in range(most):
                if ok(r):
                    return x
                try:
                    d = np.linalg.lstsq(J(x), -r, rcond=None)[0]
                except (np.linalg.LinAlgError, OverflowError, ZeroDivisionError):
                    return None
                t, best = 1.0, np.sum(r * r)
                while t > 1e-10:
                    y = move(x, t * d); r2 = G(y)
                    if np.all(np.isfinite(r2)) and np.sum(r2 * r2) < best * (1 - 1e-4 * t) or (np.all(np.isfinite(r2)) and ok(r2)):
                        break
                    t /= 2
                else:
                    return None
                x, r = y, r2
                slow = slow + 1 if t < 0.02 else 0
                if slow > 25:
                    return None
            return x if ok(r) else None
        r0 = F(z)
        first = run(F, z, good, 400)
        if first is not None:
            return first
        if np.all(np.isfinite(r0)):
            x, at, step = z, 0.0, 0.1
            while at < 1 and step > 1e-3:
                to, y, done = min(1.0, at + step), x, False
                for _ in range(20):
                    r = F(y) - (1 - to) * r0
                    if not np.all(np.isfinite(r)):
                        break
                    if good(r) if to == 1 else np.max(np.abs(r)) < 1e-7:
                        done = True
                        break
                    try:
                        y = move(y, np.linalg.solve(J(y), -r))
                    except (np.linalg.LinAlgError, OverflowError, ZeroDivisionError, ValueError):
                        break
                if done:
                    x, at, step = y, to, step * 1.7
                else:
                    step /= 2
            if at == 1:
                return x
        for start in (0.1, 1.0):
            x = run(F, np.where(z == 0, start, z), good, 400) if len(z) < 150 else None
            if x is not None:
                return x
        if any(re.match(r"tw_|ft|sz_", k) for k in self.par):
            raise ModError("The steady state was not found. The trade shares, sizes, productivity or foreign assets of the countries are probably too unequal for trade to balance: bring them closer together.")
        raise ModError("The steady state was not found from the starting values. Give closer values in initval, or write a steady_state_model block.")

    # -------------------------------------------------------------- first-order solution
    def jacobian(self, z):
        n, ne, p = len(self.names), len(self.exo), self.params()
        base, e0 = [complex(v) for v in z], [complex(v) for v in self.exo0]
        self.f(base, base, base, e0, p, base)
        out = {"l": np.zeros((len(self.uses), n)), "y": np.zeros((len(self.uses), n)), "f": np.zeros((len(self.uses), n)), "e": np.zeros((len(self.uses), ne))}
        for g in self.mixed_groups():
            a = {"l": base, "y": base, "f": base, "e": e0}
            for w, j, _ in g:
                if a[w] is (e0 if w == "e" else base):
                    a[w] = list(a[w])
                a[w][j] += 1e-20j
            v = self.f(a["l"], a["y"], a["f"], a["e"], p, base)
            for w, j, rows in g:
                for r in rows:
                    out[w][r, j] = v[r].imag / 1e-20
        C, B, A, D = (out[w] for w in "lyfe")
        if not all(np.all(np.isfinite(x)) for x in (A, B, C, D)):
            raise ModError("The derivatives are not finite at the steady state. Is a variable zero inside log() or a denominator?")
        return A, B, C, D

    def planner(self, A, B, C, D):
        far, pv = np.linspace(0.5, 1.5, B.shape[1]), self.params()          # is the model linear? test it away from the steady state
        c, e1 = [complex(v) for v in far], [0.7 + 0j] * len(self.exo)
        try:
            gap = np.max(np.abs(np.real(self.f(c, c, c, e1, pv, [0j] * len(c))) - (A + B + C) @ far - D @ np.full(len(e1), 0.7)))
        except (OverflowError, ZeroDivisionError):
            gap = math.inf
        if self.objective is None or not gap < 1e-9:
            raise NeedsDynare("Optimal policy (ramsey_model) is solved here for linear models with a quadratic planner_objective.")
        ln, text = self.objective
        n, p, idx = len(self.names), list(self.par), {k: i for i, k in enumerate(self.endo)}

        def resolve(v, k, line):
            if v in idx and k == 0:
                return f"y[{idx[v]}]"
            if v in self.par:
                return f"p[{p.index(v)}]"
            raise NeedsDynare(f"Line {line}: this planner_objective needs full Dynare.")
        u = _func("y,p", [Expr(text, resolve, ln).code])
        pv, W = self.params(), np.zeros((n, n))

        def grad(x):
            g = np.zeros(n)
            for j in range(len(self.endo)):
                c = [complex(v) for v in x]; c[j] += 1e-20j
                g[j] = u(c, pv)[0].imag / 1e-20
            return g
        g0 = grad(np.zeros(n))
        for j in range(len(self.endo)):
            W[:, j] = grad(np.eye(n)[j]) - g0
        t = np.linspace(1, 2, n)
        if np.max(np.abs(g0)) > 1e-10 or np.max(np.abs(grad(t) - W @ t)) > 1e-8:
            raise NeedsDynare("The planner_objective must be quadratic without linear terms to be solved here.")
        b = self.ramsey.get("planner_discount", "1")
        beta = self.number(b, ln, getattr(self, "par_extra", {}))
        m = A.shape[0]
        Z, Zm, W = np.zeros((m, m)), np.zeros((n, n)), (W + W.T) / 2
        self.multipliers = m
        return (np.block([[A, Z], [Zm, beta * C.T]]), np.block([[B, Z], [W, B.T]]), np.block([[C, Z], [Zm, A.T / beta]]), np.vstack([D, np.zeros((n, D.shape[1]))]))

    def solve(self):
        z = self.steady()
        A, B, C, D = self.jacobian(z)
        self.multipliers = 0
        if self.ramsey is not None:
            A, B, C, D = self.planner(A, B, C, D)
            z = np.concatenate([z, np.zeros(self.multipliers)])
        n = B.shape[0]
        P = [j for j in range(n) if np.any(C[:, j] != 0) or j in self.lagged and self.ramsey is None]
        F = [j for j in range(n) if np.any(A[:, j] != 0) or j in self.leading and self.ramsey is None]
        S = [j for j in range(n) if j not in P and j not in F]
        q = np.linalg.qr(B[:, S], mode="complete")[0].T[len(S):] if S else np.eye(n)
        a, b, c = q @ A, q @ B, q @ C
        nP, nF, nd = len(P), len(F), n - len(S)
        L, R = np.zeros((nP + nF, nP + nF)), np.zeros((nP + nF, nP + nF))      # L [P(t); F(t+1)] = R [P(t-1); F(t)]
        L[:nd, :nP], L[:nd, nP:] = b[:, P], a[:, F]
        R[:nd, :nP] = -c[:, P]
        for k, j in enumerate(F):
            if j not in P:
                R[:nd, nP + k] = -b[:, j]
        row = nd
        for k, j in enumerate(F):
            if j in P:
                L[row, P.index(j)] = 1; R[row, nP + k] = 1; row += 1
        out = {"z": z}
        if nP + nF:
            stable = lambda al, be: np.abs(al) < QZ * np.abs(be)
            aa, bb, al, be, _, Zq = linalg.ordqz(R, L, sort=stable, output="real")
            if np.any((np.abs(al) < 1e-12) & (np.abs(be) < 1e-12)):
                raise ModError("The model equations are not independent: one follows from the others, or a variable is not determined.")
            with np.errstate(divide="ignore", invalid="ignore"):
                mod = np.where(np.abs(be) < 1e-13 * np.maximum(1, np.abs(al)), np.inf, np.abs(al) / np.abs(be))
            ns = int(np.sum(stable(al, be)))
            out.update(moduli=np.sort(mod), unstable=len(mod) - ns, forward=nF)
            if ns != nP:
                return out
            Z11, Z21 = Zq[:nP, :nP], Zq[nP:, :nP]
            if nP and np.linalg.cond(Z11) > 1e13:
                out["rank"] = False
                return out
            gF = np.real(Z21 @ np.linalg.inv(Z11)) if nP else np.zeros((nF, 0))      # F(t) = gF P(t-1)
        else:
            gF = np.zeros((0, 0)); out.update(moduli=np.array([]), unstable=0, forward=0)
        M = B.copy()
        if nF:
            M[:, P] += A[:, F] @ gF
        try:
            G, H = -np.linalg.solve(M, C[:, P]), -np.linalg.solve(M, D)
        except np.linalg.LinAlgError:
            raise ModError("The model equations are not independent: one follows from the others, or a variable is not determined.")
        out.update(G=G, H=H, P=P)
        return out


# ------------------------------------------------------------------ results
def _sigma(m):
    k = len(m.exo); S = np.zeros((k, k))
    at = m.exo.index
    for (kind, a, b), v in m.cov.items():
        if kind == "var":
            S[at(a), at(b)] = S[at(b), at(a)] = v
    for (kind, a, b), v in m.cov.items():
        if kind == "corr":
            S[at(a), at(b)] = S[at(b), at(a)] = v * math.sqrt(S[at(a), at(a)] * S[at(b), at(b)])
    return S


def _filter(T, Hs, g, h):
    """The response at a frequency w, as a function: g (exp(iw) - T)^-1 Hs + h. One Schur form serves all frequencies."""
    if not len(T):
        return lambda w: h.astype(complex)
    Tr, Z = linalg.schur(T, output="complex"); B, gz, eye = Z.conj().T @ Hs, g @ Z, np.eye(len(T))
    return lambda w: gz @ linalg.solve_triangular(np.exp(1j * w) * eye - Tr, B, check_finite=False) + h


def _moments(G, H, P, S, keep, hp, lags):
    """Autocovariances of the variables in keep; NaN for variables that inherit a unit root."""
    nP = len(P); T, Hs = G[P], H[P]
    g, h = G[keep], H[keep]
    if hp:
        N, acc = 512, [np.zeros((len(keep), len(keep))) for _ in range(lags + 1)]
        at = _filter(T, Hs, g, h)
        for w in 2 * math.pi * np.arange(1, N // 2 + 1) / N:      # the other half of the circle is the mirror image
            k = 4 * hp * (1 - math.cos(w)) ** 2
            x = at(w)
            s = (1 if w > math.pi - 1e-9 else 2) * (k / (1 + k)) ** 2 * (x @ S @ x.conj().T)
            for i in range(lags + 1):
                acc[i] += np.real(s * np.exp(1j * w * i)) / N
        return acc
    if nP == 0:
        return [h @ S @ h.T] + [np.zeros((len(keep),) * 2)] * lags
    Tr, U, nu = linalg.schur(T, output="real", sort=lambda a, b=0.0: abs(complex(a) + 1j * b) > 1 - 1e-6)
    U2, T22, Hu = U[:, nu:], Tr[nu:, nu:], (U.T @ Hs)[nu:]
    Q = Hu @ S @ Hu.T
    V = linalg.solve_discrete_lyapunov(T22, Q) if len(T22) else np.zeros((0, 0))
    gu, unit = g @ U2, np.max(np.abs(g @ U[:, :nu]), axis=1, initial=0) > 1e-6
    out = [gu @ V @ gu.T + h @ S @ h.T]
    cross = T22 @ V @ gu.T + Hu @ S @ h.T            # cov of the stable states with the variables, one step on
    for _ in range(lags):
        out.append(gu @ cross); cross = T22 @ cross
    for x in out:
        x[unit, :] = np.nan; x[:, unit] = np.nan
    return out


def _decompose(G, H, P, S, keep, hp):
    """Share of the variance of each variable that comes from each shock (HP-filtered); needs uncorrelated shocks."""
    nP = len(P); T, Hs = G[P], H[P]; N = 512
    V, at = np.zeros((len(keep), S.shape[0])), _filter(T, Hs, G[keep], H[keep])
    for w in 2 * math.pi * np.arange(1, N // 2 + 1) / N:
        k = 4 * hp * (1 - math.cos(w)) ** 2
        V += (1 if w > math.pi - 1e-9 else 2) * (k / (1 + k)) ** 2 * np.abs(at(w)) ** 2 * np.diag(S)
    t = V.sum(1, keepdims=True)
    return np.where(t > 1e-20, V / np.where(t > 1e-20, t, 1), 0)


def _horizons(G, H, P, S, keep, horizons):
    """Share of each shock in the forecast error variance some periods ahead (Dynare: conditional_variance_decomposition)."""
    x, total, out = H * np.sqrt(np.diag(S)), 0.0, []
    for t in range(1, max(horizons) + 1):
        total = total + x[keep] ** 2
        if t in horizons:
            s = total.sum(1, keepdims=True); out.append({"horizon": t, "share": [[_n(v) for v in r] for r in np.where(s > 1e-20, total / np.where(s > 1e-20, s, 1), 0)]})
        x = G @ x[P]
    return out


def _n(v):
    v = float(v)
    return v if math.isfinite(v) else None


def solve(text, files=None, settings=None):
    """files: {"name": bytes} of the data for an estimation; settings: draws, chains and seed of the page."""
    m = Model(text)
    if "estimation" in m.later:
        return _part("estimation").run_all(text, files, settings)
    if "identification" in m.later:
        return _part("estimation").identification(m)
    return _part("methods").solve(m, text) if m.later else stochastic(m)


def _part(name):
    """methods.py: second order, perfect foresight, occasionally binding constraints, policy. estimation.py: estimation."""
    import importlib
    import sys
    part = importlib.import_module(__name__.replace("solver", name)); part.S = sys.modules[__name__]
    return part


def stochastic(m):
    """Every stoch_simul of the file: the results of the last one, and the impulse responses of the earlier ones that it does not repeat (as Dynare's oo_.irfs)."""
    runs = getattr(m, "runs", [])
    if len(runs) < 2 or m.later:
        return one_solution(m)
    found = []
    for m.sim, m.varlist, par, cov in runs[-12:]:
        m.par, m.cov = dict(par), dict(cov); notes = list(m.notes); found.append(one_solution(m)); m.notes = notes
    res, have = found[-1], {(x["variable"], x["shock"]) for x in found[-1]["irfs"]}
    for r in reversed(found[:-1]):
        new = [x for x in r["irfs"] if (x["variable"], x["shock"]) not in have]; res["irfs"] = new + res["irfs"]; have |= {(x["variable"], x["shock"]) for x in new}
        if "moments" not in res and "moments" in r:
            res["moments"] = r["moments"]
    res["notes"].append(f"The file has {len(runs)} stoch_simul commands. The tables show the last one; responses to other shocks come from the earlier ones.")
    return res


def one_solution(m):
    try:
        try:
            if m.ramsey is not None and (m.welfare or not m.linear):
                _part("methods").planner_equations(m)
            sol = m.solve()
        except NeedsDynare:
            if m.ramsey is None:
                raise
            _part("methods").planner_equations(m); m.linear = True; sol = m.solve()      # linear equations, but no quadratic objective around zero
    except RecursionError:
        raise NeedsDynare("An expression in this file is too long for the site solver.")
    z, names = sol["z"], m.names + [f"MULT_{i + 1}" for i in range(m.multipliers)]
    show = list(range(len(m.endo)))
    opt = m.sim or {}
    num = lambda k, d: int(float(m.number(str(opt[k]), 0, getattr(m, "par_extra", {})))) if k in opt and opt[k] is not True else d
    res = {"ok": True, "solver": "browser", "notes": list(m.notes)}
    res["steady_state"] = [{"name": names[i], "value": _n(z[i])} for i in show]
    res["parameters"] = [{"name": k, "value": _n(v)} for k, v in m.par.items()]
    res["shocks"] = list(m.exo)
    good = "G" in sol
    mod = sol["moduli"]
    res["blanchard_kahn"] = {"eigenvalue_moduli": [_n(v) for v in mod], "n_unstable": sol["unstable"], "n_forward": sol["forward"], "satisfied": good}
    res["irfs"] = []
    log = ["OES browser solver (perturbation around the steady state, first-order solution as in Klein 2000)", "", "STEADY STATE", *[f"{names[i]:<14}{z[i]:>16.6f}" for i in show], "",
           "EIGENVALUES (modulus)", *[f"{v:>16.6g}" for v in mod], "", f"There are {sol['unstable']} eigenvalue(s) larger than 1 in modulus for {sol['forward']} forward-looking variable(s).",
           "The rank condition is " + ("verified." if good else "NOT verified.")]
    if not good:
        why = "no stable solution" if sol["unstable"] > sol["forward"] else "many stable solutions (indeterminacy)" if sol["unstable"] < sol["forward"] else "no unique stable solution"
        res["notes"].append(f"Blanchard-Kahn conditions are not satisfied: {why}. Impulse responses exist only for a unique stable solution.")
    if good and m.sim is not None:
        G, H, P, S = sol["G"], sol["H"], sol["P"], _sigma(m)
        two, mean, order = None, None, 1 if m.linear or m.ramsey is not None else num("order", 2)
        if order > 1 and "loglinear" not in opt:
            if len(names) <= 250 and len(P) <= 80:
                more = _part("methods"); two = more.second_order(m, sol, S); mean = more.second_order_mean(sol, two, S) if two else None
                if two is None:
                    order = 1
            if order > 2 or order == 2 and two is None:
                res["notes"].append(f"Solved to {'second' if two else 'first'} order. The file asks for order {order}" + ("; higher orders need full Dynare." if order > 2 else ", which is limited to 250 variables here."))
        if num("periods", 0) > 0:
            res["notes"].append("Moments are theoretical; the file asks for a random simulation (periods), which is not run here.")
        if "loglinear" in opt:
            zz = np.concatenate([z])
            if np.any(zz <= 0):
                raise ModError("The loglinear option needs a positive steady state for every variable: " + ", ".join(names[i] for i in range(len(zz)) if zz[i] <= 0) + ".")
            G = G / zz[:, None] * zz[P][None, :]; H = H / zz[:, None]
        for f in ("bandpass_filter", "one_sided_hp_filter"):
            if f in opt:
                raise NeedsDynare(f"The option {f} needs full Dynare.")
        bad = [v for v in m.varlist if v not in m.endo]
        if bad:
            raise ModError(f"{', '.join(bad)} in stoch_simul is not an endogenous variable.")
        keep = [m.endo.index(v) for v in m.varlist] or show
        T = num("irf", 40)
        if T > 0 and m.exo:
            lam = np.linalg.eigvalsh(S)
            if lam.min(initial=0) < -1e-12 * max(1, lam.max(initial=0)):
                raise ModError("The covariance matrix of the shocks is not positive semi-definite. Check the correlations.")
            act = [j for j in range(len(m.exo)) if S[j, j] > 0]
            K = np.zeros_like(S)
            if act:
                K[np.ix_(act, act)] = np.linalg.cholesky(S[np.ix_(act, act)] + 1e-14 * np.eye(len(act)) * (0 if np.allclose(S, np.diag(np.diag(S))) else S.max()))
            for j in act:
                x = H @ K[:, j]; path = [x]
                for _ in range(T - 1):
                    x = G @ x[P]; path.append(x)
                path = np.array(path); curved = more.second_order_response(sol, two, K[:, j], T) if two else path
                for i in keep:
                    res["irfs"].append({"variable": names[i], "shock": m.exo[j], "values": [float(v) for v in curved[:, i]], "steady_state": _n(z[i])})
                    if two:
                        res["irfs"][-1]["first_order"] = [float(v) for v in path[:, i]]
        res["shock_std"] = {v: _n(math.sqrt(max(S[j, j], 0))) for j, v in enumerate(m.exo)}
        if "nomoments" not in opt:
            lags = min(max(num("ar", 5), 1), 20)
            hp = float(m.number(str(opt["hp_filter"]), 0)) if "hp_filter" in opt else 0
            pruned = two and "pruning" in opt and not hp and len(P) <= 20 and len(P) * len(m.exo) <= 150 and mean[0] == mean[0]
            ac = more.pruned_moments(sol, two, S, keep, lags) if pruned else _moments(G, H, P, S, keep, hp, lags)
            v0 = np.diag(ac[0]); v0 = np.where(np.abs(v0) < 1e-24, 0, v0); sd = np.sqrt(np.maximum(v0, 0))
            with np.errstate(divide="ignore", invalid="ignore"):
                corr = ac[0] / np.outer(sd, sd)
                auto = np.array([np.diag(a) / v0 for a in ac[1:]]).T
            res["moments"] = {"variables": [names[i] for i in keep], "std": [_n(v) for v in sd], "variance": [_n(v) for v in v0],
                              "correlation": [[_n(v) for v in r] for r in corr], "autocorrelation": [[_n(v) for v in r] for r in auto]}
            log += ["", "THEORETICAL MOMENTS" + (f" (HP filter, lambda = {hp:g})" if hp else ""), f"{'VARIABLE':<14}{'STD. DEV.':>14}{'VARIANCE':>14}",
                    *[f"{names[i]:<14}{sd[k]:>14.6f}{v0[k]:>14.6g}" for k, i in enumerate(keep)]]
        if len(m.exo) > 1 and np.allclose(S, np.diag(np.diag(S))) and len(keep) <= 80:
            vd = _decompose(G, H, P, S, keep, 1600)
            res["variance_decomposition"] = {"variables": [names[i] for i in keep], "shocks": list(m.exo), "share": [[_n(v) for v in r] for r in vd]}
            res["variance_decomposition"]["horizons"] = _horizons(G, H, P, S, keep, sorted({1, 4, 8, 20, 40} | {int(v) for v in re.findall(r"\d+", str(opt.get("conditional_variance_decomposition", ""))) if 0 < int(v) <= 400}))
        if m.exo and (len(show) <= 80 or len(keep) <= 80):          # HP-filtered (1600) moments, for the comparison with data
            show_ = show
            show = show if len(show) <= 80 else keep
            ac = _moments(G, H, P, S, show, 1600, 1)
            v0 = np.maximum(np.diag(ac[0]), 0); v0 = np.where(v0 < 1e-24, 0, v0); sd = np.sqrt(v0)
            with np.errstate(divide="ignore", invalid="ignore"):
                res["hp_moments"] = {"variables": [names[i] for i in show], "std": [_n(v) for v in sd], "loglinear": "loglinear" in opt,
                                     "autocorrelation": [_n(v) for v in np.diag(ac[1]) / v0], "correlation": [[_n(v) for v in r] for r in ac[0] / np.outer(sd, sd)]}
            show = show_
        if two:
            res["second_order"] = {"variables": [names[i] for i in keep], "steady_state": [_n(z[i]) for i in keep], "mean": [_n(z[i] + mean[i]) for i in keep], "risk": [_n(two["ss"][i] / 2) for i in keep]}
            log += ["", "SECOND ORDER", f"{'VARIABLE':<14}{'STEADY STATE':>14}{'MEAN':>14}{'RISK TERM':>14}", *[f"{names[i]:<14}{z[i]:>14.6f}{z[i] + mean[i]:>14.6f}{two['ss'][i] / 2:>14.6g}" for i in keep]]
        if m.welfare:
            res["welfare"] = _part("methods").planner_welfare(m, sol, two, mean); w = res["welfare"]
            log += ["", "OBJECTIVE OF THE PLANNER (discounted sum)", *[f"{k:<44}{w[q]:>18.8f}" for k, q in (("At the steady state", "steady"), ("Unconditional mean", "mean"), ("From the steady state", "from_steady"), ("From the steady state, no past commitments", "from_zero")) if w[q] is not None]]
        states = [names[j] + "(-1)" for j in P] + m.exo
        log += ["", "POLICY AND TRANSITION FUNCTIONS", f"{'':<14}" + "".join(f"{names[i][:12]:>13}" for i in keep),
                *[f"{s[:13]:<14}" + "".join(f"{(G[i, k] if k < len(P) else H[i, k - len(P)]):>13.6f}" for i in keep) for k, s in enumerate(states)]]
    if m.sim is None:
        res["notes"].append("Add stoch_simul(order=1, irf=40); to get impulse responses and moments.")
    res["log"] = "\n".join(log + ([""] + res["notes"] if res["notes"] else []))
    return res


JOB = None


def begin(text, folder="", settings="{}"):
    """For the page: an estimation answers {"running": true} and goes on with go_on(); every other file is solved at once."""
    import json
    import os
    global JOB
    JOB = None
    try:
        if "estimation" in Model(text).later:
            files = {n: open(os.path.join(folder, n), "rb").read() for n in sorted(os.listdir(folder))} if folder else {}
            JOB = _part("estimation").Estimation(text, files, json.loads(settings))
            return '{"running": true}'
    except (ModError, NeedsDynare):
        pass
    return run_json(text, files if JOB is None and "files" in locals() else None)


def go_on(seconds, stop=False):
    """Works for some seconds: {"running": true, "stage", "share"} or {"running": false, "result"}."""
    import json
    try:
        if stop:
            JOB.stop = True
        s = JOB.step(seconds)
        return json.dumps({"running": not s["done"], **s, **({"result": JOB.result()} if s["done"] else {})})
    except NeedsDynare as e:
        out = {"ok": False, "needs_dynare": True, "error": str(e), "log": ""}
    except (ModError, np.linalg.LinAlgError) as e:
        out = {"ok": False, "error": str(e), "log": ""}
    return json.dumps({"running": False, "result": out})


def scenario_json(spec):
    """For the page: a conditional forecast from the end of the data with the last estimation. spec: paths, shocks, periods."""
    import json
    try:
        q = json.loads(spec)
        return json.dumps({"ok": True, "conditional_forecast": JOB.scenario(q["paths"], q["shocks"], int(q.get("periods", 12)))})
    except (ModError, NeedsDynare) as e:
        return json.dumps({"ok": False, "error": str(e)})
    except AttributeError:
        return json.dumps({"ok": False, "error": "Run the estimation again, then set the path."})


def run_json(text, files=None, settings=None):
    import json
    try:
        return json.dumps(solve(text, files, settings))
    except NeedsDynare as e:
        return json.dumps({"ok": False, "needs_dynare": True, "error": str(e), "log": ""})
    except ModError as e:
        return json.dumps({"ok": False, "error": str(e), "log": ""})
    except RecursionError:
        return json.dumps({"ok": False, "error": "An expression in the model is nested too deeply.", "log": ""})
    except (ValueError, np.linalg.LinAlgError, OverflowError, ZeroDivisionError):
        return json.dumps({"ok": False, "error": "The numbers became infinite or not defined on the way to the solution. Check the parameter values, the starting values and the steady state.", "log": ""})


def remarks(text, eqs):
    """The comments of the file next to its equations, as [heading of a block, name of the equation] for each equation. A comment on its own line is a
    heading when it stands above several equations, and a name when nearly every equation has one; a comment behind an equation is its name."""
    out = [["", ""] for _ in eqs]
    if "@#" in text or not eqs:
        return out
    L = text.split("\n"); part = [re.match(r"((?:[^/%'\"]|/(?![/*])|'[^']*'|\"[^\"]*\")*)(.*)$", x, re.S).groups() for x in L]          # code, comment

    def words(c):
        c = re.sub(r"^\(?[\dIVX]{1,4}[.)]\s*", "", " ".join(re.sub(r"^[\s/%#*=\-_~.:|<>]+|[\s*/=\-_~.:|<>]+$", "", c).split()))
        return c[:1].upper() + c[1:] if 2 < len(c) <= 80 and re.search(r"[A-Za-z]{3}", c) and not re.search(r"[=;]", c) else ""
    groups = []
    for i, (ln, _) in enumerate(eqs):
        end = ln - 1
        while end < len(L) - 1 and ";" not in part[end][0]:
            end += 1
        if part[end][1].strip() and ";" in part[end][0] and not (i and eqs[i - 1][0] == ln):
            out[i][1] = words(part[end][1])
        k, own = ln - 2, []                                                       # the comment lines right above, up to the last line of code
        while k >= 0 and not part[k][0].strip():
            own.insert(0, words(part[k][1])); k -= 1
        own = [x for x in own if x]
        if own and len(own) <= 2:
            groups.append([own[0] if len(own) == 1 else own[-1], i])
    if groups:
        size = [b[1] - a[1] for a, b in zip(groups, groups[1:] + [["", len(eqs)]])]
        if sum(n > 1 for n in size) * 2 >= len(size):
            for (t, i), n in zip(groups, size):
                for q in range(i, i + n):
                    out[q][0] = t
        else:
            for t, i in groups:
                out[i][1] = out[i][1] or t
    return out


def equations(text, values=None):
    """The model as it stands in the file, for a report: names, definitions, equations, the steady-state block, and the first-order terms at the
    steady state. values: {name: number} of the solved parameters and variables."""
    m = Model(text); values = values or {}; flat = lambda t: " ".join(t.split())
    out = {"ok": True, "variables": m.endo, "shocks": m.exo, "parameters": list(m.par), "names": {n: {"tex": t, "long": l} for n, (t, l) in m.tex.items()}, "linear": bool(m.linear), "predetermined": sorted(m.predetermined),
           "definitions": [[n, flat(e)] for n, (_, e) in m.locals.items()], "equations": [{"code": flat(t), "name": g.get("name", "") or ", ".join(f"{k}: {g[k]}" for k in ("bind", "relax") if k in g) or c[1], "block": c[0]} for (_, t), g, c in zip(m.eqs, m.tags, remarks(text, m.eqs))], "terms": None,
           "steady": [[n, flat(e)] for _, n, e in m.ssm], "objective": flat(m.objective[1]) if m.objective else None}
    try:
        if not hasattr(m, "codes"):
            m.parse_equations()
        m.exo0 = [0.0] * len(m.exo)
        for ln, n, e in m.init:
            if n in m.exo:
                m.exo0[m.exo.index(n)] = m.number(e, ln, {})
        for k in m.par:
            if values.get(k) is not None:
                m.par[k] = float(values[k])
        base = lambda n: values.get(m.aux[n] if n in m.aux else n, 0.0) if n not in m.aux_exo else m.exo0[m.exo.index(m.aux_exo[n])]
        z = np.array([float(base(n) or 0.0) for n in m.names]); C, B, A, D = (lambda q: (q[2], q[1], q[0], q[3]))(m.jacobian(z))

        def when(n, k):
            q = re.match(r"AUX_(\w+)_lead_(\d+)$", n) if n in m.aux else None; w = re.match(r"AUX_(\w+?)_(?:lag_)?(\d+)$", n) if n in m.aux and not q else None
            own = m.aux_exo.get(n) or m.aux.get(n) or n
            return [own, (k + int(q.group(2)) if q else k - int(w.group(2)) if w else k) + (own in m.predetermined)]
        if len(m.used) == len(m.eqs) and len(m.eqs) <= 200:
            out["terms"] = [[[float(M[r, i]), *when(m.names[i], k)] for M, k in ((B, 0), (A, 1), (C, -1)) for i in np.flatnonzero(np.abs(M[r]) > 1e-13)] + [[float(D[r, i]), m.exo[i], 0] for i in np.flatnonzero(np.abs(D[r]) > 1e-13)] for r in range(len(m.eqs))]
    except (ModError, NeedsDynare, ArithmeticError, ValueError, TypeError, IndexError, KeyError):
        pass                                                                # the equations are enough
    return out


def series_json(name, path, wanted):
    """The observed series of a data file as lists of numbers, for the Dynare server; an empty cell is None."""
    import json
    try:
        want = json.loads(wanted); Y = _part("estimation").read_data(name, open(path, "rb").read(), want)
        return json.dumps({"ok": True, "data": {v: [float(x) if math.isfinite(x) else None for x in Y[:, i]] for i, v in enumerate(want)}})
    except ModError as e:
        return json.dumps({"ok": False, "error": str(e)})


def equations_json(text, values="{}"):
    import json
    try:
        return json.dumps(equations(text, json.loads(values)))
    except (ModError, NeedsDynare) as e:
        return json.dumps({"ok": False, "error": str(e)})
    except Exception:
        return json.dumps({"ok": False, "error": "The equations could not be read."})


def quick(text):
    """Only stability and standard deviations, for maps over parameters and the search for a policy rule."""
    try:
        m = Model(text)
        sol = m.solve()
        out = {"ok": True, "unstable": sol["unstable"], "forward": sol["forward"], "satisfied": "G" in sol}
        if "G" in sol:
            keep = [m.endo.index(v) for v in m.varlist] or list(range(len(m.endo)))
            v = np.diag(_moments(sol["G"], sol["H"], sol["P"], _sigma(m), keep, 0, 0)[0])
            out["std"] = {m.names[i]: _n(math.sqrt(max(x, 0)) if x == x else math.nan) for i, x in zip(keep, v)}
        return out
    except (ModError, NeedsDynare, np.linalg.LinAlgError, ZeroDivisionError, OverflowError, ValueError) as e:
        return {"ok": False, "error": str(e)}


def quick_json(texts):
    import json
    return json.dumps([quick(t) for t in json.loads(texts)])
