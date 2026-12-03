global M_ oo_ options_
dynare bm.mod noclearall nograph;
en=cellstr(M_.endo_names); ez=zeros(61,1);
for sz=[0.05 0.2 0.5]
  ex=zeros(61,1); ex(1)=sz;
  for ord=[1 2]
    for pr=[0 1]
      if ord==1 && pr==1, continue; end
      options_.pruning=logical(pr);
      for z=[0 1]
        if z, e=ez; else, e=ex; end
        y=simult_(M_,options_,oo_.dr.ys,oo_.dr,e,ord);
        f=sprintf('bm_s%d_o%d_p%d_z%d.csv',round(sz*100),ord,pr,z); fid=fopen(f,'w'); fprintf(fid,'%s\n',strjoin(en',',')); fclose(fid); dlmwrite(f,y','-append','precision','%.12g');
      end
    end
  end
end
dlmwrite('bm_ys.csv',oo_.dr.ys,'precision','%.12g');
disp('BMDONE');
