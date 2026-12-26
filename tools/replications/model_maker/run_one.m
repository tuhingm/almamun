warning('off','all'); addpath /usr/lib/dynare/matlab
a=argv(); f=a{1}; o=a(2:end); r=struct('ok',0);
try
 dynare(f,'noclearall','nolog',o{:});
 r=struct('ok',1,'vars',{cellstr(M_.endo_names)},'order',oo_.dr.order_var','ys',oo_.dr.ys','ghx',oo_.dr.ghx,'ghu',oo_.dr.ghu,'nstatic',M_.nstatic,'nspred',M_.nspred,'exo',{cellstr(M_.exo_names)},'Sigma',M_.Sigma_e,'vl',{cellstr(var_list_)},'var',oo_.var);
catch e
 r.err=e.message;
end
fid=fopen([f '.json'],'w'); fprintf(fid,'%s',jsonencode(r)); fclose(fid);
