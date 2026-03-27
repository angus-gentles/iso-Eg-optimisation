#!/usr/bin/env python3


import numpy as np
from .get_eigs_xml import *
import argparse
import matplotlib.pyplot as plt
import matplotlib
from .xml_analyser import xml_file,k_sorted

from scipy.optimize import curve_fit

def bowing_curve(y, A, B, c):
    return A * y + B * (1 - y) + c * y * (1 - y)

def vegard_curve(x,A,B):
    return A*x+B*(1-x)

class TernaryData :
    def __init__(self,name:str,xdata:np.array,ydata:np.array,Egdata:np.array,adata:np.array):
        self.name=name
        self.x=xdata
        self.y=ydata
        self.Eg=Egdata
        self.a=adata
        if self.x[0]==self.x[1]:
            self.main=self.y
        else:
            self.main=self.x
        self.bowing()
    def bowing(self):
        self.Eg_params, _ = curve_fit(bowing_curve, self.main, self.Eg)
        self.a_params,_ = curve_fit(bowing_curve, self.main, self.a)
        self.a_vegard, _ = curve_fit(vegard_curve, self.main, self.a)
        

long_kpath=[[0.5,0.5,0.5],[0.,0.,0.],[0.,1,0.],[0.25,1,0.25],[0.5,1.,0.],[0.75,0.75,0.]]
long_kper=[90,100,40,40,40,1]

def k_sorted(k,specials):
    k=k.astype(float)
    k_special=k[specials].astype(float)
    k_special1=k_special-np.roll(k_special,1,axis=0)
    k_special1[0]*=0
    k_special_norm=np.linalg.norm(k_special1,axis=1)
    k_special_norm=np.cumsum(k_special_norm)
    l=0
    plot_k=[]
    for i in range(len(k)):
        k_here=np.linalg.norm(k[i]-k_special[l])+k_special_norm[l]
        plot_k.append(k_here)
        if k_here>=k_special_norm[l+1]:
            l+=1
    return plot_k,k_special_norm

def plot_complex_line(k,eigs,title,filename,specials,ticks=[],k2=None,k2_special=None,eigs2=None,ylim=(-4,7),k3=[],eigs3=[]):
    plot_k,k_special_norm=k_sorted(k,specials)
    eigs1=eigs.transpose()
    for eig in eigs1:
        plt.plot(plot_k,eig,color='k')
        
    if np.any(k2)!=None and np.any(eigs2)!=None:
        if np.any(k2_special)==None: raise Exception('need special points on k2 as well as k1')
        k2_plot,_=k_sorted(k2,k2_special)
        eigs3=eigs2.transpose()
        for eig in eigs3:
            plt.scatter(k2_plot,eig,color='r',s=4)
    if len(k3)!=0:
        for i in range(len(k3)):
            if i==0:
                plt.scatter(k3[i],eigs3[i],s=4,color='r')
            else:
                plt.scatter(k3[i],eigs3[i],s=4,color='r')
    if len(ticks)!=0:
        plt.xticks(ticks= k_special_norm,labels=ticks)
        for j in range(len(k_special_norm)):
            if j!=0 and j!=len(k):
                plt.axvline(k_special_norm[j], linewidth=0.75, color='k', alpha=0.5)
    plt.axhline(y=0.0,linewidth=0.5,color='k',linestyle='--')
    plt.title(title)
    plt.ylabel('$E-E_f$ (eV)')
    plt.ylim(ylim)
    plt.xlim(np.min(plot_k),np.max(plot_k))
    plt.savefig(filename, format='png',dpi=300)
    plt.show()
    plt.close()

def energy_delta(hse_file,band_file,binary):
    bandgaps={'InAs':0.417,'GaAs':1.519,'GaSb':0.812}
    hse_paths,cbmi1=eigs_xml_LGX(hse_file)
    pbe_paths,cbmi2=eigs_xml_LGX(band_file)
    eigs1=pbe_paths[:,3:]
    eigs1[:,cbmi1:]-=eigs1[:,cbmi1].min()
    eigs2=hse_paths[:,3:]
    eigs2[:,cbmi2:]-=eigs2[:,cbmi2].min()
    differences=eigs2-eigs1
    for_calc=differences[:,cbmi1-2:cbmi1+1]
    return np.sqrt(np.sum(np.square(for_calc))/np.prod(for_calc.shape))

