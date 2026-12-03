addpath('/usr/lib/dynare/matlab');
names={'cp_taylor','cp_strict','cp_disc','cp_commit'};
S=[];
for j=1:numel(names)
  dynare([names{j} '.mod'],'noclearall','nograph');
  S=[S; sqrt(diag(oo_.var))'];
end
csvwrite('sd_regimes.csv',S);
out=[];
for k=0:8
  dynare(sprintf('fr%d.mod',k),'noclearall','nograph');
  s=sqrt(diag(oo_.var))'; out=[out; s(1:2)];
end
csvwrite('frontier.csv',out);
disp('FRDONE');
