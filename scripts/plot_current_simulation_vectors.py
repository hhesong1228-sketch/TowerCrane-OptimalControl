"""Export scientific vector figures for the current saved continuum simulation."""
from pathlib import Path
import os, json, hashlib, zipfile
os.environ.setdefault('MPLCONFIGDIR','/private/tmp/crane-mpl')
import numpy as np
from scipy.io import loadmat
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'report/counterweight/simulation.mat'
DEST=ROOT/'report/counterweight/vector_figures'; DEST.mkdir(exist_ok=True)
o=loadmat(SRC,simplify_cells=True)['out']; p=o['p']; c=o['c']; t=o['t']; q=o['z'][:,:int(c['n'])]
idx=lambda k: np.atleast_1d(c[k]).astype(int)-1
ie,ip=idx('ie'),idx('ip'); ix=int(c['ix'])-1
s=np.clip((t-p['moveStart'])/p['moveDuration'],0,1)
xd=p['x0']+(p['x1']-p['x0'])*(10*s**3-15*s**4+6*s**5)
# Same three position constraints as continuum.assemble; endpoint selector
# indices map the MATLAB ANCF coordinates [X,Y,X_s,Y_s] at each node.
upper=q[:,ie[:2]]-o['suspension']
lower=q[:,ie[-4:-2]]-q[:,ip]
trolley=q[:,ix]-xd
phi=np.column_stack((upper,lower,trolley))
err=np.column_stack((np.max(abs(upper),axis=1),np.max(abs(lower),axis=1),abs(trolley)))
# Different MATLAB/NumPy evaluation orders may differ by roundoff in x_d.
assert np.max(abs(np.max(err,axis=1)-o['constraint']))<5e-14
assert np.all(np.isfinite(phi)) and p['L0']==30 and p['L1']==10 and p['hoistDuration']==30
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'path','pdf.fonttype':42,'axes.formatter.use_mathtext':True})
colors=['#176c92','#d65a35','#42835a']
files=[]
def save(fig,name):
 for ext in ['svg','pdf','png']:
  path=DEST/f'{name}.{ext}'; fig.savefig(path,dpi=170,bbox_inches='tight'); files.append(path)
 plt.close(fig)
def style(ax,ylabel):
 ax.set(xlim=(0,60),xlabel='Time (s)',ylabel=ylabel); ax.grid(alpha=.2)
 ax.axvspan(10,40,color='#7188a0',alpha=.07)
 ax.ticklabel_format(axis='y',style='sci',scilimits=(-3,3))
titles=['(a) Upper endpoint / trolley','(b) Lower endpoint / payload','(c) Prescribed trolley trajectory']
fig,axes=plt.subplots(3,1,figsize=(10,8.5),layout='constrained')
for j,ax in enumerate(axes):
 if j<2:
  data=[upper,lower][j]
  ax.plot(t,data[:,0],color=colors[0],lw=1,label='X component')
  ax.plot(t,data[:,1],color=colors[1],lw=1,ls='--',label='Y component')
 else: ax.plot(t,trolley,color=colors[2],lw=1,label=r'$x-x_d$')
 ax.set_title(titles[j]+f'  |  max norm = {err[:,j].max():.3e} m',loc='left',fontsize=12)
 style(ax,'Signed residual (m)'); ax.legend(loc='upper right',fontsize=9)
fig.suptitle('Position constraint residuals: all three connections',fontsize=16)
save(fig,'constraints_three_locations')
for j in range(3):
 fig,ax=plt.subplots(figsize=(8,4.5),layout='constrained')
 if j<2:
  for k,label in enumerate(['X component','Y component']): ax.plot(t,[upper,lower][j][:,k],color=colors[k],ls=['-','--'][k],lw=1,label=label)
 else: ax.plot(t,trolley,color=colors[2],lw=1,label=r'$x-x_d$')
 style(ax,'Signed residual (m)'); ax.set_title(titles[j]+f'\nMax norm = {err[:,j].max():.3e} m'); ax.legend()
 save(fig,['constraint_upper','constraint_lower','constraint_trolley'][j])
