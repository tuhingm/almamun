global M_ oo_ options_
printf('\nBRKSTART appD_ss\n');
try
  dynare ss_demo.mod noclearall nograph;
  printf('(solved without error)\n');
catch err
  printf('ERRMSG: %s\n', err.message);
end
printf('BRKEND appD_ss\n');
disp('DONED');
