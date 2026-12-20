import numpy as np
beta=.99; lam=(1-.75)*(1-beta*.75)/.75; kap=2*lam; ibar=1/beta-1
def solve_H(shock,pp,px,rho,H,T=400):
    # unknowns z=[pi_1..pi_T, x_1..x_T]; i_t = -ibar (t<=H) or pp*pi_t+px*x_t
    n=T; A=np.zeros((2*n,2*n)); b=np.zeros(2*n)
    rn=shock*rho**np.arange(n)
    for t in range(n):
        # Phillips: pi_t - beta pi_{t+1} - kap x_t = 0
        A[t,t]=1; A[t,n+t]=-kap
        if t+1<n: A[t,t+1]=-beta
        # IS: x_t - x_{t+1} + i_t - pi_{t+1} - rn_t = 0
        r=n+t; A[r,n+t]=1
        if t+1<n: A[r,n+t+1]=-1; A[r,t+1]=-1
        if t<H: b[r]=-(-ibar)+rn[t]
        else: A[r,t]+=pp; A[r,n+t]+=px; b[r]=rn[t]
    z=np.linalg.solve(A,b); pi=z[:n]; x=z[n:]
    return pi,x
def path(shock,pp,px,rho,T=400):
    sols=[]
    for H in range(0,60):
        pi,x=solve_H(shock,pp,px,rho,H,T); irule=pp*pi+px*x
        ok=all(irule[:H]<=-ibar+1e-12) and all(irule[H:]>-ibar-1e-12)
        if ok: sols.append((H,pi,x,np.where(np.arange(T)<H,-ibar,irule)))
    return sols
if __name__=="__main__":
    import pandas as pd
    g=pd.read_csv('results/ch24_grid.csv'); out=[]
    for _,r in g.iterrows():
        s=path(r.shock,r.phipi,r.phix,r.rho)
        H,pi,x,i=s[0]
        out.append((len(s),H,pi.min(),x.min()))
        print(r.shock,r.phipi,r.phix,r.rho,"solutions:",len(s),"H",H,"dur(Occbin)",r.dur,"pi min diff",abs(pi.min()-r.pi_pw),"x min diff",abs(x.min()-r.x_pw))
