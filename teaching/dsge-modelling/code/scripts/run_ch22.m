global M_ oo_ options_
vrun('gk_bank','g2',{'stoch_simul(order=1, irf=40, nograph);','stoch_simul(order=2, irf=0, nograph, nomoments);'});
en=cellstr(M_.endo_names); ex=zeros(101,M_.exo_nbr); ex(1,1)=-0.05; ez=zeros(101,M_.exo_nbr);
wr=@(f,y) (dlmwrite(f,y','-append','precision','%.12g'));
hd=@(f) (fclose(fopen(f,'w')));
for pr=[0 1]
  options_.pruning=logical(pr);
  for z=[0 1]
    if z, e=ez; else, e=ex; end
    y=simult_(M_,options_,oo_.dr.ys,oo_.dr,e,2);
    f=sprintf('sim2_pr%d_z%d.csv',pr,z); fid=fopen(f,'w'); fprintf(fid,'%s\n',strjoin(en',',')); fclose(fid); wr(f,y);
  end
end
y=simult_(M_,options_,oo_.dr.ys,oo_.dr,ex,1);
f='sim1.csv'; fid=fopen(f,'w'); fprintf(fid,'%s\n',strjoin(en',',')); fclose(fid); wr(f,y);
dlmwrite('ys_g2.csv',oo_.dr.ys,'precision','%.12g');
vrun('gk_bank','g3',{'stoch_simul(order=1, irf=40, nograph);','stoch_simul(order=3, irf=0, nograph, nomoments);'});
options_.pruning=true;
for z=[0 1]
  if z, e=ez; else, e=ex; end
  y=simult_(M_,options_,oo_.dr.ys,oo_.dr,e,3);
  f=sprintf('sim3_pr1_z%d.csv',z); fid=fopen(f,'w'); fprintf(fid,'%s\n',strjoin(en',',')); fclose(fid); wr(f,y);
end
disp('CH22DONE');
