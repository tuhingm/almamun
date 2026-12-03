function pfrun(base, tag, val, T)
% nonlinear perfect-foresight path after a one-period shock e_xi = val in period 1 (saved to pf_<tag>.csv, column 1 = initial period)
global M_ oo_ options_
persistent cnt
if isempty(cnt), cnt=0; end
cnt=cnt+1;
txt=fileread([base '.mod']);
txt=regexprep(txt,'shocks;.*?end;',sprintf('shocks;\nvar e_xi;\nperiods 1;\nvalues %g;\nend;',val));
txt=strrep(txt,'stoch_simul(order=1, irf=40, nograph);',sprintf('perfect_foresight_setup(periods=%d);\nperfect_foresight_solver;',T));
fn=sprintf('pf_%s_%d',regexprep(tag,'[^A-Za-z0-9_]','_'),cnt);
fid=fopen([fn '.mod'],'w'); fputs(fid,txt); fclose(fid);
evalc(['dynare ' fn ' noclearall nograph']);
en=cellstr(M_.endo_names); 
f=['pf_' tag '.csv']; fid=fopen(f,'w'); fprintf(fid,'%s\n',strjoin(en',',')); fclose(fid);
dlmwrite(f,oo_.endo_simul','-append','precision','%.12g');
end
