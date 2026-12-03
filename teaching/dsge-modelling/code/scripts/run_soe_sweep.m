addpath('/usr/lib/dynare/matlab');
ax=0.1717/6; names={'sw0','sw1','sw2','sw3','sw4','swc','swp'}; R=[];
for j=1:numel(names)
  dynare([names{j} '.mod'],'noclearall','nograph');
  S=sqrt(diag(oo_.var))'; VD=oo_.variance_decomposition/100; tot=S.^2;
  for cols={1,2,[1 2]}
    c=tot'.*sum(VD(:,cols{1}),2);   % variance contributed by chosen shocks
    R=[R; j numel(cols{1}) c(1) c(2) 0.5*(c(1)+ax*c(2))];
  end
end
csvwrite('sweep12.csv',R);
dynare('soe_prim.mod','noclearall','nograph');
vl={'pi_h','x','y','s','e','i','c'};
for k={'e_a','e_ys'}
  M=zeros(40,7); for v=1:7, M(:,v)=oo_.irfs.([vl{v} '_' k{1}])'; end
  csvwrite(['irf12_prim_' k{1} '.csv'],M);
end
disp('SWDONE');
