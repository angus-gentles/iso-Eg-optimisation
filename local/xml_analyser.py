#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Feb 19 17:52:02 2024

@author: gentles
"""
import numpy as np
import xml.etree.ElementTree as ET
import sys
import matplotlib.pyplot as plt
# Extract fermi level and gamma point energies from this calculation and print them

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

class xml_file():
    def __init__(self,file):
        tree=ET.parse(file)
        root=tree.getroot()
        for fem in root.iter('fermi_energy'):
            fermi_level=float(fem.text.split()[0])
        k_point=[]
        eigs=[]
        occs=[]
        for k in root.iter('k_point'):
            k_point.append(k.text.split())
        nk1=None
        cell=np.zeros((3,3))
        for cel in root.iter("cell"):
            for i in range(len(cel)):
                cell[i]=np.array(cel[i].text.split(),dtype=float)

        for nk in root.iter('nk'):
            nk1=int(nk.text)

        for eig in root.iter('eigenvalues'):
            eigs.append(eig.text.split())

        for i,occ in enumerate(root.iter('occupations')):
            if i!=0:occs.append(occ.text.split())


        self.k=np.array(k_point,dtype=float)
        self.eigs=np.array(eigs,dtype=float)
        self.eigs*=27.21139664
        self.nk=nk1
        self.k=np.array(k_point,dtype=float)[:self.nk]
        self.occs=np.array(occs,dtype=float)
        self.cell=cell
        self.fermi_energy=fermi_level*27.21139664
        self.eigs-=self.fermi_energy
        self.cbmi=np.round(np.mean(np.sum(self.occs,axis=1)),0).astype(int)

def main():
    arguments=sys.argv[1:]
    a=xml_file(arguments[0])
    filename=arguments[1]
    eigs=a.eigs-a.fermi_energy
    k=a.k.copy()
    print(k)
    short_kper=[40,40,1]
    special_points=np.roll(np.cumsum(short_kper),shift=1);special_points[0]=0
    print(special_points)
    plot_k,_=k_sorted(k,special_points)
    total=np.append(k,eigs,axis=1)
    np.savetxt(arguments[2],total,delimiter=',')
    for i,eig in enumerate(eigs.transpose()):
        if i<14:
            plt.plot(plot_k,eig,color='b')
        else :
            plt.plot(plot_k,eig,color='r')
    plt.ylim(-4,4)
    plt.axhline(0,color='k',linestyle='--')
    plt.savefig(filename,format='png')
    plt.close()

if __name__=="__main__":
    main()
                   
