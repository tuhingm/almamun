% Lab 11b: forward guidance as a rate peg. Perfect-foresight solution of a stacked linear system.
% pi_t = beta*pi_{t+1} + kappa*x_t ;  x_t = m*x_{t+1} - (i_t - pi_{t+1}) ;  i_t = -0.0025 for t<=H, Taylor rule afterwards.
beta=0.99; kappa=0.25*(1-0.99*0.75)/0.75*2; phip=1.5; phix=0.125; T=120;
function g = impact_gap(H, m, beta, kappa, phip, phix, T)
  n = 2*T; M = zeros(n); rhs = zeros(n,1);        % unknowns: pi_1..pi_T, x_1..x_T
  ip = @(t) t; ix = @(t) T+t;
  for t = 1:T
    r = 2*t-1;                                     % Phillips curve
    M(r,ip(t)) = 1; M(r,ix(t)) = -kappa; if t < T, M(r,ip(t+1)) = -beta; end
    r = 2*t;                                       % IS curve:  x_t - m x_{t+1} + i_t - pi_{t+1} = 0
    M(r,ix(t)) = 1; if t < T, M(r,ix(t+1)) = -m; M(r,ip(t+1)) = -1; end
    if t <= H, rhs(r) = 0.0025;                    % peg:  i_t = -0.0025  -> x - m x' - pi' = +0.0025
    else, M(r,ip(t)) = M(r,ip(t)) + phip; M(r,ix(t)) = M(r,ix(t)) + phix; end
  end
  z = M \ rhs; g = 100*z(ix(1));
end
Hs = [1 2 4 8 12 16 20];
printf('%-26s','Output gap on impact (%)'); printf('  H=%-5d', Hs); printf('\n');
for m = [1 0.85 0.7 0.5]
  printf('%-26s', sprintf('Euler multiplier m = %.2f', m));
  for H = Hs, printf('  %7.2f', impact_gap(H, m, beta, kappa, phip, phix, T)); end
  printf('\n');
end
