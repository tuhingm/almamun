addpath('/usr/lib/dynare/matlab');
names={'tc_complete_co','tc_incomplete_co','tc_union_co','tc_complete_gen','tc_incomplete_gen','tc_union_gen','tc_inc_gen_psi0','tc_inc_gen_psi1'};
vl={'y','yf','c','cf','s','cd','q','pih','pif','i','ifr'}; sh={'e_a','e_af'};
for j=1:numel(names)
  try
    dynare([names{j} '.mod'],'noclearall','nograph');
    for k=1:2
      M=zeros(40,numel(vl)); for v=1:numel(vl), M(:,v)=oo_.irfs.([vl{v} '_' sh{k}])'; end
      csvwrite(['irf13_' names{j} '_' sh{k} '.csv'],M);
    end
    csvwrite(['var13_' names{j} '.csv'],oo_.var);
    printf('DONE %s\n',names{j});
  catch err
    printf('FAIL %s: %s\n',names{j},err.message);
  end
end
