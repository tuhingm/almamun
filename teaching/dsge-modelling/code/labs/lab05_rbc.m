% Lab 5: log-linear RBC model solved with solve_lre (QZ); compare with the Dynare numbers in the lecture
global A B C D
beta=0.99; alpha=0.33; delta=0.025; rho=0.95; phi=1;
rbar = 1/beta-1+delta; ky = alpha/rbar; iy = delta*ky; cy = 1-iy;
names = {'y','c','i','n','k','w','r','a'}; N = 8;
A = zeros(N); B = zeros(N); C = zeros(N); D = zeros(N,1);
% 1 Euler: c = E c' - beta*rbar*E r'
lre_add(1,2,0,1); lre_add(1,2,+1,-1); lre_add(1,7,+1,beta*rbar);
% 2 labour supply: phi*n = w - c
lre_add(2,4,0,phi); lre_add(2,6,0,-1); lre_add(2,2,0,1);
% 3 labour demand: w = y - n
lre_add(3,6,0,1); lre_add(3,1,0,-1); lre_add(3,4,0,1);
% 4 rental rate: r = y - k(-1)
lre_add(4,7,0,1); lre_add(4,1,0,-1); lre_add(4,5,-1,1);
% 5 production: y = a + alpha*k(-1) + (1-alpha)*n
lre_add(5,1,0,1); lre_add(5,8,0,-1); lre_add(5,5,-1,-alpha); lre_add(5,4,0,-(1-alpha));
% 6 capital accumulation: k = (1-delta) k(-1) + delta*i
lre_add(6,5,0,1); lre_add(6,5,-1,-(1-delta)); lre_add(6,3,0,-delta);
% 7 resource constraint: y = cy*c + iy*i
lre_add(7,1,0,1); lre_add(7,2,0,-cy); lre_add(7,3,0,-iy);
% 8 technology: a = rho*a(-1) + e
lre_add(8,8,0,1); lre_add(8,8,-1,-rho); D(8) = -1;
[P,Q,info] = solve_lre(A,B,C,D);
printf('info = %d (0 = unique stable solution)\n', info);
s = zeros(N,1); s = Q*0.01;       % impact response to a 1%% technology shock (hat variables, in 1/100)
printf('Impact response to a 1%% technology shock (%%):\n');
for j = [1 2 3 4 6 5], printf('  %-12s %+6.2f\n', names{j}, 100*s(j)); end
% impulse response path
H = 80; z = zeros(N,H); z(:,1) = s; for t = 2:H, z(:,t) = P*z(:,t-1); end
[pk,qk] = max(100*z(2,:)); printf('consumption peaks at %.2f%% in quarter %d\n', pk, qk);
[pk,qk] = max(100*z(5,:)); printf('capital peaks at %.2f%% in quarter %d\n', pk, qk);