def ax_complex_line(ax:matplotlib.axes.Axes,k,eigs,title,specials,ticks=[],k2=None,k2_special=None,eigs2=None,ylim=(-4,7),k3=[],eigs3=[]):
    plot_k,k_special_norm=k_sorted(k,specials)
    eigs1=eigs.transpose()
    for eig in eigs1:
        ax.plot(plot_k,eig,color='k')
        
    if np.any(k2)!=None and np.any(eigs2)!=None:
        if np.any(k2_special)==None: raise Exception('need special points on k2 as well as k1')
        k2_plot,_=k_sorted(k2,k2_special)
        eigs3=eigs2.transpose()
        for eig in eigs3:
            ax.scatter(k2_plot,eig,color='r',s=4)
    if len(k3)!=0:
        for i in range(len(k3)):
            if i==0:
                ax.scatter(k3[i],eigs3[i],s=4,color='r')
            else:
                ax.scatter(k3[i],eigs3[i],s=4,color='r')
    if len(ticks)!=0:
        ax.set_xticks(ticks= k_special_norm,labels=ticks)
        for j in range(len(k_special_norm)):
            if j!=0 and j!=len(k):
                ax.axvline(k_special_norm[j], linewidth=0.75, color='k', alpha=0.5)
    ax.axhline(y=0.0,linewidth=0.5,color='k',linestyle='--')
    ax.set_title(title)
    ax.set_ylabel('$E-E_f$ (eV)')
    ax.set_ylim(ylim)
    ax.set_xlim(np.min(plot_k),np.max(plot_k))
    #plt.savefig(filename, format='png',dpi=300)
    #plt.show()
    #plt.close()
    return ax

def make_from_axis(ax,hse_filename,bands_filename,binary):
    short_kper=[6,6,1]
    long_kpath=[[0.5,0.5,0.5],[0.,0.,0.],[0.,1,0.],[0.25,1,0.25],[0.5,1.,0.],[0.75,0.75,0.]]
    long_kper=[90,100,40,40,40,1]
    bandgaps={'InAs':0.417,'GaAs':1.519,'GaSb':0.812,'InSb':0.235}
    band_file=xml_file(bands_filename)
    hse_paths,cbmi=eigs_xml_LGX(hse_filename)
    k1=band_file.k
    eigs1=band_file.eigs
    k2=np.abs(hse_paths[:,:3])
    eigs2=hse_paths[:,3:]
    special_points2=np.roll(np.cumsum(short_kper),shift=1);special_points2[0]=0
    eigs2[:,cbmi:]-=eigs2[:,cbmi].min()
    eigs2[:,cbmi:]+=bandgaps[binary]
    special_points=np.roll(np.cumsum(long_kper),shift=1);special_points[0]=0
    tick_labels=['L','$\Gamma$','X','U','K','W']
    ax=ax_complex_line(ax,k1.astype(float),eigs1,f'{binary} bandstructure',special_points,\
                    ticks=tick_labels,k2=k2,eigs2=eigs2,k2_special=special_points2)
    return ax

def make_cube_bowing_ax(ax,tern:TernaryData):
    colours=['C1','C2','C3']
    donati_bowing={'GaAsSb':np.array([1.519,0.812,-1.43]),
                'InAsSb':np.array([0.417,0.235,-0.67]),
                'InGaSb':np.array([0.812,0.235,-0.415]),
                'InGaAs':np.array([1.519,0.417,-0.477])}
    
    ax.plot(np.linspace(0.,1.,100),
        bowing_curve(np.linspace(0.,1.,100),tern.Eg_params[0],
                    tern.Eg_params[1],tern.Eg_params[2]),
                    label="%s, bowing=%s"%(tern.name,round(tern.Eg_params[2],2)))
    ax.scatter(tern.main,tern.Eg,c=colours[0])

    ax.plot(np.linspace(0.,1.,100),bowing_curve(np.linspace(0.,1.,100),donati_bowing[tern.name][1] , 
                                                                 donati_bowing[tern.name][0], donati_bowing[tern.name][2]),
                             label='Donati bowing %s'%donati_bowing[tern.name][2],color='k')
    ax.set_xlim(0.,1.)
    ax.set_xlabel('x')
    ax.set_ylabel('Eg (eV)')
    ax.grid(True)
    ax.legend()
    return ax

        
