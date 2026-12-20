global M_ oo_ options_
brk('ch23_c','nkw',{'  u = rho_u*u(-1) + e_u;',''});
rr=[1.5 0.125; 5 0; 10 0];
repl0={'F1 = mcr*exp(u/lam)*Y/C + beta','F1 = mcr*Y/C + beta','pstar = Mbar*F1/F2;','pstar = Mbar*exp(u/lam)*F1/F2;'};
fid=fopen('ch23_wrong.csv','w'); fprintf(fid,'phipi,phix,ok,m_W,m_C,sd_lpi,sd_xg\n'); fclose(fid);
for k=1:3
  repl=[{'phipi = 1.5;',sprintf('phipi = %g;',rr(k,1)),'phix  = 0.125;',sprintf('phix  = %g;',rr(k,2))},repl0];
  vrun('nkw',sprintf('wr_%d',k),repl,0,0);
  m=oo_.mean(:)'; v=diag(oo_.var)';
  fid=fopen('ch23_wrong.csv','a'); fprintf(fid,'%g,%g,1,%.12g,%.12g,%.12g,%.12g\n',rr(k,1),rr(k,2),m(3),m(4),sqrt(v(1)),sqrt(v(2))); fclose(fid);
end
disp('DONE_F');
