% Lab 24: zero lower bound by guess-and-verify (the piecewise-linear logic of Occbin), own code, no Dynare
beta=0.99; sigma=1; phi=1; theta=0.75; phip=1.5; phix=0.125; rho=0.85;
lambda=(1-theta)*(1-beta*theta)/theta; kappa=lambda*(sigma+phi); ibar=1/beta-1; T=80;
function [pi_,x,i,bound] = solve_path(shock, bound, beta, kappa, sigma, phip, phix, rho, ibar, T)
  n = 2*T; M = zeros(n); rhs = zeros(n,1);                 % unknowns pi_1..pi_T, x_1..x_T
  for t = 1:T
    rn = shock*rho^(t-1);
    r = 2*t-1;                                             % Phillips curve
    M(r,t) = 1; M(r,T+t) = -kappa; if t < T, M(r,t+1) = -beta; end
    r = 2*t;                                               % IS curve with i_t substituted
    M(r,T+t) = 1; if t < T, M(r,T+t+1) = -1; M(r,t+1) = -1/sigma; end
    % x_t - x_{t+1} + (i_t - pi_{t+1} - rn)/sigma = 0
    if bound(t)
      rhs(r) = -(-ibar - rn)/sigma;                        % i_t = -ibar
    else
      M(r,t) = M(r,t) + phip/sigma; M(r,T+t) = M(r,T+t) + phix/sigma; rhs(r) = rn/sigma;
    end
  end
  z = M\rhs; pi_ = z(1:T); x = z(T+1:end);
  i = phip*pi_ + phix*x; i(bound) = -ibar;
end
printf('%8s %8s %6s | %9s %9s %10s | %9s %10s\n','shock','annual','qtrs','rate lin','gap lin','gap Occbin','pi lin','pi Occbin');
for s = [-0.2 -0.5 -1 -1.5 -2 -3]
  sh = s/100;
  [pl,xl,il] = solve_path(sh, false(T,1), beta,kappa,sigma,phip,phix,rho,ibar,T);
  b = (il < -ibar);
  for it = 1:200
    [po,xo,io,b0] = solve_path(sh, b, beta,kappa,sigma,phip,phix,rho,ibar,T);
    bn = (phip*po + phix*xo < -ibar);
    if all(bn == b), break; end
    b = bn;
  end
  printf('%8.1f %8.1f %6d | %9.2f %9.2f %10.2f | %9.2f %10.2f\n', s, 4*s, sum(b), 100*il(1), 100*xl(1), 100*xo(1), 100*pl(1), 100*po(1));
end
