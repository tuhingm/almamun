% Lab 2: Blanchard-Kahn count for the three-equation model with i = phi_pi*pi
beta = 0.99; kappa = 0.1717;
for phi = [0.9 1.5]
  M = [1/beta, -kappa/beta; phi-1/beta, 1+kappa/beta];   % [E pi'; E x'] = M [pi; x]
  ev = sort(abs(eig(M)));
  printf('phi_pi = %.1f: |eigenvalues| = %.3f, %.3f -> %d of 2 outside the unit circle\n', phi, ev(1), ev(2), sum(ev>1));
end
