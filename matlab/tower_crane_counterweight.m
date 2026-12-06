function out=tower_crane_counterweight()
% Illustrative rear counterweight; edit these values for the actual crane.
p=continuum.counterweight_parameters();
out=continuum.simulate(p);
folder=fullfile(fileparts(fileparts(mfilename('fullpath'))),'report','counterweight');
if ~exist(folder,'dir'), mkdir(folder); end
save(fullfile(folder,'simulation.mat'),'out'); continuum.plot_results(out,folder);
T=table(out.t,out.topX,out.tipY,out.rearTipY,out.theta,out.constraint, ...
 'VariableNames',{'time_s','tower_top_x_m','jib_tip_y_m','rear_tip_y_m','chord_angle_rad','constraint_m'});
writetable(T,fullfile(folder,'history.csv'));
fprintf('Counterweight %.3f kg at %.3f m; constraint %.3e m\n', ...
 p.counterweightMass,p.counterjibLength,max(out.constraint));
end
