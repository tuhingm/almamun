global M_ oo_ options_
vrun('tank','s_pcw',{'lam   = 0.0;','lam   = 0.3;','(eps/psi)*(w - (eps-1)/eps)','(eps/psi)*(w - (eps-1)/eps)*(1-lam)'});
vrun('tank','s_euler',{'lam   = 0.0;','lam   = 0.3;','1/cs = beta*R/(cs(+1)*pi(+1));','1/c = beta*R/(c(+1)*pi(+1));'});
vrun('tank','s_taylor',{'lam   = 0.0;','lam   = 0.3;','R = Rss*pi^phipi*(Y/Lss)^phix*exp(em);','R = Rss*pi(-1)^phipi*(Y/Lss)^phix*exp(em);'});
vrun('tank','s_gap',{'lam   = 0.0;','lam   = 0.3;','phix = 0.125;','phix = 1.25;'});
disp('CH20BDONE');
