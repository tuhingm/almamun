% Lab 12: small open economy under three regimes (1% technology shock, 1% Mainland output shock)
regs = {'ditr','cpi','peg'}; lab = {'DITR','CPI rule','Peg'};
[~,~,~,nm] = soe_model('ditr'); ix = @(n) find(strcmp(nm,n));
printf('%-26s %9s %9s %9s | %9s %9s %9s\n','Impact response','tech DITR','CPI','Peg','Main DITR','CPI','Peg');
rows = {'Output gap (%)','x',100; 'Domestic inflation (pp, ann.)','pi_h',400; 'CPI inflation (pp, ann.)','pi',400; 'Nominal rate (pp, ann.)','i',400; 'Nominal exch. rate (%)','e',100};
R = zeros(5,6);
for k = 1:3
  [P,Q,info] = soe_model(regs{k});
  for j = 1:5
    R(j,k)   = rows{j,3}*Q(ix(rows{j,2}),1)*0.01;
    R(j,k+3) = rows{j,3}*Q(ix(rows{j,2}),2)*0.01;
  end
end
for j = 1:5, printf('%-26s %+9.2f %+9.2f %+9.2f | %+9.2f %+9.2f %+9.2f\n', rows{j,1}, R(j,:)); end
% welfare loss per period: 0.5*(var(pi_h) + (kappa/6)*var(x)), shock sd = 1%, quantities in %
kappa = 0.25*(1-0.99*0.75)/0.75*2; ax = kappa/6;
function L = loss(P,Q,col,ix,ax)
  S = zeros(15); q = Q(:,col)*1;  for it = 1:4000, S = P*S*P' + q*q'; end
  L = 0.5*(S(ix('pi_h'),ix('pi_h')) + ax*S(ix('x'),ix('x')));
end
printf('\n%-24s %10s %10s %10s\n','Loss per period (%^2)','Technology','Mainland','Both');
for pp = [1.5 3 5]
  [P,Q] = soe_model('ditr',pp,0.125); a = loss(P,Q,1,ix,ax); b = loss(P,Q,2,ix,ax);
  printf('%-24s %10.4f %10.4f %10.4f\n', sprintf('DITR, phi_pi=%g',pp), a, b, a+b);
end
for pp = [1.5 3 5]
  [P,Q] = soe_model('cpi',pp,0.125); a = loss(P,Q,1,ix,ax); b = loss(P,Q,2,ix,ax);
  printf('%-24s %10.4f %10.4f %10.4f\n', sprintf('CPI rule, phi_pi=%g',pp), a, b, a+b);
end
[P,Q] = soe_model('peg'); a = loss(P,Q,1,ix,ax); b = loss(P,Q,2,ix,ax);
printf('%-24s %10.4f %10.4f %10.4f\n','Peg', a, b, a+b);
