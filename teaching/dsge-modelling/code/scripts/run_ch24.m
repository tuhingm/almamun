global M_ oo_ options_
beta=0.99; kap=0.25*(1-0.99*0.75)/0.75*2/0.75*0.75; lam=(1-.75)*(1-beta*.75)/.75; kap=2*lam; ax=kap/6; ibar=1/beta-1;
fid=fopen('ch24_grid.csv','w'); fprintf(fid,'shock,phipi,phix,rho,err,dur,pi_pw,x_pw,i_pw,pi_lin,x_lin,i_lin,loss_pw,loss_lin\n'); fclose(fid);
cases=[];
for sh=[-0.002 -0.005 -0.01 -0.015 -0.02 -0.03], cases=[cases; sh 1.5 0.125 0.85]; end
for pp=[3 5 10], for sh=[-0.01 -0.02], cases=[cases; sh pp 0.125 0.85]; end, end
for rh=[0.7 0.9], cases=[cases; -0.01 1.5 0.125 rh]; end
cases=[cases; -0.02 1.5 0 0.85; -0.02 1.5 0.5 0.85];
for k=1:size(cases,1)
  c=cases(k,:); nm=''; if k==5, nm='zlb_base'; end
  try
    err=zlb_case(sprintf('g%d',k),c(1),c(2),c(3),c(4),80,nm);
    s=oo_.occbin.simul; pw=s.piecewise; li=s.linear; n=min(size(pw,1),size(li,1)); pw=pw(1:n,:); li=li(1:n,:);
    dur=sum(pw(:,3)<=-ibar+1e-9);
    t=(0:n-1)'; w=beta.^t;
    Lpw=0.5*sum(w.*(pw(:,1).^2+ax*pw(:,2).^2)); Lli=0.5*sum(w.*(li(:,1).^2+ax*li(:,2).^2));
    row=[c err dur min(pw(:,1)) min(pw(:,2)) min(pw(:,3)) min(li(:,1)) min(li(:,2)) min(li(:,3)) Lpw Lli];
  catch e
    printf('CASE %d failed: %s\n',k,e.message); row=[c nan(1,9)];
  end
  dlmwrite('ch24_grid.csv',row,'-append','precision','%.12g');
end
disp('DONE24');
