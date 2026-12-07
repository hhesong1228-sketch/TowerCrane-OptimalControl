"""Export the six panels of the current simulation as separate Japanese figures."""
from pathlib import Path
import os, zipfile, hashlib, json
os.environ.setdefault('MPLCONFIGDIR','/private/tmp/crane-mpl')
import numpy as np
from scipy.io import loadmat
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'report/counterweight/simulation.mat'
OUT=ROOT/'report/counterweight/vector_figures/six_separate_ja';OUT.mkdir(parents=True,exist_ok=True)
o=loadmat(SRC,simplify_cells=True)['out'];t=o['t'];q=o['z'][:,:int(o['c']['n'])];ix=int(o['c']['ix'])-1
assert o['p']['L0']==30 and o['p']['L1']==10 and o['p']['hoistDuration']==30
csv=np.loadtxt(ROOT/'report/counterweight/vector_figures/constraint_components.csv',delimiter=',',skiprows=1)
assert np.allclose(csv[:,0],t)
err=csv[:,-3:]
font=FontProperties(fname='/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc')
plt.rcParams.update({'font.family':font.get_name(),'font.size':12,'svg.fonttype':'path','pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
blue='#176c92';red='#df674b';green='#42835a';paths=[]
def panel(name,title,ylabel,draw):
 fig,ax=plt.subplots(figsize=(9,5.1),layout='constrained')
 draw(ax)
 ax.axvspan(10,40,color='#7188a0',alpha=.08,zorder=-1)
 ax.set(xlim=(0,60),xlabel='解析時間 / s',ylabel=ylabel,title=title)
 ax.grid(alpha=.18);ax.legend(loc='best',fontsize=10)
 for ext in ('svg','pdf','png'):
  path=OUT/f'{name}.{ext}';fig.savefig(path,dpi=200,bbox_inches='tight');paths.append(path)
 plt.close(fig)
panel('01_structure','タワー・主ジブ・カウンタージブの変位','初期状態からの変位 / mm',lambda a:[a.plot(t,1000*(o[k]-o[k][0]),label=l,color=c,lw=1.8) for k,l,c in [('topX','タワー頂部 X',blue),('tipY','主ジブ先端 Y',red),('rearTipY','カウンタージブ先端 Y',green)]])
panel('02_payload_sway','吊荷の揺動角','弦の揺動角 / °',lambda a:a.plot(t,np.rad2deg(o['theta']),label='吊荷',color=red,lw=1.8))
def motion(a):
 a.plot(t,q[:,ix],label='トロリ位置 x',color=blue,lw=1.8)
 a.plot(t,o['L'],label='吊索長 L',color=red,lw=1.8)
panel('03_trolley_rope','トロリ位置と吊索長','位置・索長 / m',motion)
panel('04_tension','吊索の最小軸方向力','最小軸方向力 / kN',lambda a:a.plot(t,o['axialForceMin']/1000,label='吊索張力',color=blue,lw=1.8))
def reaction(a):
 a.plot(t,o['lambda'][:,0]/1000,label='水平成分',color=blue,lw=1.8)
 a.plot(t,o['lambda'][:,1]/1000,label='下向き成分',color=red,lw=1.8)
panel('05_connection_reaction','吊索上端の接続反力','接続反力 / kN',reaction)
def constraints(a):
 for j,(label,c,ls) in enumerate([('吊索上端',blue,'-'),('吊索下端',red,'--'),('トロリ軌道',green,':')]):a.plot(t,err[:,j],label=label,color=c,ls=ls,lw=1.5)
 a.ticklabel_format(axis='y',style='sci',scilimits=(-3,3))
panel('06_constraints','3か所の位置拘束残差','位置拘束残差（各位置の最大成分）/ m',constraints)
meta={'source':str(SRC.relative_to(ROOT)),'sha256':hashlib.sha256(SRC.read_bytes()).hexdigest(),'count':6,'format':['svg','pdf','png'],'shaded_interval_s':[10,40],'constraint_definition':'upper/lower infinity norm of X,Y; trolley absolute x-x_d'}
(OUT/'metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2));paths.append(OUT/'metadata.json')
with zipfile.ZipFile(OUT/'six_figures_ja.zip','w',zipfile.ZIP_DEFLATED) as z:
 for path in paths:z.write(path,path.name)
print(meta)
