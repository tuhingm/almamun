% Lab 6: indivisible labour = a perfectly elastic labour supply, phi = 0
for phi = [1 0]
  [P,Q,info] = rbc_model(phi); s = 100*Q*0.01;
  printf('phi = %d: impact response to a 1%% technology shock (%%): output %.2f, consumption %.2f, investment %.2f, hours %.2f\n', phi, s(1), s(2), s(3), s(4));
end
