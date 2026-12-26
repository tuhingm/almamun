"""Bernanke, Gertler and Gilchrist (1999), section 4.2: the log-linear equations of the paper, and the three assumptions that lead from them to the Model Maker."""
import json
def text(nu, early, nominal=0, exact=0, adjust=0):
    """nu: elasticity of the premium. early=1: prices set before the shock, the rule reacts to past inflation and entrepreneurs work and consume, as in the paper."""
    debt = "(rn(-1) - pi)" if nominal else "r(-1)"
    worth = f"gam*Rk*(lev*(rk + q(-1) + kk(-1)) - (lev-1)*({debt} - nu*(nn(-1) - q(-1) - kk(-1))) - lev*(q(-1) + kk(-1)) + nn(-1))" if exact else f"gam*Rk*lev*(rk - {debt}) + {debt} + nn(-1)"
    return f"""var y c i q kk nn rk r rn pi x h{' ppi' if early else ''};
varexo e_m;
parameters beta alpha delta X Om eta phi nu gam lev Rk KY IY GY CEY CY eps kap rho zeta;
beta = 0.99; alpha = 0.35; delta = 0.025; X = 1.2; Om = {'0.64/0.65' if early else '1'}; eta = 3; phi = 0.25; nu = {nu}; gam = 0.9728; lev = 2; rho = 0.9; zeta = 0.11;
Rk = 1/beta + 0.02/4; KY = alpha/X/(Rk-1+delta); IY = delta*KY; GY = 0.2; CEY = {'0.01' if early else '0'}; CY = 1-IY-GY-CEY; eps = (1-delta)/(1-delta+alpha/(X*KY)); kap = (1-0.75)*(1-0.75*beta)/0.75;
model(linear);
  y = CY*c + IY*i + CEY*nn;
  c = -r + c(+1);
  r = rn - pi(+1);
  rk(+1) - r = -nu*(nn - q - kk);
  rk = (1-eps)*(y - kk(-1) - x) + eps*q{' + delta/(1-delta)*eps*q' if adjust else ''} - q(-1);
  q = phi*(i - kk(-1));
  y = alpha*kk(-1) + (1-alpha)*Om*h;
  y - h - x - c = h/eta;
  {'pi = ppi(-1); ppi = -kap*x(+1) + beta*pi(+2);' if early else 'pi = -kap*x + beta*pi(+1);'}
  kk = delta*i + (1-delta)*kk(-1);
  nn = {worth};
  rn = rho*rn(-1) + zeta*pi{'(-1)' if early else ''} + e_m;
end;
shocks; var e_m; stderr 0.0625; end;
steady; check;
stoch_simul(order=1, irf=20, nograph) y i;
"""
def ratios(solver, **k):
    r = []
    for nu in (0.05, 0):
        j = json.loads(solver.run_json(text(nu, **k))); assert j["ok"], j.get("error"); r.append({q["variable"]: q["values"][0] for q in j["irfs"]})
    return [r[0][v] / r[1][v] for v in ("y", "i")]
STEPS = [("paper", dict(early=1)), ("timing", dict(early=0)), ("nominal", dict(early=0, nominal=1)), ("worth", dict(early=0, nominal=1, exact=1)), ("adjust", dict(early=0, nominal=1, exact=1, adjust=1))]
