var x k; varexo e; parameters r; r=0.5; model; x=0.3*x(-2)+0.2*x(+2)+e+0.4*e(-1); k=0.8*k(-3)+x^2; end;
initval; x=0; k=0; end; steady; shocks; var e; periods 2; values 1; end; perfect_foresight_setup(periods=60); perfect_foresight_solver;
