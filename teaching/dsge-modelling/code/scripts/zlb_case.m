function r=zlb_case(tag,shock,pp,px,rho,per,csvname)
% run zlb.mod for one calibration; write piecewise and linear paths; return [duration of binding, minimum rate]
global M_ oo_ options_
repl={'values -0.02;',sprintf('values %.8g;',shock),'phi_pi = 1.5;',sprintf('phi_pi = %.8g;',pp),'phi_x  = 0.125;',sprintf('phi_x  = %.8g;',px),'rho_r  = 0.85;',sprintf('rho_r  = %.8g;',rho)};
if nargin>5 && ~isempty(per), repl=[repl,{'occbin_setup(simul_periods=40);',sprintf('occbin_setup(simul_periods=%d);',per)}]; end
vrun('zlb',tag,repl,0,0);
s=oo_.occbin.simul; en=cellstr(M_.endo_names);
if nargin>6 && ~isempty(csvname)
  pw=s.piecewise; li=s.linear;
  fid=fopen([csvname '.csv'],'w'); fprintf(fid,'%s\n',strjoin([cellfun(@(x)['pw_' x],en','UniformOutput',false), cellfun(@(x)['lin_' x],en','UniformOutput',false)],',')); fclose(fid);
  n=min(size(pw,1),size(li,1)); dlmwrite([csvname '.csv'],[pw(1:n,:) li(1:n,:)],'-append','precision','%.12g');
end
r=s.error_flag;
end
