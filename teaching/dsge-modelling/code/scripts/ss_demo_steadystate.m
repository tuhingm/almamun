function [ys,params,check] = ss_demo_steadystate(ys,exo,M_,options_)
% signature required by Dynare 6.0: inputs (ys,exo,M_,options_), outputs (ys,params,check)
params = M_.params; ys = [0; 0]; check = 0;
end
