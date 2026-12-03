// rank_fg.mod -- representative-agent counterpart of the Chapter 33 HANK: same NKPC, same Taylor rule, CRRA = sig (percent units)
var pi x i nu;
varexo e_nu;
parameters betank kappa sig phipi phiy rhonu;
betank=0.995; kappa=0.1; sig=2; phipi=1.5; phiy=0.125; rhonu=0.0;
model(linear);
  pi = betank*pi(+1) + kappa*x;
  x = x(+1) - (1/sig)*(i - pi(+1));
  i = phipi*pi + phiy*x + nu;
  nu = rhonu*nu(-1) + e_nu;
end;
shocks;
  var e_nu; periods 9; values 0.25;
end;
steady;
perfect_foresight_setup(periods=120);
perfect_foresight_solver;
