function brk(file, base, repl)
% run a deliberately broken variant; print the REAL message between markers (the log is parsed afterwards)
global M_ oo_ options_
printf('\nBRKSTART %s\n',file);
try
  vrun(base,'brk',repl,0,1); printf('(solved without error)\n');
catch err
  printf('ERRMSG: %s\n',err.message);
end
printf('BRKEND %s\n',file);
end
