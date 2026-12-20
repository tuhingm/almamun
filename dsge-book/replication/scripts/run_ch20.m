global M_ oo_ options_
dynare tank.mod noclearall nograph; export_irf('t0'); export_ss('t0');
dynare tank_lin.mod noclearall nograph; export_irf('tl');
vrun('tank','t30',{'lam   = 0.0;','lam   = 0.3;'});
vrun('tank','t50',{'lam   = 0.0;','lam   = 0.5;'});
% determinacy grid
lams=[0 0.1 0.2 0.3 0.4 0.5 0.6 0.7]; pis=[0.5 0.9 0.985 0.99 0.992 0.993 0.994 0.995 1.0 1.2 1.5 2 3 5];
fid=fopen('grid_tank.csv','w'); fprintf(fid,'lam,phipi,code\n');
for a=1:numel(lams)
  for b=1:numel(pis)
    code=0;
    try
      vrun('tank','grid',{'lam   = 0.0;',sprintf('lam   = %g;',lams(a)),'phipi = 1.5;',sprintf('phipi = %g;',pis(b))});
    catch err
      if ~isempty(strfind(err.message,'indeterminacy')), code=1; elseif ~isempty(strfind(err.message,'no stable')), code=2; else code=3; end
    end
    fprintf(fid,'%g,%g,%d\n',lams(a),pis(b),code);
  end
end
fclose(fid);
% forward guidance: anticipated cut in quarter 8 (nonlinear perfect foresight)
for lm=[0 0.2 0.4]
  vrun('tank','tmp',{'lam   = 0.0;',sprintf('lam   = %g;',lm)}); % create variant file
end
pfrun3('tank','fg0','e_m',8,-0.0025,150);
tx=fileread('tank.mod'); tx=strrep(tx,'lam   = 0.0;','lam   = 0.3;'); fid=fopen('tank_l30.mod','w'); fputs(fid,tx); fclose(fid);
pfrun3('tank_l30','fg30','e_m',8,-0.0025,150);
tx=fileread('tank.mod'); tx=strrep(tx,'lam   = 0.0;','lam   = 0.5;'); fid=fopen('tank_l50.mod','w'); fputs(fid,tx); fclose(fid);
pfrun3('tank_l50','fg50','e_m',8,-0.0025,150);
% silent / loud
vrun('tank','s_ch',{'ch = w*L;','ch = w*L*1;'}); 
vrun('tank','s_pcw',{'(eps/psi)*(w - (eps-1)/eps)','(eps/psi)*(w - (eps-1)/eps)*(1-lam)'},0,0);
vrun('tank','s_euler',{'1/cs = beta*R/(cs(+1)*pi(+1));','1/c = beta*R/(c(+1)*pi(+1));'});
brk('ch20_a','tank',{'beta = 0.99;  eps','beeta = 0.99;  eps'});
brk('ch20_b','tank',{'lam   = 0.0;','lam   = 0.3;','phipi = 1.5;','phipi = 0.5;'});
brk('ch20_c','tank',{'lam   = 0.0;','lam   = 0.3;','phipi = 1.5;','phipi = 5;'});
brk('ch20_d','tank',{'lam   = 0.0;','lam   = 1.0;'});
brk('ch20_e','tank',{'  Y = L; ','  Y = L'});
brk('ch20_f','tank',{'lam   = 0.0;','lam   = 0.6;'});
disp('CH20DONE');
