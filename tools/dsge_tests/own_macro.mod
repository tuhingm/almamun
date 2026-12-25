@#define habits = 1
@#define countries = ["H","F"]
var
@#for co in countries
  c_@{co} a_@{co}
@#endfor
;
varexo
@#for co in countries
  e_@{co}
@#endfor
;
parameters h rho;
h = 0.6; rho = 0.8;
model;
@#for co in countries
@#if habits
  c_@{co} = h*c_@{co}(-1)/(1+h) + c_@{co}(+1)/(1+h) - (1-h)/(1+h)*(c_@{co}+a_@{co});
@#else
  c_@{co} = c_@{co}(+1) - a_@{co};
@#endif
  a_@{co} = rho*a_@{co}(-1) + e_@{co};
@#endfor
end;
shocks;
@#for co in countries
var e_@{co}; stderr 0.01;
@#endfor
end;
steady; check;
stoch_simul(order=1,irf=12);
