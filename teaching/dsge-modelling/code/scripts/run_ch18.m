global M_ oo_ options_
dynare fiscal.mod noclearall nograph; export_irf('f0'); export_ss('f0');
dynare fiscal_static.mod noclearall nograph; export_irf('fs');
vrun('fiscal','fdef',{'phiG = 1;','phiG = 0;'});
for lm=[0.1 0.2 0.3 0.5]
  vrun('fiscal',sprintf('fl%d',round(lm*100)),{'lam  = 0.0;',sprintf('lam  = %g;',lm)});
  vrun('fiscal',sprintf('fld%d',round(lm*100)),{'lam  = 0.0;',sprintf('lam  = %g;',lm),'phiG = 1;','phiG = 0;'});
end
pfrun2('fiscal','fsmall','e_g',0.01,100); pfrun2('fiscal','fbig','e_g',0.10,100);
vrun('fiscal','s_dtime',{'lam  = 0.0;','lam  = 0.3;','phiG = 1;','phiG = 0;','d = R(-1)*d(-1) + G - T;','d = R*d(-1) + G - T;'});
vrun('fiscal','s_taxd',{'lam  = 0.0;','lam  = 0.3;','phiG = 1;','phiG = 0;','tauT*d(-1);','tauT*d;'});
vrun('fiscal','s_gy',{'gy   = 0.20;','gy   = 0.90;'}); export_ss('s_gy');
vrun('fiscal','s_rt',{'R = rk(+1) + 1 - delta;','R = rk + 1 - delta;'});
brk('ch18_a','fiscal',{'chi*L^phi = w/cr;','chi_*L^phi = w/cr;'});
brk('ch18_b','fiscal',{'gy   = 0.20;','gy   = 0.90;'});
brk('ch18_c','fiscal',{'tauT = 0.05;','tauT = -0.05;'});
brk('ch18_d','fiscal',{'phiG = 1;','phiG = 0;','tauT = 0.05;','tauT = 0;'});
brk('ch18_e','fiscal',{'k = (1-delta)*k(-1) + i;','k = (1-delta)*k(-1) + i'});
brk('ch18_f','fiscal',{'R = rk(+1) + 1 - delta;','R = rk + 1 - delta;'});
brk('ch18_g','fiscal',{'ch = w*L - T;','ch = w*L;'});
disp('CH18DONE');
