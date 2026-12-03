global M_ oo_ options_
vrun('zlb','dbg1',{'i = -ibar;','i = 0;','bind i < -ibar; relax i > -ibar;','bind i < 0; relax i > 0;'},0,1);
s=oo_.occbin.simul; disp(fieldnames(s)); disp(s.error_flag);
