function c=setup(p)
assert(all([p.H p.B p.L0 p.L1 p.muTower p.muJib p.EITower p.EIJib ...
 p.mT p.mP p.rhoA p.EA p.moveDuration p.hoistDuration p.forceDuration p.tEnd]>0), ...
 'Lengths, masses, axial/beam stiffnesses and durations must be positive.');
assert(p.EI>=0 && p.zeta>=0 && p.alpha>=0 && p.beta>=0);
assert(p.nOutput>=2 && p.nOutput==fix(p.nOutput));
assert(min([p.x0 p.x1])>0 && max([p.x0 p.x1])<p.B);
assert(p.nElem>=1 && p.nElem==fix(p.nElem));
% Older saved parameter structs remain usable as no-counterweight cases.
if ~isfield(p,'counterweightMass'), p.counterweightMass=0; end
if ~isfield(p,'counterjibLength'), p.counterjibLength=1.5; end
if ~isfield(p,'counterjibDensity'), p.counterjibDensity=0; end
if ~isfield(p,'nRear'), p.nRear=0; end
if ~isfield(p,'EICounterjib'), p.EICounterjib=3e4; end
assert(all(isfinite([p.counterweightMass p.counterjibLength p.counterjibDensity])) ...
 && p.counterweightMass>=0 && p.counterjibLength>0 && p.counterjibDensity>=0, ...
 'Rear masses must be nonnegative and counterjib length positive.');
assert(p.nRear>=0 && p.nRear<=16 && p.nRear==fix(p.nRear));
assert(isfinite(p.EICounterjib) && p.EICounterjib>=0);
if p.nRear>0
 assert(p.counterjibDensity>0 && p.EICounterjib>0, ...
  'A flexible rear arm needs positive line density and bending stiffness.');
end
c.counterjibLength=p.counterjibLength;
c.rearMass=p.counterweightMass+p.counterjibDensity*p.counterjibLength;
c.nt=p.nTower; c.nj=p.nJib; c.nr=p.nRear;
c.ns=c.nt+c.nj+c.nr+1;
c.it=1:c.nt; c.ij=c.nt+(1:c.nj);
c.ir=c.nt+c.nj+(1:c.nr); c.ix=c.ns;
c.ie=c.ns+(1:4*(p.nElem+1)); c.ip=c.ie(end)+(1:2); c.n=c.ip(end);
[c.top,c.slope]=continuum.modes(p.H,p.H,c.nt);
% Gauss integration of continuous beam energies (not beam finite elements).
nGauss=max(32,4*max([c.nt,c.nj,c.nr]));
j=(1:nGauss-1)'; b=j./sqrt(4*j.^2-1); [V,D]=eig(diag(b,1)+diag(b,-1));
[d,ix]=sort(diag(D)); w=V(1,ix).^2; u=(d+1)/2;
[Pt,~,Bt]=continuum.modes(p.H*u,p.H,c.nt);
[Pj,~,Bj]=continuum.modes(p.B*u,p.B,c.nj);
[Pr,~,Br]=continuum.modes(p.counterjibLength*u,p.counterjibLength,c.nr);
c.M=zeros(c.ns); c.K=c.M; c.Fg=zeros(c.ns,1);
c.M(c.it,c.it)=p.muTower*p.H*(Pt.'*(w.'.*Pt));
c.K(c.it,c.it)=p.EITower*p.H*(Bt.'*(w.'.*Bt));
c.K(c.ij,c.ij)=p.EIJib*p.B*(Bj.'*(w.'.*Bj));
c.K(c.ir,c.ir)=p.EICounterjib*p.counterjibLength*(Br.'*(w.'.*Br));
for k=1:numel(u)
 J=zeros(2,c.ns); J(1,c.it)=c.top;
 J(2,c.it)=p.B*u(k)*c.slope; J(2,c.ij)=Pj(k,:);
 c.M=c.M+p.muJib*p.B*w(k)*(J.'*J);
 c.Fg=c.Fg+p.muJib*p.B*w(k)*p.g*J(2,:).';
end
% Rear arm local coordinate s points left. Its vertical displacement is
% -s*slope*eta + Pr(s)*rho; the counterweight is a tip point mass.
Bc=p.counterjibLength; mc=p.counterweightMass; mu=p.counterjibDensity;
c.rearFirstMoment=mc*Bc+mu*Bc^2/2;
for k=1:numel(u)
 J=zeros(2,c.ns); J(1,c.it)=c.top;
 J(2,c.it)=-Bc*u(k)*c.slope; J(2,c.ir)=Pr(k,:);
 c.M=c.M+mu*Bc*w(k)*(J.'*J);
 c.Fg=c.Fg+mu*Bc*w(k)*p.g*J(2,:).';
end
[Ptip]=continuum.modes(Bc,Bc,c.nr);
J=zeros(2,c.ns); J(1,c.it)=c.top;
J(2,c.it)=-Bc*c.slope; J(2,c.ir)=Ptip;
c.M=c.M+mc*(J.'*J); c.Fg=c.Fg+mc*p.g*J(2,:).';
% Isolated-beam modal damping; jib inertial coupling remains in M.
c.C=zeros(c.ns);
for k=1:c.nt+c.nj+c.nr
 if k<=c.nt, mm=p.muTower*p.H*sum(w.'.*Pt(:,k).^2);
 elseif k<=c.nt+c.nj, mm=p.muJib*p.B*sum(w.'.*Pj(:,k-c.nt).^2);
 else
  r=k-c.nt-c.nj;
  mm=mu*Bc*sum(w.'.*Pr(:,r).^2)+mc*Ptip(r)^2;
 end
 c.C(k,k)=2*p.zeta*sqrt(mm*c.K(k,k));
end
end
