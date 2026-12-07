"""Draw a slide-ready vector schematic of moving ALE-ANCF mesh nodes."""
from pathlib import Path
import os
os.environ.setdefault('MPLCONFIGDIR','/private/tmp/crane-mpl')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Circle
from matplotlib.font_manager import FontProperties
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'presentation/figures'; OUT.mkdir(exist_ok=True)
font='/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc'
fp=FontProperties(fname=font)
plt.rcParams.update({'font.family':fp.get_name(),'svg.fonttype':'path','pdf.fonttype':42})
navy='#1d3474'; blue='#1b6e98'; orange='#df901e'; gray='#718096'; dark='#18283e'; pale='#eaf0f7'
fig,ax=plt.subplots(figsize=(13.33,5.2),dpi=160)
fig.patch.set_facecolor('white');ax.set_facecolor('white');ax.set_xlim(0,13.33);ax.set_ylim(0,5.2);ax.axis('off')
ax.text(.35,4.85,'巻上げに伴う ALE–ANCF 計算節点の移動',fontproperties=fp,fontsize=20,color=navy,weight='bold')
ax.plot([.35,12.95],[4.63,4.63],color=navy,lw=2)
def label(x,y,s,size=12,color=dark,ha='left',va='center'):
 ax.text(x,y,s,fontproperties=fp,fontsize=size,color=color,ha=ha,va=va)
def stage(cx, length, title, sub, Lsymbol):
 top=3.70; bottom=top-length
 ax.add_patch(Rectangle((cx-1.22,top+.27),2.44,.10,facecolor=navy,edgecolor='none'))
 ax.add_patch(Rectangle((cx-.22,top+.06),.44,.28,facecolor=navy,edgecolor='none'))
 # Hermite-like curved cable between 4 computational nodes; shape is schematic.
 yy=np.linspace(top,bottom,200); u=(top-yy)/length
 xx=cx+.06*np.sin(np.pi*u)+.02*np.sin(2*np.pi*u)
 ax.plot(xx,yy,color=orange,lw=3.4,solid_capstyle='round')
 for i in range(4):
  frac=i/3; y=bottom+frac*length
  x=cx+.06*np.sin(np.pi*(top-y)/length)+.02*np.sin(2*np.pi*(top-y)/length)
  ax.add_patch(Circle((x,y),.065,facecolor='white',edgecolor=blue,lw=2,zorder=4))
  ax.plot([x+.1,cx+.65],[y,y],color=gray,lw=.7,ls=':')
  label(cx+.73,y,rf'$s_{{{i}}}(t)$'+(' = 0' if i==3 else ''),10)
 ax.add_patch(Rectangle((cx-.22,bottom-.42),.44,.35,facecolor='#dc684c',edgecolor='none'))
 ax.add_patch(FancyArrowPatch((cx-.72,top),(cx-.72,bottom),arrowstyle='<->',mutation_scale=12,lw=1.5,color=blue))
 label(cx-1.1,(top+bottom)/2,Lsymbol,14,blue,ha='center')
 label(cx,4.26,title,15,navy,ha='center')
 # State is named beside the time above; keep the bottom clear for the note.
stage(3.18,2.55,r'$t=t_0$（巻上げ前）','',r'$L_0$')
stage(9.65,1.55,r'$t=t_1$（巻上げ後）','',r'$L_1$')
ax.add_patch(FancyArrowPatch((5.3,2.73),(7.65,2.73),arrowstyle='-|>',mutation_scale=25,lw=2.3,color=navy))
label(6.48,3.16,'巻上げ',16,navy,ha='center')
label(6.48,2.33,r'$L_1<L_0$',13,blue,ha='center')
# Distinguish mesh positions from fixed physical particles.
ax.add_patch(Rectangle((.35,.14),12.6,.42,facecolor=pale,edgecolor='none'))
label(.6,.35,'○：ALE–ANCF の計算節点    ｜    節点位置は索長 L(t) に応じて更新される',12,dark)
for ext in ('svg','pdf','png'):
 fig.savefig(OUT/f'ale_ancf_hoist_nodes_ja.{ext}',bbox_inches='tight',pad_inches=.10,dpi=200)
plt.close(fig)
