#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Sep 18 16:51:03 2023

unpacking xml test

@author: aget
"""

import xml.etree.ElementTree as ET
import os
#import qeschema
#import xmltodict
import numpy as np

def get_eigs_xml(file1):
    tree=ET.parse(file1)
    root=tree.getroot()
    
    k_point=[]
    eigs=[]
    occs=[]
    for k in root.iter('k_point'):
        k_point.append(k.text.split())
    nk1=None
    for nk in root.iter('nk'):
        nk1=int(nk.text)
        
    for ferm in root.iter('fermi_energy'): fermi_energy=float(ferm.text)
    #nk=a.text
    for eig in root.iter('eigenvalues'):
        eigs.append(eig.text.split())
        
    for i,occ in enumerate(root.iter('occupations')):
        if i!=0:occs.append(occ.text.split())
    
    k_point=np.array(k_point)
    if nk1!=None: k_point=k_point[:nk1]
    eigs=np.array(eigs)
    occs=np.array(occs)

    eigs=np.around(eigs.astype(float)-fermi_energy,decimals=8)
    eigs*=27.21139664
    
    return k_point.astype(float),eigs.astype(float),occs.astype(float)

def eigs_xml_LGX(file1):
    k,eigs,occs=get_eigs_xml(file1)
    cbmi=np.round(np.mean(np.sum(occs,axis=1)),0).astype(int)
    bool_kG=np.sum(k==0.,axis=1)==3
    bool_kL=np.all(np.abs(k)==np.array([0.5,0.5,0.5]),axis=1)
    bool_kX=np.logical_and(np.sum(k==0.,axis=1)>=2,np.linalg.norm(k,axis=1)==1.)
    bool_kalph=np.logical_xor(np.logical_xor(np.logical_and(np.abs(k[:,0])==np.abs(k[:,2]),np.abs(k[:,0])==np.abs(k[:,1])),bool_kG),bool_kL)
    bool_kdel=np.logical_xor(np.logical_xor(np.sum(k==0.,axis=1)>=2,bool_kG),bool_kX)
    
    pL=np.append(k[bool_kL],eigs[bool_kL],axis=1)
    palph=np.append(k[bool_kalph],eigs[bool_kalph],axis=1)
    pG=np.append(k[bool_kG],eigs[bool_kG],axis=1)

    pdel=np.append(k[bool_kdel],eigs[bool_kdel],axis=1)
    pX=np.append(k[bool_kX],eigs[bool_kX],axis=1)
    
    
    
    #writing path that L -> alpha -> G -> delta-> X
    a=np.linalg.norm(palph[:,:3],axis=1)
    b=np.linalg.norm(pdel[:,:3],axis=1)
    #print(a.argsort())
    #print(a[::-1].argsort())
    
    #printing=palph[a.argsort()]
    #printing2=palph[a[::-1].argsort()]

    path=np.append(pL,palph[a[::-1].argsort()],axis=0)
    path1=path
    path=np.append(path,pG,axis=0)
    path2=path
    path=np.append(path,pdel[b.argsort()],axis=0)
    path3=path
    path=np.append(path,pX,axis=0)
    return path,cbmi

