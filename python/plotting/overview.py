"""Plot nominal and enlarged grid outlines using the archived mesh coordinates."""
from pathlib import Path
import json, sys
import matplotlib.pyplot as plt
import numpy as np

root = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(root), str(root / 'python/preprocessing')]
from generate_domain import domain

fig, ax = plt.subplots(1, 2, figsize=(12, 5), layout='constrained')
for name, color in [('D10','#b14b20'), ('B10','#00675f')]:
    c = json.loads(next((root/'openfoam').glob('*/'+name+'/case.json')).read_text())
    x, y, _ = domain(*(c[k] for k in ('n','j','k','R','h')))
    for sign in [-1,1]:
        ax[0].plot(x[-1], y[-1]*sign,color=color,label=f"{name}   R/c = {c['R']}" if sign==1 else None)
        ax[0].plot(x[:,-1], y[:,-1]*sign,color=color)
        if name=='B10':
            ax[1].plot(x[::3].T, y[::3].T*sign,lw=.38,color=color)
            ax[1].plot(x[:,::3], y[:,::3]*sign,lw=.38,color=color)
            ax[1].fill_between(x[0,:145],0,y[0,:145]*sign,color='#153449')
ax[0].legend(frameon=False,loc='upper left',fontsize=9)
ax[0].scatter([0],[0],s=13,color='#153449')
ax[1].set(xlim=(-.16,1.32),ylim=(-.53,.53))
for a,t in zip(ax,['Outer boundaries at 10°','B10   •   every third grid line']):
    a.set(aspect='equal',xlabel='x / c',ylabel='y / c')
    a.set_title(t,loc='left',color='#153449',weight='bold')
    a.spines[['right','top']].set_visible(False)
plt.savefig('computational_domain.png',dpi=165)
