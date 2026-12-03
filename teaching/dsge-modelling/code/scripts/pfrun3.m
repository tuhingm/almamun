function pfrun3(base, tag, shockname, per, val, T)
% perfect-foresight path with an ANTICIPATED one-period shock in period `per`
global M_ oo_ options_
persistent cnt
if isempty(cnt), cnt=0; end
cnt=cnt+1;
txt=fileread([base '.mod']);
txt=regexprep(txt,'shocks;.*?end;',sprintf('shocks;\nvar %s;\nperiods %d;\nvalues %g;\nend;',shockname,per,val));
txt=strrep(txt,'stoch_simul(order=1, irf=40, nograph);',sprintf('perfect_foresight_setup(periods=%d);\nperfect_foresight_solver;',T));
fn=sprintf('pf3_%s_%d',regexprep(tag,'[^A-Za-z0-9_]','_'),cnt);
fid=fopen([fn '.mod'],'w'); fputs(fid,txt); fclose(fid);
evalc(['dynare ' fn ' noclearall nograph']);
en=cellstr(M_.endo_names);
f=['pf_' tag '.csv']; fid=fopen(f,'w'); fprintf(fid,'%s\n',strjoin(en',',')); fclose(fid);
dlmwrite(f,oo_.endo_simul','-append','precision','%.12g');
end
