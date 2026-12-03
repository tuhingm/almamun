addpath('/usr/lib/dynare/matlab');
names={'fg_base','fg_disc'}; hs={'0','2','4','8','12','16'}; vl={'pi','x','i'};
for j=1:2
  dynare([names{j} '.mod'],'noclearall','nograph');
  for h=1:6
    M=zeros(40,3);
    for v=1:3, M(:,v)=oo_.irfs.([vl{v} '_e_' hs{h}])'; end
    csvwrite(sprintf('fg_%s_h%s.csv',names{j}(4:end),hs{h}),M);
  end
  printf('FGDONE %s\n',names{j});
end
