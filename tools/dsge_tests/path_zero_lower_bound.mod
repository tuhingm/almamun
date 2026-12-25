var pi x i r; varexo e; parameters beta kap sig phi; beta=0.99; kap=0.1; sig=1; phi=1.5;
model; pi=beta*pi(+1)+kap*x; x=x(+1)-(i-pi(+1)-r)/sig; i=max(0,0.01+phi*pi); r=0.01+e; end;
initval; i=0.01; r=0.01; end; steady; shocks; var e; periods 1:6; values -0.03; end; perfect_foresight_setup(periods=60); perfect_foresight_solver;
