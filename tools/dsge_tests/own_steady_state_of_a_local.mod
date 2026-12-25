var x y; varexo e; parameters r; r=0.5; model; # R=x^2+r; x=r*x(-1)+1+e; y=R/STEADY_STATE(R); end; initval; x=2; y=1; end; steady; shocks; var e; stderr 0.1; end; stoch_simul(order=1,irf=5);
