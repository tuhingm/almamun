global M_ oo_ options_
% loud breaks
brk('ch23_a','nkw',{'stoch_simul(order=2, pruning,','stoch_simul(order=2, prunning,'});
brk('ch23_b','nkw',{'Delta = (1-theta)*pstar^(-epsl) + theta*pi^epsl*Delta(-1);','Delta = (1-theta)*pstar^(-epsl) + theta*pi^epsl*Delta(-1;'});
brk('ch23_c','nkw',{'  u = rho_u*u(-1) + e_u;\n',''});
% silent cases: write means for rules
rr=[1.5 0.125; 5 0; 10 0];
cases={'o1',{'stoch_simul(order=2, pruning,','stoch_simul(order=1,'}; 'unpr',{'stoch_simul(order=2, pruning,','stoch_simul(order=2,'}; 'nohours',{'W = log(C) - N^(1+phi)/(1+phi) + beta*W(+1);','W = log(C) + beta*W(+1);'}};
fid=fopen('ch23_silent.csv','w'); fprintf(fid,'case,phipi,phix,ok,m_W,m_C,sd_lpi,sd_xg\n'); fclose(fid);
for c=1:size(cases,1)
 for k=1:3
  repl=[{'phipi = 1.5;',sprintf('phipi = %g;',rr(k,1)),'phix  = 0.125;',sprintf('phix  = %g;',rr(k,2))},cases{c,2}];
  ok=0; row=nan(1,4);
  try
    vrun('nkw',sprintf('sil_%d_%d',c,k),repl,0,0);
    m=oo_.mean(:)'; v=diag(oo_.var)'; row=[m(3) m(4) sqrt(v(1)) sqrt(v(2))]; ok=1;
  catch err
    printf('SILENT %s %d failed: %s\n',cases{c,1},k,err.message);
  end
  fid=fopen('ch23_silent.csv','a'); fprintf(fid,'%s,%g,%g,%d,%.12g,%.12g,%.12g,%.12g\n',cases{c,1},rr(k,1),rr(k,2),ok,row); fclose(fid);
 end
end
disp('DONE_BRK');
