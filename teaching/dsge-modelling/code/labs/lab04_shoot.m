% Lab 4: nonlinear impulse response of the Ramsey model by shooting
beta=0.99; alpha=0.33; delta=0.025; rho=0.95; T=400;
kss = (alpha/(1/beta-1+delta))^(1/(1-alpha)); css = kss^alpha - delta*kss;
a = zeros(T+1,1); a(1) = 0.01; for t = 2:T+1, a(t) = rho*a(t-1); end
function [c,k,ok] = path(c1,a,kss,beta,alpha,delta,T)
  c = zeros(T,1); k = zeros(T,1); k0 = kss;
  c(1) = c1; k(1) = exp(a(1))*k0^alpha + (1-delta)*k0 - c(1); ok = 0;
  for t = 1:T-1
    c(t+1) = beta*c(t)*(alpha*exp(a(t+1))*k(t)^(alpha-1)+1-delta);
    k(t+1) = exp(a(t+1))*k(t)^alpha + (1-delta)*k(t) - c(t+1);
    if k(t+1) < 0 || c(t+1) <= 0, ok = -1; return; end    % c1 too high
    if k(t+1) > 1.5*kss, ok = 1; return; end              % c1 too low
  end
end
lo = 0.5*css; hi = 1.5*css;
for it = 1:200
  mid = (lo+hi)/2; [c,k,ok] = path(mid,a,kss,beta,alpha,delta,T);
  if ok == -1, hi = mid; else lo = mid; end
end
[c,k,ok] = path(mid,a,kss,beta,alpha,delta,T);
H = 60; cd_ = 100*(c(1:H)/css-1); kd = 100*(k(1:H)/kss-1);   % first 60 quarters, before the knife-edge path peels off
[cp,qc] = max(cd_); [kp,qk] = max(kd);
printf('steady state: k = %.2f, c = %.3f, k/y = %.2f\n', kss, css, kss/kss^alpha);
printf('consumption: impact %.2f%%, peak %.2f%% in quarter %d\n', cd_(1), cp, qc);
printf('capital:     impact %.2f%%, peak %.2f%% in quarter %d\n', kd(1), kp, qk);
