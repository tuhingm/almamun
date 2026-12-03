function [P,Q,info,names] = rbc_model(phi)
% RBC_MODEL  log-linear baseline RBC model (Lecture 5), phi = inverse Frisch elasticity
global A B C D
beta=0.99; alpha=0.33; delta=0.025; rho=0.95;
rbar = 1/beta-1+delta; ky = alpha/rbar; iy = delta*ky; cy = 1-iy;
names = {'y','c','i','n','k','w','r','a'}; N = 8;
A = zeros(N); B = zeros(N); C = zeros(N); D = zeros(N,1);
lre_add(1,2,0,1); lre_add(1,2,+1,-1); lre_add(1,7,+1,beta*rbar);
lre_add(2,4,0,phi); lre_add(2,6,0,-1); lre_add(2,2,0,1);
lre_add(3,6,0,1); lre_add(3,1,0,-1); lre_add(3,4,0,1);
lre_add(4,7,0,1); lre_add(4,1,0,-1); lre_add(4,5,-1,1);
lre_add(5,1,0,1); lre_add(5,8,0,-1); lre_add(5,5,-1,-alpha); lre_add(5,4,0,-(1-alpha));
lre_add(6,5,0,1); lre_add(6,5,-1,-(1-delta)); lre_add(6,3,0,-delta);
lre_add(7,1,0,1); lre_add(7,2,0,-cy); lre_add(7,3,0,-iy);
lre_add(8,8,0,1); lre_add(8,8,-1,-rho); D(8) = -1;
[P,Q,info] = solve_lre(A,B,C,D);
end
