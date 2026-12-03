global M_ oo_ options_
dynare climate.mod noclearall nograph; export_irf('c0'); export_ss('c0');
vrun('climate','cl',{'irf=40','irf=1200','rho_t = 0.98;','rho_t = 0.99995;'}); export_irf('cl');
vrun('climate','c1',{'irf=40','irf=400'});  export_irf('c1');
pfrun2('climate','csmall','e_t',0.0693147,300); pfrun2('climate','cbig','e_t',0.693147,300);
vrun('climate','s_notax',{'pe*(1+tau) = gam*Y/E;','pe*(1+taubar) = gam*Y/E;'});
vrun('climate','s_dtime',{'exp(-dam*(S(-1)-Sbar))','exp(-dam*(S-Sbar))'});
vrun('climate','s_etime',{'em = zeta*E;','em = zeta*E(-1);'});
vrun('climate','s_dam0',{'dam  = 0.01; ','dam  = 0.0; '});
vrun('climate','s_dam1',{'dam  = 0.01; ','dam  = 0.5; '});
brk('ch21_a','climate',{'gam = 0.04;','gam_ = 0.04;'});
brk('ch21_b','climate',{'rhoS = 0.99; ','rhoS = 1.0; '});
brk('ch21_c','climate',{'gam = 0.04;','gam = 0.9;'});
brk('ch21_d','climate',{'  K = (1-delta)*K(-1) + I; ','  K = (1-delta)*K(-1) + I'});
brk('ch21_e','climate',{'rhoS = 0.99; ','rhoS = 1.02; '});
brk('ch21_f','climate',{'taubar = 0.20; ','taubar = -2; '});
disp('CH21DONE');
