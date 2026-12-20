global M_ oo_ options_
fid=fopen('ch24_ss2.csv','w'); fprintf(fid,'guess,ok,pi,R,Y,Delta,N,maxresid\n'); fclose(fid);
for g=[1.0 0.995 0.99 0.98 1.01]
  ok=0; row=nan(1,6);
  try
    vrun('nkw_zlb',sprintf('ss2_%g',g),{'PIGUESS',sprintf('%g',g)},0,0);
    en=cellstr(M_.endo_names); ys=oo_.steady_state; ix=@(n) find(strcmp(en,n));
    row=[ys(ix('pi')) ys(ix('R')) ys(ix('Y')) ys(ix('Delta')) ys(ix('N'))];
    [res,jac]=feval([M_.fname '.static'],ys,zeros(1,M_.exo_nbr),M_.params); ok=1;
    row=[row max(abs(res))];
  catch err
    printf('GUESS %g failed: %s\n',g,err.message); row=[nan(1,5) nan];
  end
  fid=fopen('ch24_ss2.csv','a'); fprintf(fid,'%g,%d,%.12g,%.12g,%.12g,%.12g,%.12g,%.3g\n',g,ok,row); fclose(fid);
end
disp('DONE24B');
