global M_ oo_ options_
brk('ch22_a','gk_bank',{'stoch_simul(order=1, irf=40, nograph);','stoch_simul(order=4, irf=40, nograph);'});
brk('ch22_b','gk_bank',{'stoch_simul(order=1, irf=40, nograph);','stoch_simul(order=2 irf=40, nograph);'});
brk('ch22_c','gk_bank',{'stoch_simul(order=1, irf=40, nograph);','stoch_simul(order=2, irf=40, nograph, pruning, k_order_solver);'});
brk('ch22_d','gk_bank',{'stoch_simul(order=1, irf=40, nograph);','stoch_simul(order=2, irf=40, nograph);'});
brk('ch22_e','gk_bank',{'stderr 0.05;','stderr 2.5;','stoch_simul(order=1, irf=40, nograph);','stoch_simul(order=2, irf=40, nograph);'});
disp('CH22DDONE');
