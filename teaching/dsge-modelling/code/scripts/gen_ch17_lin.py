"""Second derivation for Ch17: hand log-linearised housing model, steady state from scipy.fsolve (independent of the Octave steady-state file)."""
import numpy as np, os
from scipy.optimize import fsolve
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
be, bb, mw, ph, m, j = .99, .97, .64, 1.0, .55, .15
R = 1 / be; wsLs, wbLb = mw / 3, (1 - mw) / 3
def f(x):
    q, hb = x; hs = 1 - hb; b = m * q * hb / R; cs = wsLs + (R - 1) * b; cb = wbLb - (R - 1) * b; mu = (1 / cb) * (1 / R - bb)
    return [(1 - be) * q / cs - j / hs, q / cb - j / hb - bb * q / cb - mu * m * q]
q, hb = fsolve(f, [4, .2], xtol=1e-14); hs = 1 - hb; b = m * q * hb / R; cs = wsLs + (R - 1) * b; cb = wbLb - (R - 1) * b; mu = (1 / cb) * (1 / R - bb)
P = dict(beta=be, betab=bb, muw=mw, phi=ph, m=m, rho_a=.9, rho_j=.9, kk=1 - R * bb, css=cs, cbb=cb, qhs=q * hs, qhb=q * hb, bss=b, wsLs=wsLs, wbLb=wbLb, Rb=R * b,
         Tq=q / cb, Tj=j / hb, Tb=bb * q / cb, Tm=mu * m * q, hss=hs, hbs=hb)
txt = "// housing_lin.mod -- the housing model log-linearised BY HAND (second derivation). Variables are log-deviations from the steady state.\n"
txt += "// Steady-state ratios below come from scipy.fsolve in scripts/gen_ch17_lin.py, not from the Dynare steady-state file.\n"
txt += "var cs cb Ls Lb Y ws wb q hs hb b R mu A j;\nvarexo e_a e_j;\nparameters " + " ".join(P) + ";\n"
txt += "".join(f"{k} = {v:.15g};\n" for k, v in P.items())
txt += """model(linear);
  cs = cs(+1) - R;
  q - cs = (1-beta)*(j - hs) + beta*(q(+1) - cs(+1));
  phi*Ls = ws - cs;
  phi*Lb = wb - cb;
  Y = A + muw*Ls + (1-muw)*Lb;
  ws = Y - Ls;
  wb = Y - Lb;
  css*cs + qhs*(hs - hs(-1)) + bss*b = wsLs*(ws + Ls) + Rb*(R(-1) + b(-1));
  cbb*cb + qhb*(hb - hb(-1)) + Rb*(R(-1) + b(-1)) = bss*b + wbLb*(wb + Lb);
  cb = -R - kk*mu + (1-kk)*cb(+1);
  Tq*(q - cb) = Tj*(j - hb) + Tb*(q(+1) - cb(+1)) + Tm*(mu + q(+1));
  b = q(+1) + hb - R;
  hss*hs + hbs*hb = 0;
  A = rho_a*A(-1) + e_a;
  j = rho_j*j(-1) + e_j;
end;
shocks;
  var e_a; stderr 0.01;
  var e_j; stderr 0.10;
end;
stoch_simul(order=1, irf=40, nograph);
"""
open(os.path.join(ROOT, "dynare/housing_lin.mod"), "w").write(txt)
print("q,hb,b,cs,cb,mu", q, hb, b, cs, cb, mu)
