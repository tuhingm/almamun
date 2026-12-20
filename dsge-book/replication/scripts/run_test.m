for nm={'cx_float','nk3'}
  dynare([nm{1} '.mod'],'noclearall','nograph'); export_irf(nm{1});
end
