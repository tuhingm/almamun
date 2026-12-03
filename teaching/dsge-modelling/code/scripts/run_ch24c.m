global M_ oo_ options_
ibar=1/0.99-1;
% silent variants: print the duration and the troughs
S={'bound at the steady-state rate (i<0, i=0)',{'i = -ibar;','i = 0;','bind i < -ibar; relax i > -ibar;','bind i < 0; relax i > 0;'};
   'simul_periods=5',{'occbin_setup(simul_periods=40);','occbin_setup(simul_periods=5);'};
   'no relax expression',{'bind i < -ibar; relax i > -ibar;','bind i < -ibar;'};
   'bound slightly off (-ibar-0.001)',{'bind i < -ibar; relax i > -ibar;','bind i < -ibar-0.001; relax i > -ibar-0.001;'}};
cc=str2double(getenv('CASE')); 
for c=cc
  ok=0; row=nan(1,5); er=nan;
  try
    vrun('zlb',sprintf('sl%d',c),[{'values -0.02;','values -0.02;'},S{c,2}],0,0);
    s=oo_.occbin.simul; er=s.error_flag; if ~isfield(s,'piecewise'), error('no piecewise path; error_flag=%d',er); end; pw=s.piecewise;
    row=[sum(pw(:,3)<=min(pw(:,3))+1e-9) min(pw(:,1)) min(pw(:,2)) min(pw(:,3)) size(pw,1)]; ok=1;
  catch err
    printf('SILENT %d failed: %s\n',c,err.message);
  end
  fid=fopen(sprintf('ch24_silent_%d.csv',c),'w'); fprintf(fid,'"%s",%d,%g,%g,%.8g,%.8g,%.8g,%g\n',S{c,1},ok,er,row); fclose(fid);
end
if cc==1
brk('ch24_a','zlb',{'[name=''Taylor rule'', relax=''ZLB'']','[relax=''ZLB'']'});
brk('ch24_b','zlb',{'name ''ZLB''; bind i < -ibar;','name ''zlb''; bind i < -ibar;'});
brk('ch24_c','zlb',{'name ''ZLB''; bind i < -ibar; relax i > -ibar;','name ''ZLB''; bind i < -ibar relax i > -ibar;'});
end
disp('DONE24C');
