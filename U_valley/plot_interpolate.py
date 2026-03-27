#!/usr/bin/env python3

import numpy as np
import matplotlib.pyplot as plt
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["cmr10"],  # Use Computer Modern Roman (LaTeX-like)
    "axes.formatter.use_mathtext": True  # Use mathtext for correct minus signs
})
plt.rcParams['text.usetex'] = False
colours=['darkred','magenta','darkblue','cyan']
fig,ax=plt.subplots(1,1)
for i,bina in enumerate(['GaAs','InAs','GaSb','InSb']):
    file1=f'data_{bina}.csv'
    file2=f'data_int_{bina}.csv'

    data1=np.loadtxt(file1,delimiter=',',skiprows=1)
    data2=np.loadtxt(file2,delimiter=',',skiprows=1)
    mask = (data2[:, 0] >= -5) & (data2[:, 0] <= 5)
    filtered_data2 = data2[mask]

    #ax.scatter(data1[:,0],data1[:,1],c='darkred',label='DFT')
    ax.plot(filtered_data2[:,0],filtered_data2[:,1],c=colours[i],label=bina)

    ax.set_xlim(-5,5)
    ax.set_xticks(range(-5, 5+1))
    ax.set_yticks(range(-1, 7+1))

    #ax.set_ylim(6,6.5)
    ax.legend()
    ax.grid(True)

    #plt.axis('equal')
#fig.set_size_inches(3.3, 3.3 * (max(filtered_data2[:,1]) - min(filtered_data2[:,1])) / (max(filtered_data2[:,0]) - min(filtered_data2[:,0])))
fig.set_size_inches(3.3, 3.3 * 8 / 10)
ax.set_xlabel(r'Group III - N p (eV)')
ax.set_ylabel(r'Group V - N p (eV)')
#ax.set_aspect('equal')
fig.savefig(f'all.inter.pdf',format='pdf',bbox_inches='tight')
