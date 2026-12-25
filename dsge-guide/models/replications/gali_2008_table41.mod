// Replication: Galí (2008), "Monetary Policy, Inflation, and the Business Cycle", chapter 4, Table 4.1.
// Written by Tuhin G. M. Al Mamun from the equations of the book; J. Pfeifer's public DSGE_mod files served as a reference. Quarterly, in percent.
// RULE 1: Taylor rule i = phi_pi*pi + phi_y*y;  RULE 2: constant money growth
@#ifndef RULE
  @#define RULE = 1
@#endif
@#ifndef PHI_PI
  @#define PHI_PI = 1.5
@#endif
@#ifndef PHI_Y
  @#define PHI_Y = 0.125
@#endif
@#ifndef SD_ZETA
  @#define SD_ZETA = 0
@#endif
var x y pi i rn a l dz;
varexo eps_a eps_z;
parameters beta sigma varphi alpha epsilon theta eta rho_a rho_z phi_pi phi_y psi lambda kappa;

beta = 0.99;  sigma = 1;  varphi = 1;  alpha = 1/3;  epsilon = 6;  theta = 2/3;  eta = 4;  rho_a = 0.9;  rho_z = 0.6;
phi_pi = @{PHI_PI};  phi_y = @{PHI_Y};
psi    = (1 + varphi) / (sigma*(1 - alpha) + varphi + alpha);
lambda = (1 - theta)*(1 - beta*theta)/theta * (1 - alpha)/(1 - alpha + alpha*epsilon);
kappa  = lambda * (sigma + (varphi + alpha)/(1 - alpha));

model(linear);
  pi = beta*pi(+1) + kappa*x;                    // Phillips curve
  x  = x(+1) - (i - pi(+1) - rn)/sigma;          // IS curve
  rn = -sigma*psi*(1 - rho_a)*a;                 // natural rate
  y  = x + psi*a;                                // output
  a  = rho_a*a(-1) + eps_a;                      // technology
  l  = y - eta*i;                                // real balances before the money demand shock
  dz = rho_z*dz(-1) + eps_z;                     // growth of the money demand shock
@#if RULE == 1
  i  = phi_pi*pi + phi_y*y;
@#else
  l - l(-1) - dz + pi = 0;                       // constant money growth
@#endif
end;

shocks;
  var eps_a; stderr 1;
  var eps_z; stderr @{SD_ZETA};
end;

steady;
check;
stoch_simul(order=1, irf=0, nograph) x pi y i;
