var y pi i r q w; varexo e u; parameters b k s f; b=0.99;k=0.1;s=1;f=1.5;
model; y=y(+1)-(i-pi(+1)-r)/s+0.05*q; pi=b*pi(+1)+k*(y+0.3*w)+0.2*pi(-1); r=0.8*r(-1)+e;
[name='mp',relax='zlb'] i=0.5*i(-1)+0.5*(f*pi+0.1*y);
[name='mp',bind='zlb'] i=-0.01;
[name='w',relax='floor'] w=0.4*y+u;
[name='w',bind='floor'] w=-0.004;
q=0.7*q(-1)+0.1*y; end;
occbin_constraints; name 'zlb'; bind i<-0.01; relax 0.5*i+0.5*(f*pi+0.1*y)>-0.01; name 'floor'; bind w<-0.004; relax 0.4*y>-0.004; end;
steady; check; shocks(surprise); var e; periods 1 3; values -0.012 -0.004; end; occbin_setup; occbin_solver(simul_periods=40);
