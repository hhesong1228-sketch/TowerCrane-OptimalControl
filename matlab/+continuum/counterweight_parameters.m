function p=counterweight_parameters()
% Illustrative flexible rear jib with a concentrated tip counterweight.
p=continuum.parameters();
p.counterjibLength=1.5;
p.counterjibDensity=8;
p.counterweightMass=50;
p.EICounterjib=3e4;
p.nRear=2;
end
