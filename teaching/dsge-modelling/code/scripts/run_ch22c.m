global M_ oo_ options_
dynare bm.mod noclearall nograph;
vrun('bm','o3',{'order=2','order=3'});
en=cellstr(M_.endo_names); ez=zeros(61,1); options_.pruning=true;
for sz=[0.05 0.2 0.5]
  ex=zeros(61,1); ex(1)=sz;
  for z=[0 1]
    if z, e=ez; else, e=ex; end
    y=simult_(M_,options_,oo_.dr.ys,oo_.dr,e,3);
    f=sprintf('bm_s%d_o3_p1_z%d.csv',round(sz*100),z); fid=fopen(f,'w'); fprintf(fid,'%s\n',strjoin(en',',')); fclose(fid); dlmwrite(f,y','-append','precision','%.12g');
  end
end
disp('BMO3DONE');
