function [ys,params,check]=housing_steadystate(ys,exo,M_,options_)
% steady state of housing.mod: closed form except for (q,hb), found by fsolve; also sets the labour weights chis, chib so that hours are 1/3
check=0; params=M_.params;
for i=1:M_.param_nbr, eval([M_.param_names{i} ' = M_.params(' int2str(i) ');']); end
Rr=1/beta; Ls=1/3; Lb=1/3; Y=1/3; ws=muw*Y/Ls; wb=(1-muw)*Y/Lb;
f=@(x) ssres(x,m,jbar,beta,betab,Rr,ws*Ls,wb*Lb);
opt=optimset('TolFun',1e-14,'TolX',1e-14,'Display','off');
[x,~,info]=fsolve(f,[4;0.2],opt); if info<=0, check=1; end
q=x(1); hb=x(2); hs=1-hb; b=m*q*hb/Rr;
cs=ws*Ls+(Rr-1)*b; cb=wb*Lb-(Rr-1)*b; mu=(1/cb)*(1/Rr-betab);
chis=ws/(cs*Ls^phi); chib=wb/(cb*Lb^phi);
params(find(strcmp('chis',M_.param_names)))=chis; params(find(strcmp('chib',M_.param_names)))=chib;
for i=1:M_.endo_nbr
  n=M_.endo_names{i};
  switch n
    case 'cs', v=cs; case 'cb', v=cb; case 'Ls', v=Ls; case 'Lb', v=Lb; case 'Y', v=Y;
    case 'ws', v=ws; case 'wb', v=wb; case 'q', v=q; case 'hs', v=hs; case 'hb', v=hb;
    case 'b', v=b; case 'R', v=Rr; case 'mu', v=mu; case 'lA', v=0; case 'A', v=1;
    case 'ljv', v=0; case 'jt', v=jbar; otherwise, error(['unknown variable ' n]);
  end
  ys(i)=v;
end
end
function r=ssres(x,m,j,beta,betab,Rr,wsLs,wbLb)
q=x(1); hb=x(2); hs=1-hb; b=m*q*hb/Rr;
cs=wsLs+(Rr-1)*b; cb=wbLb-(Rr-1)*b; mu=(1/cb)*(1/Rr-betab);
r=[(1-beta)*q/cs-j/hs; q/cb-j/hb-betab*q/cb-mu*m*q];
end
