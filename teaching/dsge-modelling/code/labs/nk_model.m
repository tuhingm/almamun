function [P,Q,info,names,par] = nk_model(phi_pi, phi_x)
% NK_MODEL  log-linear three-equation model of Lecture 8, rule i = phi_pi*pi + phi_x*x + v
global A B C D
beta=0.99; sigma=1; phi=1; theta=0.75; rho_a=0.9; rho_v=0.5;
lambda=(1-theta)*(1-beta*theta)/theta; kappa=lambda*(sigma+phi); psi=(1+phi)/(sigma+phi);
par = struct('kappa',kappa,'beta',beta,'psi',psi);
names = {'pi','x','i','y','n','a','v','rn'}; N = 8;
A = zeros(N); B = zeros(N); C = zeros(N); D = zeros(N,2);
% 1 Phillips curve: pi = beta*E pi' + kappa*x
lre_add(1,1,0,1); lre_add(1,1,+1,-beta); lre_add(1,2,0,-kappa);
% 2 IS: x = E x' - (1/sigma)*(i - E pi' - rn)
lre_add(2,2,0,1); lre_add(2,2,+1,-1); lre_add(2,3,0,1/sigma); lre_add(2,1,+1,-1/sigma); lre_add(2,8,0,-1/sigma);
% 3 rule
lre_add(3,3,0,1); lre_add(3,1,0,-phi_pi); lre_add(3,2,0,-phi_x); lre_add(3,7,0,-1);
% 4 natural rate: rn = sigma*psi*(rho_a-1)*a
lre_add(4,8,0,1); lre_add(4,6,0,-sigma*psi*(rho_a-1));
% 5 output: y = x + psi*a
lre_add(5,4,0,1); lre_add(5,2,0,-1); lre_add(5,6,0,-psi);
% 6 hours: n = y - a
lre_add(6,5,0,1); lre_add(6,4,0,-1); lre_add(6,6,0,1);
% 7 technology
lre_add(7,6,0,1); lre_add(7,6,-1,-rho_a); D(7,1) = -1;
% 8 monetary shock
lre_add(8,7,0,1); lre_add(8,7,-1,-rho_v); D(8,2) = -1;
[P,Q,info] = solve_lre(A,B,C,D);
end
