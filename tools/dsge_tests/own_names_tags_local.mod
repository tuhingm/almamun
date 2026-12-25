var Y ${Y}$ (long_name='Output') C ${C}$ (long_name='Consumption')
    K ${K}$ (long_name='Capital') A ${A}$ (long_name='TFP');
varexo epsA ${\varepsilon_A}$ (long_name='TFP shock');
parameters ALPHA ${\alpha}$ (long_name='capital share') BETA DELTA RHO;
ALPHA=1/3;
BETA=0.985;
DELTA=0.02;
RHO=0.9;
model;
#R = ALPHA*A(+1)*K^(ALPHA-1)+1-DELTA;
[name='Euler equation']
1/C = BETA/C(+1)*R;
[name='Resource constraint']
C + K - (1-DELTA)*K(-1) = Y;
[name='Production']
Y = A*K(-1)^ALPHA;
[name='TFP']
log(A) = RHO*log(A(-1)) + epsA;
end;
steady_state_model;
A = 1;
K = ((1/BETA-1+DELTA)/ALPHA)^(1/(ALPHA-1));
Y = K^ALPHA;
C = Y-DELTA*K;
end;
shocks;
var epsA; stderr 0.007;
end;
resid;
steady;
check;
write_latex_dynamic_model;
stoch_simul(order=1,irf=30,nograph,periods=0) Y C K;
