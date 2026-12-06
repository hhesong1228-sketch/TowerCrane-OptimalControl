function test_counterweight()
% Rear cantilever point load, distributed load, inertia and coupled balance.
p=continuum.parameters(); p.nTower=4; p.nJib=4; p.nRear=16;
p.counterweightMass=50; p.counterjibLength=1.5;
p.counterjibDensity=8; p.EICounterjib=3e4;
c=continuum.setup(p);
% Independent Euler-Bernoulli cantilever tip-deflection formula.
qRear=c.K(c.ir,c.ir)\c.Fg(c.ir);
exact=p.g*(p.counterweightMass*p.counterjibLength^3/3 ...
 +p.counterjibDensity*p.counterjibLength^4/8)/p.EICounterjib;
[Ptip]=continuum.modes(p.counterjibLength,p.counterjibLength,c.nr);
assert(abs(Ptip*qRear/exact-1)<0.02,'Rear tip deflection against analytic beam');
% With zero rear modal motion, the old rigid-arm mass and moment are recovered.
pr=p; pr.nRear=0; cr=continuum.setup(pr);
v=linspace(-.2,.3,c.nt+c.nj+1).';
vfull=zeros(c.ns,1); vfull([c.it,c.ij,c.ix])=v;
expectedT=.5*(p.counterweightMass+p.counterjibDensity*p.counterjibLength) ...
 *(c.top*vfull(c.it))^2 ...
 +.5*(p.counterweightMass*p.counterjibLength^2 ...
 +p.counterjibDensity*p.counterjibLength^3/3)*(c.slope*vfull(c.it))^2;
base=p; base.counterweightMass=0; base.counterjibDensity=0; base.nRear=0;
c0=continuum.setup(base);
assert(abs(.5*v.'*(cr.M-c0.M)*v-expectedT)<1e-10,'Rigid motion inertia');
assert(norm(c.M(c.it,c.ir),'fro')>0,'Tower/rear inertial coupling');
assert(norm(c.Fg(c.it)-c0.Fg(c.it)+p.g*c.rearFirstMoment*c.slope.',inf)<1e-10, ...
 'Opposing rear gravity moment');
% Full cable/structure equilibrium and fixed-domain energy conservation.
p.nTower=2; p.nJib=2; p.nRear=2; p.theta0=0;
p.x1=p.x0; p.L1=p.L0;
c=continuum.setup(p); z=continuum.initial_state(p,c);
[M,~,G,phi]=continuum.assemble(0,z(1:c.n),z(c.n+1:end),p,c);
assert(min(eig(M))>0 && norm(M-M.','fro')<1e-10);
assert(rank(G)==5 && norm(phi,inf)<1e-12);
assert(norm(continuum.rhs(0,z,p,c),inf)<1e-6,'Loaded static equilibrium');
p.theta0=.035; p.zeta=0; p.tEnd=1; p.nOutput=101;
p.relTol=1e-9; p.absTol=1e-11; p.maxStep=.01;
a=continuum.simulate(p); drift=max(abs(a.energy-a.energy(1)));
assert(drift<2e-5 && max(a.constraint)<1e-7,'Conservative dynamics');
fprintf('PASS rear beam analytic deflection, coupling, equilibrium, energy drift %.3e J\n',drift);
end
