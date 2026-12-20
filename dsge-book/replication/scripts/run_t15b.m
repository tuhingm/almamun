global M_ oo_ options_
for v=[0 0.5 0.9 1.0]
  brk(sprintf('t%d',round(10*v)),'fa_bgg',{'phi_pi = 1.5;',sprintf('phi_pi = %g;',v)});
end
