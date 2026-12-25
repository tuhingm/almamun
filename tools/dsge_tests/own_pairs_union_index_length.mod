@#define A = ["H","F"]
@#define B = A + ["W"]
@#define last = B[length(B)]
@#if "W" in B && length(B) == 3
@#define ok = 1
@#endif
@#ifndef zz
@#define zz = 2^2 - 1
@#endif
var
@#for (a,b) in A*A
 q_@{a}_@{b}
@#endfor
 s_@{last};
varexo e_@{B[1]};
parameters r; r = 0.@{zz}@{ok};
model(linear);
@#for (a,b) in A*A
@#if a == b
 q_@{a}_@{b} = r*q_@{a}_@{b}(-1) + e_H;
@#elseif a == "H"
 q_@{a}_@{b} = r*q_@{a}_@{a};
@#else
 q_@{a}_@{b} = 0.5*q_H_H(-1);
@#endif
@#endfor
 s_W = q_H_F + q_F_H(-1);
end;
shocks; var e_H; stderr 1; end;
stoch_simul(order=1,irf=8);
