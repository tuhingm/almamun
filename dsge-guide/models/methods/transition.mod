// Designed and implemented by Dr Tuhin Al Mamun.
// Growth model with labor and a tax on capital income: a permanent tax cut that is announced two years before it starts.
// Perfect foresight: nonlinear equations, solved for all quarters together.
var c k y l i r w;
varexo tau z;
parameters alpha beta delta psi g_y;

alpha = 0.33;  beta = 0.99;  delta = 0.025;  psi = 1.8;
g_y = 0.2;                                        // government spending, share of output

model;
  1/c = beta/c(+1) * (1 + (1 - tau(+1))*(r(+1) - delta));     // saving
  psi/(1 - l) = w/c;                                          // labor supply
  y = z * k(-1)^alpha * l^(1 - alpha);                        // production
  r = alpha*y/k(-1);                                          // return on capital
  w = (1 - alpha)*y/l;                                        // wage
  k = (1 - delta)*k(-1) + i;                                  // capital
  y*(1 - g_y) = c + i;                                        // resources; the rest of the budget is balanced by lump-sum taxes
end;

steady_state_model;
  r = delta + (1/beta - 1)/(1 - tau);
  w = (1 - alpha) * z^(1/(1 - alpha)) * (alpha/r)^(alpha/(1 - alpha));
  l = 1 / (1 + psi*((1 - g_y) - delta*alpha/r)/(1 - alpha));      // from labor supply, with c/y and y/l known
  y = w*l/(1 - alpha);
  k = alpha*y/r;
  i = delta*k;
  c = y*(1 - g_y) - i;
end;

initval;  tau = 0.35;  z = 1;  end;   steady;       // the tax before the reform
endval;   tau = 0.25;  z = 1;  end;   steady;       // the tax after the reform

shocks;
  var tau;  periods 1:8;  values 0.35;             // the old rate stays for eight quarters after the announcement
end;

perfect_foresight_setup(periods = 300);
perfect_foresight_solver;
