global M_ oo_ options_
dynare nkw.mod noclearall nograph;
disp(M_.endo_names'); disp(oo_.mean'); disp(sqrt(diag(oo_.var))');
