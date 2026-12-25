var x pi i u r; varexo eu er; parameters b k l h; b=0.99;k=0.1;l=0.25;h=0.4; model(linear); x=h/(1+h)*x(-1)+1/(1+h)*x(+1)-(1-h)/(1+h)*(i-pi(+1)-r); pi=0.3*pi(-1)+0.69*pi(+1)+k*x+u; u=0.5*u(-1)+eu; r=0.8*r(-1)+er; end;
shocks; var eu; stderr 0.2; var er; stderr 0.5; end; planner_objective pi^2+l*x^2+0.1*i^2; discretionary_policy(instruments=(i),irf=12,planner_discount=0.99) x pi i;
