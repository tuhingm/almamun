function y_ = mysim(M_, options_, y0, dr, ex_, order)
% Order-1/2 simulation from Dynare's decision rules (replacement for simult_), same output layout:
% y_(:,1) = y0, the shock in row t of ex_ hits column t+1. Pruning as in Kim et al. (2008) when options_.pruning.
iter = size(ex_,1); n = M_.endo_nbr;
y_ = zeros(n, iter+1); y_(:,1) = y0;
ov = dr.order_var; ns = M_.nstatic; np = M_.nspred;
ist = ns + (1:np);                      % state rows in DR order
ys = dr.ys(ov);
x1 = y0(ov(ist)) - ys(ist); x2 = zeros(np,1);
yprev = y0(ov) - ys;
for t = 1:iter
  u = ex_(t,:)';
  if order == 1
    d = dr.ghx*(yprev(ist)) + dr.ghu*u;
  elseif ~options_.pruning
    xs = yprev(ist);
    d = dr.ghx*xs + dr.ghu*u + 0.5*dr.ghxx*kron(xs,xs) + dr.ghxu*kron(xs,u) + 0.5*dr.ghuu*kron(u,u) + 0.5*dr.ghs2;
  else
    d1 = dr.ghx*x1 + dr.ghu*u;
    d2 = dr.ghx*x2 + 0.5*dr.ghxx*kron(x1,x1) + dr.ghxu*kron(x1,u) + 0.5*dr.ghuu*kron(u,u) + 0.5*dr.ghs2;
    d = d1 + d2; x1 = d1(ist); x2 = d2(ist);
  end
  yprev = d;
  y_(ov, t+1) = ys + d;
end
end
