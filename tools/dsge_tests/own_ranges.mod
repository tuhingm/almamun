@#define n = 3
@#define S = ["A","B","C"]
var
@#for i in 1:n
 x@{i}
@#endfor
;
varexo
@#for i in 1:n
 e@{i}
@#endfor
;
parameters r;
r=0.5;
model(linear);
@#for i in 1:n
 x@{i} = r*x@{i}(-1)
@#for j in 1:n when j != i
  + 0.1/@{j+i}*x@{j}(-1)
@#endfor
  + e@{i};
@#endfor
end;
shocks;
@#for i in 1:n
var e@{i}; stderr 0.@{i};
@#endfor
end;
stoch_simul(order=1,irf=8);
