% Lab 1: a reduced-form slope is not a structural parameter (Lucas critique, toy example)
% Structure: pi_t = beta*E_t pi_{t+1} + kappa*x_t, with x_t an AR(1) driven by policy-dependent persistence rho.
rand('seed',1); randn('seed',1);
beta = 0.99; kappa = 0.1717; T = 20000;
for rho = [0.5 0.9]
  e = randn(T,1); x = zeros(T,1);
  for t = 2:T, x(t) = rho*x(t-1) + e(t); end
  pi_ = kappa*x/(1-beta*rho);           % the rational-expectations solution
  X = [ones(T,1) x]; b = X\pi_;
  printf('rho = %.1f: OLS slope of pi on x = %.4f  (theory kappa/(1-beta*rho) = %.4f; structural kappa = %.4f)\n', rho, b(2), kappa/(1-beta*rho), kappa);
end
