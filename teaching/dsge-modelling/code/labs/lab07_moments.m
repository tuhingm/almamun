% Lab 7: HP-filtered moments of the RBC model, in theory-length and sample-length simulations
randn('seed',7);
[P,Q,info] = rbc_model(1);
sig = 0.01; lam = 1600;
function m = moments(z, lam)
  % z: 8 x T log-deviations ordered y c i n k w r a ; returns HP-cycle moments
  T = size(z,2); cyc = zeros(5,T); idx = [1 2 3 4 6];
  for j = 1:5, x = z(idx(j),:)'; cyc(j,:) = (x - hp_trend(x,lam))'; end
  sd = std(cyc,0,2);
  m = [100*sd(1); sd(2)/sd(1); sd(3)/sd(1); sd(4)/sd(1); sd(5)/sd(1); corr(cyc(1,:)',cyc(4,:)'); corr(cyc(1,:)',cyc(2,:)')];
end
function z = simulate(P,Q,T,sig)
  z = zeros(8,T); e = sig*randn(T,1);
  for t = 2:T, z(:,t) = P*z(:,t-1) + Q*e(t); end
end
lab = {'sd(output), %','sd(c)/sd(y)','sd(i)/sd(y)','sd(n)/sd(y)','sd(w)/sd(y)','corr(y,n)','corr(y,c)'};
long = moments(simulate(P,Q,20000,sig),lam);
R = zeros(7,500);
for r = 1:500, R(:,r) = moments(simulate(P,Q,200,sig),lam); end
printf('%-14s %10s %10s %10s %10s\n','moment','long run','sample med','5th pct','95th pct');
for j = 1:7
  q = sort(R(j,:)); printf('%-14s %10.2f %10.2f %10.2f %10.2f\n', lab{j}, long(j), median(q), q(25), q(475));
end
% calibrating the shock from a 200-quarter sample (Solow residual logic): AR(1) fit of a
rhohat = zeros(500,1);
for r = 1:500
  z = simulate(P,Q,200,sig); a = z(8,:)'; rhohat(r) = a(1:end-1)\a(2:end);
end
q = sort(rhohat); printf('rho-hat from 200 quarters: median %.2f, 5th-95th percentile %.2f - %.2f (true 0.95)\n', median(q), q(25), q(475));
