% Lab 11a: the policy frontier. Taylor rules with phi_x = 0 against discretion and commitment
beta=0.99; kappa=0.25*(1-0.99*0.75)/0.75*2; ax=kappa/6;
printf('%-12s %8s %8s %12s\n','phi_pi','sd(pi)','sd(x)','loss/period');
function [sp,sx,L] = vol(P,Q,ax)
  S = zeros(4); for it = 1:4000, S = P*S*P' + Q*Q'; end
  sp = sqrt(S(1,1)); sx = sqrt(S(2,2)); L = 0.5*(S(1,1)+ax*S(2,2));
end
for pp = [1.05 1.5 2 3 5 10 30]
  [P,Q,info] = cp_policy('taylor', pp, 0); [sp,sx,L] = vol(P,Q,ax);
  printf('%-12.2f %8.2f %8.2f %12.3f\n', pp, sp, sx, L);
end
[P,Q] = cp_policy('disc');   [sp,sx,L] = vol(P,Q,ax); printf('%-12s %8.2f %8.2f %12.3f\n','Discretion', sp, sx, L);
[P,Q] = cp_policy('commit'); [sp,sx,L] = vol(P,Q,ax); printf('%-12s %8.2f %8.2f %12.3f\n','Commitment', sp, sx, L);
