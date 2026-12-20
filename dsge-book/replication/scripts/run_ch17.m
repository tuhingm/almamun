global M_ oo_ options_
dynare housing.mod noclearall nograph; export_irf('h0'); export_mom('h0', cellstr(M_.endo_names)); export_ss('h0');
dynare housing_lin.mod noclearall nograph; export_irf('hl');
for mm=[0 0.3 0.8]
  vrun('housing',sprintf('hm%d',round(mm*100)),{'m    = 0.55;',sprintf('m    = %g;',mm)});
end
dynare housing_nd.mod noclearall nograph; export_irf('nd'); export_ss('nd');
pfrun2('housing','hsmall','e_j',-0.01,100); pfrun2('housing','hbig','e_j',-0.10,100);
% grid of beta_b for the "binds iff" claim: steady-state multiplier sign
fid=fopen('mu_grid.csv','w'); fprintf(fid,'betab,mu,b\n');
for bb=[0.90 0.95 0.97 0.985 0.989 0.99 0.991 0.995 1.0]
  vrun('housing','grid',{'betab = 0.97;',sprintf('betab = %g;',bb)},1);
  ssv=oo_.steady_state; en=cellstr(M_.endo_names);
  fprintf(fid,'%g,%.10g,%.10g\n',bb,ssv(strcmp(en,'mu')),ssv(strcmp(en,'b')));
end
fclose(fid);
% silent errors
vrun('housing','s_cur',{'b = m*q(+1)*hb/R;','b = m*q*hb/R;'});
vrun('housing','s_foc',{'betab*q(+1)/cb(+1) + mu*m*q(+1);','betab*q(+1)/cb(+1) + mu*m*q;'});
vrun('housing','s_bb1',{'betab = 0.97;','betab = 1.0;'});
% loud breaks
brk('ch17_a','housing',{'chib*Lb^phi = wb/cb;','chib_*Lb^phi = wb/cb;'});
brk('ch17_b','housing',{'hs + hb = 1;',''});
brk('ch17_c','housing',{'jbar = 0.15;','jbar = 0;'});
brk('ch17_d','housing',{'m    = 0.55;','m    = 3;'});
brk('ch17_f','housing',{'  lA = rho_a*lA(-1) + e_a;  A = exp(lA);','  lA = rho_a*lA(-1) + e_a  A = exp(lA);'});
brk('ch17_g','housing',{'cb + q*(hb-hb(-1)) + R(-1)*b(-1) = b + wb*Lb;','cb + q*(hb-hb(-1)) + R*b(-1) = b + wb*Lb;'});
disp('CH17DONE');
