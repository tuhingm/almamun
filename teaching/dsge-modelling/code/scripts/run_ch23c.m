global M_ oo_ options_
rules=[1.5 0.125; 5 0; 10 0];
fid=fopen('ch23_sim.csv','w'); fprintf(fid,'phipi,phix,T,sim_meanW,sim_meanU_over_1mb,sim_sdlpi,sim_sdxg,sim_meanC,sim_meanN,sim_meanlpi\n'); fclose(fid);
for k=1:3
  vrun('nkw',sprintf('sim_%d',k),{'phipi = 1.5;',sprintf('phipi = %g;',rules(k,1)),'phix  = 0.125;',sprintf('phix  = %g;',rules(k,2))},0,0);
  options_.pruning=true; T=100000; rand('seed',123); randn('seed',123);
  e=0.01*randn(T,1);
  y=simult_(M_,options_,oo_.dr.ys,oo_.dr,e,2);
  en=cellstr(M_.endo_names); ix=@(n) find(strcmp(en,n));
  y=y(:,202:end);
  C=y(ix('C'),:); N=y(ix('N'),:); W=y(ix('W'),:);
  U=log(C)-N.^2/2;
  dlmwrite('ch23_sim.csv',[rules(k,:) T mean(W) mean(U)/(1-0.99) std(y(ix('lpi'),:)) std(y(ix('xg'),:)) mean(C) mean(N) mean(y(ix('lpi'),:))],'-append','precision','%.12g');
end
% steady state closed form check at tau=0
vrun('nkw','ss0',{'tau   = 1 - (epsl-1)/epsl;','tau   = 0;'},0,0);
en=cellstr(M_.endo_names); ys=oo_.dr.ys;
dlmwrite('ch23_ss0.csv',[ys(find(strcmp(en,'N'))) ys(find(strcmp(en,'C'))) ys(find(strcmp(en,'W')))],'precision','%.12g');
disp('DONE_SIM');
