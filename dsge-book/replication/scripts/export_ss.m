function export_ss(tag)
global M_ oo_
en=cellstr(M_.endo_names); fid=fopen(['ss_' tag '.csv'],'w'); fprintf(fid,'name,value\n');
for v=1:numel(en), fprintf(fid,'%s,%.12g\n',en{v},oo_.steady_state(v)); end; fclose(fid);
end
