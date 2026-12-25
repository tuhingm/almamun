var c k; predetermined_variables k; varexo z; parameters alpha beta delta; alpha=0.36; beta=0.98; delta=0.025;
model; 1/c=beta/c(+1)*(alpha*1*k(+1)^(alpha-1)+1-delta); c+k(+1)=z*k^alpha+(1-delta)*k; end;
initval; z=1; k=12; c=1.5; end; steady; shocks; var z; periods 3; values 1.1; end; perfect_foresight_setup(periods=100); perfect_foresight_solver;
