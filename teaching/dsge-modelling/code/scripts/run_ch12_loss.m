% Welfare loss by regime and rule strength (lecture 12, figure ch12_soe_loss and the loss table).
% Loss per period: 0.5*(var(pi_h) + (kappa/6)*var(x)), quantities in %, each shock on its own.
addpath('/usr/lib/dynare/matlab');
ax = 0.1717/6; regs = {'ditr','cpi','peg'}; R = [];
for r = 1:3
  base = fileread(['soe_' regs{r} '.mod']);
  phis = [1.5 3 5]; if r == 3, phis = 1.5; end
  for ph = phis
    L = zeros(1,2); shocks = {'e_a','e_ys'};
    for s = 1:2
      txt = regexprep(base, '(?m)^phi_pi\s*=\s*[^;]+;', sprintf('phi_pi = %g;', ph), 'once');
      for o = setdiff({'e_a','e_ys','e_v'}, shocks(s))
        txt = regexprep(txt, ['var ' o{1} ';\s*stderr [0-9.]+;'], ['var ' o{1} '; stderr 0;'], 'once');
      end
      nm = sprintf('sl_%s_%02d_%d', regs{r}, round(10*ph), s);
      fid = fopen([nm '.mod'], 'w'); fprintf(fid, '%s', txt); fclose(fid);
      dynare([nm '.mod'], 'noclearall', 'nograph', 'nolog');
      vl = cellfun(@strtrim, cellstr(char(oo_.var_list)), 'UniformOutput', false);
      v = diag(oo_.var); vp = v(strcmp(vl,'pi_h')); vx = v(strcmp(vl,'x'));
      L(s) = 0.5*(1e4*vp + ax*1e4*vx);
    end
    R = [R; r ph L sum(L)];
  end
end
csvwrite('loss12.csv', R);   % regime (1 DITR, 2 CPI, 3 peg), phi_pi, technology, Mainland, both
disp(R);
