% Lab 10: four policies after a 1% cost-push shock
beta=0.99; kappa=0.25*(1-0.99*0.75)/0.75*2; ax=kappa/6; H=400;
kinds = {'taylor','strict','disc','commit'}; lab = {'Taylor rule','Strict inflation targeting','Discretion','Commitment'};
printf('%-27s %9s %8s %7s %12s %8s\n','','pi(imp.)','gap','rate','price level','loss');
for k = 1:4
  [P,Q,info] = cp_policy(kinds{k});
  z = zeros(4,H); z(:,1) = Q*1;  for t = 2:H, z(:,t) = P*z(:,t-1); end
  loss = 0; for t = 1:H, loss = loss + beta^(t-1)*0.5*(z(1,t)^2 + ax*z(2,t)^2); end
  printf('%-27s %9.2f %8.2f %7.2f %12.2f %8.3f\n', lab{k}, z(1,1), z(2,1), z(3,1), sum(z(1,:)), loss);
end
printf('\nUnconditional volatility (sd of the shock = 1%%)\n');
printf('%-27s %7s %7s %7s %10s\n','','sd(pi)','sd(x)','sd(i)','loss/period');
for k = 1:4
  [P,Q,info] = cp_policy(kinds{k});
  S = zeros(4); for it = 1:3000, S = P*S*P' + Q*Q'; end
  s = sqrt(diag(S));
  printf('%-27s %7.2f %7.2f %7.2f %10.3f\n', lab{k}, s(1), s(2), s(3), 0.5*(S(1,1)+ax*S(2,2)));
end
