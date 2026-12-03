function export_irf(tag)
% write one CSV per shock with the IRFs of all variables (period 1 = impact)
global M_ oo_
en = cellstr(M_.endo_names); xn = cellstr(M_.exo_names);
for j=1:numel(xn)
  cols={}; M=[];
  for v=1:numel(en)
    f=[en{v} '_' xn{j}];
    if isfield(oo_.irfs,f), M=[M oo_.irfs.(f)(:)]; cols{end+1}=en{v}; end
  end
  fn=['irf_' tag '_' xn{j} '.csv'];
  fid=fopen(fn,'w'); fprintf(fid,'%s\n',strjoin(cols,',')); fclose(fid);
  dlmwrite(fn,M,'-append','precision','%.10g');
end
end
