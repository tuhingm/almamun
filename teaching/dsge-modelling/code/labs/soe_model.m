function [P,Q,info,nm] = soe_model(regime, phip, phix)
% SOE_MODEL  small open economy of Lecture 12. regime: 'ditr', 'cpi' or 'peg'
% variables: pi_h p_h x y s e i pi q c a ys rs v rn ; shocks: technology, world output, policy
global A B C D
beta=0.99; phi=1; alpha=0.4; theta=0.75; rho_a=0.9; rho_ys=0.8; rho_v=0.5;
if nargin < 2, phip = 1.5; phix = 0.125; end
lambda=(1-theta)*(1-beta*theta)/theta; kappa=lambda*(1+phi);
nm = {'pi_h','p_h','x','y','s','e','i','pi','q','c','a','ys','rs','v','rn'};
ix = @(n) find(strcmp(nm,n)); N = 15;
A=zeros(N); B=zeros(N); C=zeros(N); D=zeros(N,3);
r=0; add = @(r,n,l,c) lre_add(r,ix(n),l,c);
r=1;  add(r,'pi_h',0,1); add(r,'pi_h',+1,-beta); add(r,'x',0,-kappa);                       % Phillips curve
r=2;  add(r,'x',0,1); add(r,'x',+1,-1); add(r,'i',0,1); add(r,'pi_h',+1,-1); add(r,'rn',0,-1); % IS
r=3;  add(r,'y',0,1); add(r,'x',0,-1); add(r,'a',0,-1);                                     % y = x + a
r=4;  add(r,'s',0,1); add(r,'y',0,-1); add(r,'ys',0,1);                                     % s = y - ys
r=5;  add(r,'pi_h',0,1); add(r,'p_h',0,-1); add(r,'p_h',-1,1);                              % pi_h = p_h - p_h(-1)
r=6;  add(r,'e',0,1); add(r,'s',0,-1); add(r,'p_h',0,-1);                                   % e = s + p_h
r=7;  add(r,'pi',0,1); add(r,'pi_h',0,-1); add(r,'s',0,-alpha); add(r,'s',-1,alpha);        % CPI inflation
r=8;  add(r,'q',0,1); add(r,'s',0,-(1-alpha));                                              % real exchange rate
r=9;  add(r,'c',0,1); add(r,'ys',0,-1); add(r,'q',0,-1);                                    % consumption
r=10; add(r,'rn',0,1); add(r,'a',0,(1-rho_a));                                              % natural rate
r=11; add(r,'rs',0,1); add(r,'ys',0,-(rho_ys-1));                                           % world natural rate
r=12; add(r,'a',0,1); add(r,'a',-1,-rho_a); D(r,1) = -1;
r=13; add(r,'ys',0,1); add(r,'ys',-1,-rho_ys); D(r,2) = -1;
r=14; add(r,'v',0,1); add(r,'v',-1,-rho_v); D(r,3) = -1;
r=15;
switch regime
  case 'ditr', add(r,'i',0,1); add(r,'pi_h',0,-phip); add(r,'x',0,-phix); add(r,'v',0,-1);
  case 'cpi',  add(r,'i',0,1); add(r,'pi',0,-phip);   add(r,'x',0,-phix); add(r,'v',0,-1);
  case 'peg',  add(r,'e',0,1);
end
[P,Q,info] = solve_lre(A,B,C,D);
end