fig,axs=plt.subplots(2,3,figsize=(15,8),layout='constrained'); a=axs.ravel()
for key,label,col in zip(['topX','tipY','rearTipY'],['Tower top X','Front jib tip Y','Rear jib tip Y'],colors):
 a[0].plot(t,1000*(o[key]-o[key][0]),label=label,color=col)
style(a[0],'Change from initial (mm)'); a[0].legend(fontsize=9); a[0].set_title('(a) Structural displacement increments')
a[1].plot(t,np.rad2deg(o['theta']),color=colors[1]); style(a[1],'Payload chord angle (deg)'); a[1].set_title('(b) Payload sway')
a[2].plot(t,q[:,ix],label='Trolley x',color=colors[0]); a[2].plot(t,o['L'],label='Rope L',color=colors[1]); style(a[2],'Position / length (m)'); a[2].legend(); a[2].set_title('(c) Prescribed motion')
a[3].plot(t,o['axialForceMin']/1000,color=colors[0]); style(a[3],'Minimum sampled tension (kN)'); a[3].set_title('(d) Cable axial force')
a[4].plot(t,o['lambda'][:,0]/1000,label='Horizontal',color=colors[0]); a[4].plot(t,o['lambda'][:,1]/1000,label='Downward',color=colors[1]); style(a[4],'Force on suspension (kN)'); a[4].legend(); a[4].set_title('(e) Upper connection reaction')
for j in range(3): a[5].plot(t,err[:,j],color=colors[j],lw=1,ls=['-','--',':'][j],label=['Upper','Lower','Trolley'][j])
style(a[5],'Infinity norm (m)'); a[5].legend(); a[5].set_title('(f) Three position constraints')
fig.suptitle('30 m to 10 m hoist in 30 s | Payload 1000 kg | Counterweight 12000 kg',fontsize=15)
save(fig,'simulation_results')
summary={'source':str(SRC.relative_to(ROOT)),'source_sha256':hashlib.sha256(SRC.read_bytes()).hexdigest(),'samples':len(t),'constraint_definition':'upper X/Y, lower X/Y, trolley x-x_d; per-location infinity norms','constraint_max_m':dict(zip(['upper','lower','trolley'],err.max(axis=0).tolist())),'component_max_abs_m':dict(zip(['upper_x','upper_y','lower_x','lower_y','trolley_x'],abs(phi).max(axis=0).tolist())),'max_abs_angle_deg':float(np.max(abs(np.rad2deg(o['theta'])))),'post_hoist_max_abs_angle_deg':float(np.max(abs(np.rad2deg(o['theta'][t>=40])))),'minimum_sampled_tension_N':float(o['axialForceMin'].min()),'maximum_of_sampled_minimum_tension_N':float(o['axialForceMin'].max()),'payload_vertical_rise_initial_to_final_m':float(q[0,ip[1]]-q[-1,ip[1]]),'max_abs_displacement_change_mm':{key:float(1000*max(abs(o[key]-o[key][0]))) for key in ['topX','tipY','rearTipY']},'max_velocity_constraint_m_s':float(max(o['velocityConstraint'])),'position_constraint_roundoff_crosscheck_m':float(np.max(abs(np.max(err,axis=1)-o['constraint'])))}
(DEST/'summary.json').write_text(json.dumps(summary,indent=2));files.append(DEST/'summary.json')
np.savetxt(DEST/'constraint_components.csv',np.column_stack((t,phi,err)),delimiter=',',header='time_s,upper_x_m,upper_y_m,lower_x_m,lower_y_m,trolley_m,upper_norm_m,lower_norm_m,trolley_norm_m',comments='');files.append(DEST/'constraint_components.csv')
with zipfile.ZipFile(DEST/'vector_figures.zip','w',zipfile.ZIP_DEFLATED) as z:
 for path in files:z.write(path,path.name)
print(json.dumps(summary,indent=2))
