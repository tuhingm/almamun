addpath('/usr/lib/dynare/matlab');
Hs=[1,2,4,8,12,16,20]; R=[]; mv=[1 0.85 0.7 0.5]; tags={'pa','pb85','pc','pd5'};
for k=1:4
  for H=Hs
    nm=sprintf('%s_%d',tags{k},H);
    dynare([nm '.mod'],'noclearall','nograph');
    nmn=cellstr(M_.endo_names);
    ip=strmatch('pi',nmn,'exact'); ix=strmatch('x',nmn,'exact'); ii=strmatch('i',nmn,'exact');
    S=oo_.endo_simul;
    R=[R; mv(k) H S(ix,1) S(ip,1) S(ii,1)];
    if (H==8 || H==16) && k==1, csvwrite(sprintf('pfpath_%d.csv',H),[S(ip,1:40)' S(ix,1:40)' S(ii,1:40)']); end
  end
end
csvwrite('pf_summary2.csv',R); disp('PFDONE');
