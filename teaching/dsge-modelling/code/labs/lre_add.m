function lre_add(r, v, l, c)
% LRE_ADD  add coefficient c on variable index v at lag/lead l (-1, 0, +1) to row r
% of  A y(t-1) + B y(t) + C E y(t+1) + D e(t) = 0   (global matrices A B C D)
global A B C D
if l == -1, A(r, v) = A(r, v) + c; elseif l == 0, B(r, v) = B(r, v) + c; else, C(r, v) = C(r, v) + c; end
end