def main_bands(filename='none',file_int='none'):
    binaries=['InAs','GaAs','GaSb']
    files=['In1.0Ga0.0As1.0Sb0.0_prim','In0.0Ga1.0As1.0Sb0.0_prim','In0.0Ga1.0As0.0Sb1.0_prim']
    short_kper=[6,6,1]
    long_kpath=[[0.5,0.5,0.5],[0.,0.,0.],[0.,1,0.],[0.25,1,0.25],[0.5,1.,0.],[0.75,0.75,0.]]
    long_kper=[90,100,40,40,40,1]
    bandgaps={'InAs':0.417,'GaAs':1.519,'GaSb':0.812}
    for i in range(3):
        band_file=xml_file(f'{binaries[i]}/band/{files[i]}.xml')
        hse_paths,cbmi=eigs_xml_LGX(f"{binaries[i]}.hse.xml")
        k1=band_file.k
        eigs1=band_file.eigs
        k2=np.abs(hse_paths[:,:3])
        eigs2=hse_paths[:,3:]
        special_points2=np.roll(np.cumsum(short_kper),shift=1);special_points2[0]=0
        eigs2[:,cbmi:]-=eigs2[:,cbmi].min()
        eigs2[:,cbmi:]+=bandgaps[binaries[i]]
        special_points=np.roll(np.cumsum(long_kper),shift=1);special_points[0]=0
        tick_labels=['L','$\Gamma$','X','U','K','W']
        if filename=='none':
            filename=f'{binaries[i]}.long_bands.png'
            if file_int!='none':
                filename=f'{binaries[i]}.{file_int}.long_bands.png'
        plot_complex_line(k1.astype(float),eigs1,f'{binaries[i]} bandstructure',filename,special_points,\
                    ticks=tick_labels,k2=k2,eigs2=eigs2,k2_special=special_points2)


'''
def main():
    all_el={'InAs':('In','As'),'GaAs':('Ga','As'),'GaSb':('Ga','Sb'),'InSb':('In','Sb')}
    #fig,axes=plt.subplot(2,2,figsize=(10,8))
    bandgaps={'InAs':0.417,'GaAs':1.519,'GaSb':0.812,'InSb':0.235}
    U={ 'InAs':{'In-5p':-2.04013378,'As-4p':3.62416107},\
        'GaAs':{'Ga-4p':-0.96989967,'As-4p':4.56375839},\
        'GaSb':{'Ga-4p':-1.50501672,'Sb-5p':4.69798658},\
        'InSb':{'In-5p':-1.77257525,'Sb-5p':3.48993289}}
    short_kper=[6,6,1]
    for binary in ['InAs','GaAs','GaSb','InSb']:
        calc=U_calculation(U[binary],binary, all_el[binary],\
                            num_procs=16,\
                            topdir=os.path.join(os.getcwd()),\
                            calcdir='./',nbnd=20,projectors='atomic')
        calc.xml_extraction()
        k1=calc.k
        eigs1=calc.eigs
        hse_paths=eigs_xml_LGX(os.path.join(os.getcwd(),'%s.hse.xml'%binary))
        special_points2=np.roll(np.cumsum(short_kper),shift=1);special_points2[0]=0
        k2=np.abs(hse_paths[:,:3])
        eigs2=hse_paths[:,3:]
        eigs2[:,calc.cbmi:]-=eigs2[:,calc.cbmi].min()
        eigs2[:,calc.cbmi:]+=bandgaps[binary]
        special_points=np.roll(np.cumsum(long_kper),shift=1);special_points[0]=0
        tick_labels=['L','$\Gamma$','X','U','K','W']
        line_labels=['PBE+U','HSE']
        plot_complex_line(k1.astype(float),eigs1,f'{binary} bandstructure',f'{binary}.long_bands.png',special_points,\
                      ticks=tick_labels,k2=k2,eigs2=eigs2,k2_special=special_points2)
'''
if __name__=='__main__':
    main_bands()
