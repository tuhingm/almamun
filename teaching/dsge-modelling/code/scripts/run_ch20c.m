global M_ oo_ options_
fid=fopen('grid2_tank.csv','w'); fprintf(fid,'lam,phipi,code\n');
for lm=[0.66 0.67 0.68]
  code=0;
  try
    vrun('tank','g2',{'lam   = 0.0;',sprintf('lam   = %g;',lm)});
  catch err
    if ~isempty(strfind(err.message,'indeterminacy')), code=1; else code=2; end
  end
  fprintf(fid,'%g,1.5,%d\n',lm,code);
end
fclose(fid);
