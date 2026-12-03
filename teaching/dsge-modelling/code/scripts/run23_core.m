function run23_core(tagprefix, taustr, pis, pxs, outf, sig)
if nargin<6, sig=0.01; end
% run nkw.mod for each rule at order 2 (pruned, theoretical moments) and order 1; write one CSV row per rule
global M_ oo_ options_
fid=fopen(outf,'w'); fprintf(fid,'phipi,phix,ok,m_lpi,m_xg,m_W,m_C,m_N,sd_lpi,sd_xg,sd_W,sd_C,sd_N,o1_sd_lpi,o1_sd_xg\n'); fclose(fid);
for k=1:numel(pis)
  pp=pis(k); px=pxs(k); row=nan(1,13); ok=0;
  try
    repl={'phipi = 1.5;',sprintf('phipi = %.6g;',pp),'phix  = 0.125;',sprintf('phix  = %.6g;',px)};
    repl=[repl,{'stderr 0.01;',sprintf('stderr %.6g;',sig)}];
    if ~isempty(taustr), repl=[repl,{'tau   = 1 - (epsl-1)/epsl;',taustr}]; end
    vrun('nkw',sprintf('%s_%d',tagprefix,k),repl,0,0);
    m=oo_.mean(:)'; sd=sqrt(diag(oo_.var))';
    repl1=[repl,{'stoch_simul(order=2, pruning, irf=0, nograph)','stoch_simul(order=1, irf=0, nograph)'}];
    vrun('nkw',sprintf('%s_o1_%d',tagprefix,k),repl1,0,0);
    s1=sqrt(diag(oo_.var))';
    row=[m sd s1(1:2)]; ok=1;
  catch err
    printf('CASE %d failed: %s\n',k,err.message);
  end
  dlmwrite(outf,[pp px ok row],'-append','precision','%.12g');
end
end
