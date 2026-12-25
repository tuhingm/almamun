"""Designed and implemented by Dr Tuhin Al Mamun.
Checks "Problems of your agents" in the DSGE Lab: the examples of agents.js are written as Dynare files by the program and once more by hand,
with the first-order conditions of a textbook; both files must give the same steady state and the same impulse responses. In every text each
equation of the model must stand once.   python tools/test_dsge_agents.py"""
import json, math, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent; LAB = ROOT / "oes" / "dsge"; sys.path.insert(0, str(LAB)); sys.dont_write_bytecode = True
import solver  # noqa: E402

JS = """const p = process.argv[1]; ["modelmath", "modequations", "derivation", "agents"].forEach(f => require(p + "/" + f + ".js")); const out = {};
for (const [k, e] of Object.entries(OESAgents.EXAMPLES)) { const m = OESAgents.write(e), t = m.paper(), codes = t.blocks.filter(b => b.k === "eq" && b.code).map(b => b.code); out[k] = {mod: m.mod, count: m.count, eqs: m.eqs.length, shown: codes.length, once: new Set(codes).size, bad: t.blocks.filter(b => /undefined|NaN/.test(JSON.stringify(b))).length}; }
const wrong = [[{agents: [{name: "H", goal: "log(c", choices: "c"}], shocks: "e = 1"}, "cannot be read"], [{agents: [{name: "H", goal: "log(c)", choices: "k"}], shocks: "e = 1"}, "neither in the objective"], [{agents: [{name: "H", goal: "log(c)", choices: "c", limits: "c + k = k(-1)"}], shocks: "e = 1", rest: "a = e"}, "more"], [{agents: [{name: "H", goal: "log(c) - k(-1)", choices: "c, k"}], shocks: "e = 1"}, "only with a lag"], [{agents: [], shocks: "e = 1"}, "at least one agent"], [{agents: [{name: "H", goal: "log(c)", choices: "c", limits: "c + k = a*k(-1)"}, {name: "F", goal: "k - k(-1)", choices: "k"}], shocks: "e = 1"}, "discount factor"]];
out.errors = wrong.map(([d, want]) => { let t; try { t = OESAgents.write(d).count; } catch (e) { t = e.message; } return [want, t]; }); console.log(JSON.stringify(out));"""
HAND = {
    "rbc": ("c n k w rk y i a", """1/c = beta*(rk(+1)+1-delta)/c(+1); chi*n^phi = w/c; w = (1-alpha)*y/n; rk = alpha*y/k(-1); y = a*k(-1)^alpha*n^(1-alpha); y = c + i; k = (1-delta)*k(-1) + i; log(a) = rho*log(a(-1)) + e;"""),
    "nk": ("c n w R pi y mc v a", """1/c = beta*R/pi(+1)/c(+1); chi*n^phi = w/c; w = mc*a; y = a*n; 1 - epsilon + epsilon*mc - psi*(pi-1)*pi + beta*c/c(+1)*psi*(pi(+1)-1)*pi(+1)*y(+1)/y = 0; y = c + psi/2*(pi-1)^2*y;
     R = 1/beta*pi^phi_pi*(y/steady_state(y))^phi_y*exp(v); v = rho_v*v(-1) + e_v; log(a) = rho_a*log(a(-1)) + e_a;"""),
    "credit": ("c h n b cb hb nb w wb R q mu y a", """q/c = j/h + beta*q(+1)/c(+1); n^phi = w/c; 1/c = beta*R/c(+1); q/cb = j/hb + betab*q(+1)/cb(+1) + mu*m*q(+1)/R; nb^phi = wb/cb; 1/cb - mu = betab*R/cb(+1); b = m*q(+1)*hb/R;
     cb + q*(hb-hb(-1)) + R(-1)*b(-1) = wb*nb + b; h + hb = 1; w = gam*y/n; wb = (1-gam)*y/nb; y = a*n^gam*nb^(1-gam); y = c + cb; log(a) = rho*log(a(-1)) + e;"""),
    "digital": ("c n k d w rk rd kg ig y a v g", """1/c = beta*(rk(+1)+1-delta)/c(+1); 1/(c*v) = beta*(rd(+1) + (1-deltad)/v(+1))/c(+1); chi*n^phi = w/c; w = (1-alpha-gam)*y/n; rk = alpha*y/k(-1); rd = gam*y/d(-1); y = a*kg(-1)^alphag*k(-1)^alpha*d(-1)^gam*n^(1-alpha-gam);
     y = c + k - (1-delta)*k(-1) + (d - (1-deltad)*d(-1))/v + ig; kg = (1-deltag)*kg(-1) + ig; ig = igbar*g; log(a) = rho_a*log(a(-1)) + e_a; log(v) = rho_v*log(v(-1)) + e_v; log(g) = rho_g*log(g(-1)) + e_g;""")}


