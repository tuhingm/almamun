global M_ oo_ options_
r=zlb_case('t1',-0.02,1.5,0.125,0.85,40,'zlb_t1');
disp(r); disp(oo_.occbin.simul.regime_history);
disp(oo_.occbin.simul.piecewise(1:10,:)); disp(oo_.occbin.simul.linear(1:4,:));
