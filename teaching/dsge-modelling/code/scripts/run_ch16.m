global M_ oo_ options_
dynare gk_bank.mod noclearall nograph; export_irf('gk0'); export_mom('gk0', cellstr(M_.endo_names)); export_ss('gk0');
dynare gk_free.mod noclearall nograph; export_irf('free'); export_ss('free');
dynare gk_alt.mod noclearall nograph; export_irf('alt');
for kp=[10 30 100]
  vrun('gk_bank',sprintf('gkp%d',kp),{'kpsi = 0;',sprintf('kpsi = %g;',kp)});
end
% nonlinear perfect-foresight paths (small and 5% shock) for the baseline
pfrun('gk_bank','small',-0.01,100); pfrun('gk_bank','big',-0.05,100);
vrun('gk_bank','x',{'kpsi = 0;','kpsi = 0;'});  % unit test of vrun (no change)
% silent errors
vrun('gk_bank','s_noxi',{'Rk    = xi*(Z + (1-delta)*Q)/Q(-1);','Rk    = (Z + (1-delta)*Q)/Q(-1);'});
vrun('gk_bank','s_timing',{'N     = sigb*((Rk - Rd(-1))*phi(-1)*N(-1) + Rd(-1)*N(-1)) + omb*phi(-1)*N(-1);','N     = sigb*((Rk - Rd)*phi(-1)*N(-1) + Rd*N(-1)) + omb*phi(-1)*N(-1);'});
% loud breaks
brk('ch16_a','gk_bank',{'chi  = (1-alpha)*Ylss/(Css*(1/3)^phil);','chi_  = (1-alpha)*Ylss/(Css*(1/3)^phil);'});
brk('ch16_b','gk_bank',{'  Z = Zss; L = 1/3;','  L = 1/3;'});
brk('ch16_c','gk_bank',{'sigb  = 0.972;','sigb  = 0.999;'});
brk('ch16_d','gk_bank',{'kpsi = 0;','kpsi = -30;'});
brk('ch16_e','gk_bank',{'  phi   = eta/(lam - nu);','  phi   = eta/(nu - lam);'});
brk('ch16_f','gk_bank',{'lxi   = rho_xi*lxi(-1) + e_xi;','lxi   = rho_xi*lxi(-1) + e_xi'});
disp('CH16DONE');
