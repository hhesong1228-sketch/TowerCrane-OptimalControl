function p=counterweight_parameters()
% Engineering-scale example in SI units, NOT an identified commercial crane.
% 58 m working radius reference: Liebherr 125 EC-B 6 product specification:
% https://www.liebherr.com/en-int/p/297236-8470744
% B approximates that radius as beam length. All other values below are
% modelling assumptions; H is tower height, not the rated hook height.
p=continuum.parameters();
p.H=40; p.B=58; p.counterjibLength=15;
p.L0=30; p.L1=10; p.x0=20; p.x1=35;
% Equivalent lattice-beam properties, requiring calibration for a real crane.
p.muTower=250; p.muJib=100; p.counterjibDensity=150;
p.EITower=1e10; p.EIJib=2e9; p.EICounterjib=2e9;
p.mT=500; p.mP=1000; p.counterweightMass=12000;
% Equivalent single load-bearing cable (no reeving model).
p.rhoA=1.5; p.EA=1.2e7; p.EI=1;
p.nRear=2;
% C2 profiles: peak trolley speed 0.9375 m/s, hoist speed 1.25 m/s.
p.moveStart=5; p.moveDuration=30;
p.hoistStart=10; p.hoistDuration=30;
p.tEnd=60; p.nOutput=1201;
end
