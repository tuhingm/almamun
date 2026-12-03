function vrun(base, tag, repl, noprint, verbose)
% write a variant of base.mod with text replacements (cell array {from,to,from,to,...}), run it, export IRFs under 'tag'
global M_ oo_ options_
persistent cnt
if isempty(cnt), cnt=0; end
cnt=cnt+1;
txt=fileread([base '.mod']);
for j=1:2:numel(repl)
  if isempty(strfind(txt,repl{j})), error(['vrun: text not found: ' repl{j}]); end
  txt=strrep(txt,repl{j},repl{j+1});
end
if nargin>3 && noprint, txt=regexprep(txt,'stoch_simul\(([^)]*)\)','stoch_simul($1, noprint)'); end
fn=sprintf('v_%s_%d',regexprep(tag,'[^A-Za-z0-9_]','_'),cnt);
% (unique name: Octave caches function files by timestamp)
if exist([base '_steadystate.m'],'file'), t2=fileread([base '_steadystate.m']); t2=strrep(t2,[base '_steadystate'],[fn '_steadystate']); fid=fopen([fn '_steadystate.m'],'w'); fputs(fid,t2); fclose(fid); end
fid=fopen([fn '.mod'],'w'); fputs(fid,txt); fclose(fid);
if nargin>4 && verbose, eval(['dynare ' fn ' noclearall nograph']); else evalc(['dynare ' fn ' noclearall nograph']); end
if nargin<=3 || ~noprint, end
if isfield(oo_,'irfs'), export_irf(tag); end
end
