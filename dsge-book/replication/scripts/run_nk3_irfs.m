addpath('/usr/lib/dynare/matlab');
dynare nk3.mod noclearall nograph;
vl={'pi','x','i','y','n'}; sh={'e_a','e_v'};
for s=1:2
  M=zeros(40,5);
  for v=1:5, M(:,v)=oo_.irfs.([vl{v} '_' sh{s}])'; end
  csvwrite(['nk3_irf_' sh{s} '.csv'],M);
end
csvwrite('nk3_vd.csv',oo_.variance_decomposition);
disp('NK3DONE');
