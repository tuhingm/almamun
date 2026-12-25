warning('off','all'); addpath /usr/lib/dynare/matlab
a=argv(); f=a{1}; tag=a{2}; o=a(3:end); 
dynare(f,'noclearall','nolog',o{:});
s=sqrt(diag(oo_.var)); lam=NaN; j=strmatch('lambda',M_.param_names,'exact'); if ~isempty(j), lam=M_.params(j); end
fid=fopen('res.json','w'); fprintf(fid,'%s',jsonencode(struct('tag',tag,'vars',{cellstr(var_list_)},'sd',s','ac',diag(oo_.autocorr{1})','cy',(oo_.var(1,:)'./(s(1)*s))','lam',lam))); fclose(fid);
