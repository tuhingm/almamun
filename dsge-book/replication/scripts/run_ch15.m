% Chapter 15: financial accelerator, foreign-currency debt
global M_ oo_ options_
dynare fa_bgg.mod noclearall nograph; export_irf('bgg0');
export_mom('bgg0', cellstr(M_.endo_names));
for w=[0.5 1]
  vrun('fa_bgg',sprintf('bgg_w%d',round(10*w)),{'omega = 0;',sprintf('omega = %g;',w)});
end
% nesting test: chi = 0 versus the model without the accelerator
dynare fa_base.mod noclearall nograph; export_irf('base');
vrun('fa_bgg','bgg_chi0',{'chi   = 0.05;','chi   = 0;'});
% silent error: sign of the premium flipped
vrun('fa_bgg','sign',{'(ell-1)*(fp(-1)+rH(-1))','(ell-1)*(rH(-1)-fp(-1))'});
vrun('fa_bgg','valsign',{'omega = 0;','omega = 1;','(ell-1)*omega*(tot - etot(-1))','-(ell-1)*omega*(tot - etot(-1))'},0);
vrun('fa_bgg','chi0w1',{'chi   = 0.05;','chi   = 0;','omega = 0;','omega = 1;'});
% loud breaks: real messages (extracted from the log afterwards)
brk('ch15_a','fa_bgg',{'  tot = tot(-1) + e - e(-1) - pih;                                    // terms of trade',''});
brk('ch15_b','fa_bgg',{'rk(+1) = rH + fp;','rk(+1) = rH - fp;'});
brk('ch15_c','fa_bgg',{'  etot = tot(+1);','  etot = tot(+1)'});
brk('ch15_d','fa_bgg',{'  rk  = zeta*(mc + y - k(-1)) + (1-zeta)*q - q(-1);                   // ex-post return on capital','  rk  = zeta*(mc + y - k) + (1-zeta)*q - q(-1);'});
brk('ch15_e','fa_bgg',{'phi_pi = 1.5;','phi_pi = 0;'});
brk('ch15_f','fa_bgg',{'ell   = 2; ','ell_   = 2; '});
vrun('fa_bgg','timing',{'  rk  = zeta*(mc + y - k(-1)) + (1-zeta)*q - q(-1);                   // ex-post return on capital','  rk  = zeta*(mc + y - k) + (1-zeta)*q - q(-1);'});
% sweep over omega
ws=0:0.1:2; SW=zeros(numel(ws),13); names=cellstr(M_.endo_names);
for j=1:numel(ws)
  vrun('fa_bgg','sw',{'omega = 0;',sprintf('omega = %g;',ws(j))},1);
  row=ws(j);
  for sh={'e_a','e_xi','e_m'}
    for vv={'y','inv','n','e'}, row=[row oo_.irfs.([vv{1} '_' sh{1}])(1)]; end
  end
  SW(j,:)=row;
end
fid=fopen('sweep15.csv','w'); fprintf(fid,'omega,y_a,inv_a,n_a,e_a,y_xi,inv_xi,n_xi,e_xi,y_m,inv_m,n_m,e_m\n'); fclose(fid); dlmwrite('sweep15.csv',SW,'-append','precision','%.10g');
disp('CH15DONE');
