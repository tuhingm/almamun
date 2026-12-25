var x k z; predetermined_variables k; varexo e; parameters r; r=0.7;
model(linear); k(+1)=0.5*k+0.2*x-0.1*k(-1); x=0.3*x(+1)+0.2*k(+2)+z; z=r*z(-1)+e; end;
shocks; var e; stderr 1; end; steady; check; stoch_simul(order=1,irf=10);
