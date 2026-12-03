import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def write(lam, phipi, path):
    be, eps, thc, ph, phix, rho = .99, 6, .75, 1.0, .125, .5
    psi = (eps - 1) * thc / ((1 - thc) * (1 - be * thc)); wss = (eps - 1) / eps; L = 1 / 3; Cs = L; ch = wss * L; cs = (Cs - lam * ch) / (1 - lam)
    t = f"""// tank_lin.mod -- the TANK model log-linearised by hand (second derivation); log-deviations.
var cs ch c L Y w pi R em;
varexo e_m;
parameters beta phi phipi phix rho_m kp wcs wch;
beta = {be}; phi = {ph}; phipi = {phipi}; phix = {phix}; rho_m = {rho};
kp = {(eps-1)/psi:.15g};     // (eps-1)/psi
wcs = {(1-lam)*cs/Cs:.15g};  wch = {lam*ch/Cs:.15g};
model(linear);
  cs = cs(+1) - (R - pi(+1));
  phi*L = w - cs;
  Y = L;
  ch = w + L;
  c = wcs*cs + wch*ch;
  c = Y;
  pi = beta*pi(+1) + kp*w;
  R = phipi*pi + phix*Y + em;
  em = rho_m*em(-1) + e_m;
end;
shocks;
  var e_m; stderr 0.0025;
end;
stoch_simul(order=1, irf=40, nograph);
"""
    open(path, "w").write(t)
if __name__ == "__main__": write(0.0, 1.5, os.path.join(ROOT, "dynare/tank_lin.mod"))
