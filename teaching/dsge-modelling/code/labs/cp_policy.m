function [P,Q,info] = cp_policy(kind, phip, phix)
% CP_POLICY  cost-push model of Lecture 10 under four policies: 'taylor','strict','disc','commit'
% variables: pi x i u ; shock e_u (1 unit = 1 percentage point)
global A B C D
beta=0.99; kappa=0.25*(1-0.99*0.75)/0.75*2; ax=kappa/6; rho=0.5; if nargin < 2, phip=1.5; phix=0.125; end
N=4; A=zeros(N); B=zeros(N); C=zeros(N); D=zeros(N,1);
lre_add(1,1,0,1); lre_add(1,1,+1,-beta); lre_add(1,2,0,-kappa); lre_add(1,4,0,-1);   % Phillips curve
lre_add(2,2,0,1); lre_add(2,2,+1,-1); lre_add(2,3,0,1); lre_add(2,1,+1,-1);          % IS
switch kind
  case 'taylor', lre_add(3,3,0,1); lre_add(3,1,0,-phip); lre_add(3,2,0,-phix);
  case 'strict', lre_add(3,1,0,1);
  case 'disc',   lre_add(3,1,0,kappa); lre_add(3,2,0,ax);
  case 'commit', lre_add(3,1,0,kappa); lre_add(3,2,0,ax); lre_add(3,2,-1,-ax);
end
lre_add(4,4,0,1); lre_add(4,4,-1,-rho); D(4)=-1;
[P,Q,info] = solve_lre(A,B,C,D);
end
