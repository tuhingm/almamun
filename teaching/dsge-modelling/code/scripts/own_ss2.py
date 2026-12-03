import numpy as np
from scipy.optimize import fsolve
beta,th,eps,phi,pp,px=.99,.75,6.0,1.0,1.5,0.125
M=eps/(eps-1); tau=1-1/M
def ss_given_pi(pi):
    ps=((1-th*pi**(eps-1))/(1-th))**(1/(1-eps))
    D=(1-th)*ps**(-eps)/(1-th*pi**eps)
    mcr=(ps/M)*(1-beta*th*pi**eps)/(1-beta*th*pi**(eps-1))
    N=(mcr*D/(1-tau))**(1/(1+phi)); Y=N/D
    return dict(pi=pi,pstar=ps,Delta=D,mcr=mcr,N=N,Y=Y,C=Y,F1=mcr/(1-beta*th*pi**eps),F2=1/(1-beta*th*pi**(eps-1)))
Yss=(1/((1-tau)*M))**(1/(1+phi))
def Rrule(s): return (1/beta)*s['pi']**pp*(s['Y']/Yss)**px
s1=ss_given_pi(1.0); s2=ss_given_pi(beta)
print("target:",{k:round(v,6) for k,v in s1.items()}, "rule R",Rrule(s1))
print("trap:",{k:round(v,6) for k,v in s2.items()}, "rule value",Rrule(s2))
# general: rate implied by Euler for any pi: R=pi/beta ; rule: max(1, (1/beta) pi^pp (Y/Yss)^px) -> solve both branches
f=lambda lp: ss_given_pi(np.exp(lp))['pi']/beta-max(1.0,Rrule(ss_given_pi(np.exp(lp))))
for g in (0.0,-0.01,-0.02,0.01,-0.05):
    sol,info,ier,msg=fsolve(f,g,full_output=True); print("guess",g,"-> log pi",sol[0],"ier",ier,"resid",f(sol[0]))