def main():
    made = json.loads(subprocess.run(["node", "-e", JS, str(LAB)], capture_output=True, text=True, check=True).stdout); bad = tests = 0

    def test(ok, *what):
        nonlocal bad, tests; tests += 1
        if not ok: bad += 1; print("XX", *what)
    for want, got in made.pop("errors"): test(want in got, "message", repr(want), "not in", repr(got))
    for k, m in made.items():
        test(m["count"] == "", k, m["count"]); test(m["eqs"] == m["shown"] == m["once"] and not m["bad"], k, "text", m["eqs"], m["shown"], m["once"], m["bad"])
        names, eqs = HAND[k]; mod = m["mod"]; head = mod[mod.index("varexo"):mod.index("model;")]; head = "\n".join(l for l in head.split("\n") if not l.startswith("predetermined")); start = mod[mod.index("initval;"):]
        keep = set(names.split()); start = "\n".join(l for l in start.split("\n") if not (" = " in l and not l.strip().startswith("var") and l.split("=")[0].strip() not in keep)); start = start[:start.index("stoch_simul")] + "stoch_simul(order=1, irf=20);"
        a = json.loads(solver.run_json(mod[:mod.index("stoch_simul")] + "stoch_simul(order=1, irf=20);")); b = json.loads(solver.run_json(f"var {names};\n{head}\nmodel;\n{eqs}\nend;\n{start}"))
        test(a.get("ok") and b.get("ok"), k, a.get("error"), b.get("error"))
        if not (a.get("ok") and b.get("ok")): continue
        A, B = ({x["name"]: x["value"] for x in q["steady_state"]} for q in (a, b)); test(all(abs(A[n] - B[n]) < 1e-7 * max(1, abs(B[n])) for n in B), k, "steady state")
        I, J = ({(d["shock"], d["variable"]): d["values"] for d in q["irfs"]} for q in (a, b)); common = [z for z in J if z in I]; gap = max(max(abs(x - y) for x, y in zip(I[z], J[z])) / max(1e-12, max(map(abs, J[z]))) for z in common if max(map(abs, J[z])) > 1e-9); test(gap < 1e-6, k, "impulse responses", gap); print(f"{k}: {len(common)} impulse responses, largest relative difference {gap:.1e}")
    # the comments of a file are the headings of its blocks and the names of its equations
    q = solver.equations("""var c k y a w n;
varexo e; parameters beta alpha delta rho; beta=.99;alpha=.33;delta=.025;rho=.9;
model;
// ----------------
// 1. Households
// ----------------
1/c = beta/c(+1)*(alpha*y(+1)/k + 1 - delta);   // Euler equation
n = w/c;
% Firms
y = a*k(-1)^alpha*n^(1-alpha);
w = (1-alpha)
    *y/n;    // labor demand
/* Market clearing */
y = c + k - (1-delta)*k(-1);
log(a) = rho*log(a(-1)) + e;
end;
initval; c=.8;k=10;y=1;a=1;w=2;n=.4; end;
steady; stoch_simul(order=1);""")["equations"]
    test([(x["block"], x["name"]) for x in q] == [("Households", "Euler equation"), ("Households", ""), ("Firms", ""), ("Firms", "Labor demand"), ("Market clearing", ""), ("Market clearing", "")], "comments", q)
    print(f"{tests} checks, {bad} differ"); return bad


if __name__ == "__main__": sys.exit(1 if main() else 0)
