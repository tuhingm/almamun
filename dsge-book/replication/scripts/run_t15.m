global M_ oo_ options_
V={{'sA',{'fp  = chi*(q + k - n);','fp  = chi*(n - q - k);'}},{'sB',{'(ell-1)*(fp(-1)+rH(-1))','(ell-1)*(rH(-1)-fp(-1))'}},{'sC',{'rk(+1) = rH + fp;','rk(+1) = rH - fp;'}},{'sD',{'(ell-1)*omega*(tot - etot(-1))','-(ell-1)*omega*(tot - etot(-1))'}}};
for j=1:numel(V)
  try, vrun('fa_bgg',V{j}{1},V{j}{2}); printf('%s OK\n',V{j}{1}); catch err, printf('%s FAIL: %s\n',V{j}{1},err.message); end
end
