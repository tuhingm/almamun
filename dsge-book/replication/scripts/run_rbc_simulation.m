addpath('/usr/lib/dynare/matlab');
dynare rbc_sim.mod noclearall nograph;
nm=cellstr(M_.endo_names); vl={'y','c','i','n','w','k'};
X=zeros(size(oo_.endo_simul,2),6);
for v=1:6, X(:,v)=oo_.endo_simul(strmatch(vl{v},nm,'exact'),:)'; end
csvwrite('sim_rbc.csv',X);
printf('SIMMEAN %.5f %.5f\n',mean(X(:,1)),log(1.00511));
