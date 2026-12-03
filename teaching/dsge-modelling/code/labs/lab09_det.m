% Lab 9: determinacy map. Dynare-style verdicts from the QZ solver vs the analytical condition
kappa = 0.1717; beta = 0.99;
cases = [0.9 0; 1.5 0; 0.9 2.5; 0.5 1; 1.2 -0.5; 1.5 0.125];
printf('%8s %8s %14s %10s\n','phi_pi','phi_x','solver','condition');
for r = 1:size(cases,1)
  [P,Q,info] = nk_model(cases(r,1), cases(r,2));
  cond = kappa*(cases(r,1)-1)+(1-beta)*cases(r,2) > 0;
  v = {'unique','no solution','','indeterminate'}; 
  printf('%8.2f %8.3f %14s %10d\n', cases(r,1), cases(r,2), v{(info==0)*1 + (info==3)*2 + (info==4)*4 + (info==0)*0}, cond);
end
% grid
agree = 0; tot = 0;
for pp = [0.5 0.9 1 1.1 1.5 2 3]
  for px = [0 0.125 0.5 1 2.5]
    [P,Q,info] = nk_model(pp, px); cond = kappa*(pp-1)+(1-beta)*px > 0;
    agree = agree + ((info==0) == cond); tot = tot + 1;
  end
end
printf('solver agrees with kappa*(phi_pi-1)+(1-beta)*phi_x>0 in %d of %d grid points\n', agree, tot);
