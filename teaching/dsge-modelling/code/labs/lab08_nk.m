% Lab 8: impact responses of the three-equation model (technology 1%, monetary 25 bp)
[P,Q,info,nm,par] = nk_model(1.5, 0.125);
printf('kappa = %.4f, info = %d\n', par.kappa, info);
tech = Q(:,1)*0.01; mon = Q(:,2)*0.0025;     % shock sizes: 1%% technology, 0.25 (quarterly, in %% points /100) policy shock
printf('%-26s %14s %16s\n','Impact response','monetary shock','technology shock');
printf('%-26s %+13.2f%% %+15.2f%%\n','Output', 100*mon(4), 100*tech(4));
printf('%-26s %+13.2f%% %+15.2f%%\n','Output gap', 100*mon(2), 100*tech(2));
printf('%-26s %+13.2f%% %+15.2f%%\n','Hours', 100*mon(5), 100*tech(5));
printf('%-26s %+11.2f pp %+13.2f pp\n','Inflation (annualised)', 400*mon(1), 400*tech(1));
printf('%-26s %+11.2f pp %+13.2f pp\n','Nominal rate (annualised)', 400*mon(3), 400*tech(3));
% closed form for the policy shock: x = -(1-beta*rho_v)*Lam*v, pi = -kappa*Lam*v
beta=0.99; rv=0.5; k=par.kappa; Lam = 1/((1-beta*rv)*(1*(1-rv)+0.125)+k*(1.5-rv));
printf('closed form: gap = %.4f%%, pi = %.4f%% per quarter\n', -100*(1-beta*rv)*Lam*0.0025, -100*k*Lam*0.0025);
