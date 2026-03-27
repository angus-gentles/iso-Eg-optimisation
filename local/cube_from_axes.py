#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Aug 22 13:16:22 2024

for finding the cubic graphs

@author: aget
"""




import numpy as np
import matplotlib.pyplot as plt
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
        '''
        if len(self.main)==1:
            self.Eg_params = np.zeros(3)
            self.a_params = np.zeros(3)
            self.a_vegard = np.zeros(2)
            
        elif len(self.main)==2:
            int_Eg,_=curve_fit(vegard_curve, self.main, self.Eg)
            int_a_params,_=curve_fit(vegard_curve, self.main, self.a)
            self.Eg_params = np.zeros(3)
            self.a_params = np.zeros(3)
            self.Eg_params[:2] = int_Eg
            self.a_params[:2] = int_a_params
            self.a_vegard, _ = curve_fit(vegard_curve, self.main, self.a)
        else:
        '''
        self.Eg_params, _ = curve_fit(bowing_curve, self.main, self.Eg)
        self.a_params,_ = curve_fit(bowing_curve, self.main, self.a)
        self.a_vegard, _ = curve_fit(vegard_curve, self.main, self.a)
        

# Load the CSV data into a Numpy array
#files=['pbe0_N3.csv','pbe0_N4.csv','PBEU_GI_N3.csv','PBEU_LI_N3.csv','GI_SR_N3.csv','LI_SR_N3.csv']
#titles=['pbe0, N=3','pbe0, N=4','PBE+U, GI, exp-hse, N=3','PBE+U, LI, exp-hse, N=3','SR','LR']

filename='graph_comparisons'
files=['set_0-results.csv','set_1-results.csv','set_2-results.csv','set_3-results.csv']
files=['data_opt_Eg.csv','cube_1x1x1.qatk_hse.csv']
#files=['LI_SR_N4.csv','LI_FR_N3.csv','shuffle_LI_N3.csv','pbe0_N4.csv','pbe0_N5.csv']
titles=['PBE+U 4D opt','qatk hse','set 2','set 3']
#titles=['LI, SR, N=4','LI, FR, N=3','shuffle N=3','PBE0, N=4','PBE0, N=5']
colours=['r','b','g','m','c','y']
donati_bowing={'Ga_AsSb':np.array([1.519,0.812,-1.43]),
               'In_AsSb':np.array([0.417,0.235,-0.67]),
               'InGa_Sb':np.array([0.812,0.235,-0.415]),
               'InGa_As':np.array([1.519,0.417,-0.477])}
exp_vegard={'Ga_AsSb':np.array([5.65325,6.09493]),
            'In_AsSb':np.array([6.0583,6.479]),
            'InGa_Sb':np.array([6.09493,6.479]),
            'InGa_As':np.array([5.65325,6.0583])}


data2=[]
for j,file in enumerate(files):
    csv_file = file  # Replace with the actual file path
    print(file)
    data = np.genfromtxt(csv_file, delimiter=',')
    if csv_file=='pbe0_N5.csv' or csv_file=='LI_SR_N4.csv':
        print(data)
    
    # Assuming your columns are named 'x', 'y', 'A', 'B', and 'c'
    x_values = data[:, 1]
    y_values = data[:, 2]
    if 'pbe0' in file:
        a_values= data[:,3]*np.sqrt(2)
    else:
        a_values= data[:,3]
    Eg_values=data[:,4]
    
    ternaries={}
    
    # Filter data where x = 0.0
    filtered_indices = np.array([np.where(x_values == 0.0),np.where(x_values == 1.0),
                                 np.where(y_values == 1.0),np.where(y_values==0.0)])
    filtered_indices = [np.where(x_values == 0.0),np.where(x_values == 1.0),
                        np.where(y_values == 1.0),np.where(y_values==0.0)]
    
    names=['Ga_AsSb','In_AsSb','InGa_Sb','InGa_As']
    
    data1=[]
    for i in range(len(names)):
        if file=='pbe0_N5.csv':
            print(names[i])
        print(filtered_indices[i])

        tern=TernaryData(names[i], x_values[filtered_indices[i]].flatten(), 
                         y_values[filtered_indices[i]].flatten(), 
                         Eg_values[filtered_indices[i]].flatten(), 
                         a_values[filtered_indices[i]].flatten())
        data1.append(tern)
        #print(tern.Eg_params, tern.a_params,tern.a_vegard)
        plt.scatter(tern.a,tern.Eg)
        a=vegard_curve(np.linspace(0.,1.,100),tern.a_vegard[0],tern.a_vegard[1])
        if i==0:
            plt.plot(vegard_curve(np.linspace(0.,1.,100),tern.a_vegard[0],tern.a_vegard[1]),
                     bowing_curve(np.linspace(0.,1.,100), tern.Eg_params[0], tern.Eg_params[1], tern.Eg_params[2]),
                     color=colours[j],label=titles[j])
        else:
            plt.plot(vegard_curve(np.linspace(0.,1.,100),tern.a_vegard[0],tern.a_vegard[1]),
                     bowing_curve(np.linspace(0.,1.,100), tern.Eg_params[0], tern.Eg_params[1], tern.Eg_params[2]),
                     color=colours[j])
    data2.append(data1)
for i,name in enumerate(names):
    if i==0:
        plt.plot(vegard_curve(np.linspace(0.,1.,100),exp_vegard[name][0],exp_vegard[name][1]),
                 bowing_curve(np.linspace(0.,1.,100), donati_bowing[name][0], donati_bowing[name][1], donati_bowing[name][2]),
                 color='k',label='Donati')
        plt.scatter(exp_vegard[name][0],donati_bowing[name][0],color='k')
    else:
        plt.plot(vegard_curve(np.linspace(0.,1.,100),exp_vegard[name][0],exp_vegard[name][1]),
                 bowing_curve(np.linspace(0.,1.,100), donati_bowing[name][0], donati_bowing[name][1], donati_bowing[name][2]),
                 color='k')
        plt.scatter(exp_vegard[name][0],donati_bowing[name][0],color='k')
plt.legend()
plt.xticks(np.arange(5.6,6.6,0.1))
plt.grid()
plt.savefig('%s.Egvsa.pdf'%filename,format='pdf')
plt.savefig('%s.Egvsa.png'%filename,format='png')
plt.show()
plt.close()
graphs={}
fig1,axes=plt.subplots(2,2,figsize=(20,10))
colors2=['C0','C1','C2','C3','C4']
for j,name in enumerate(names):
    for i in range(len(data2)):
        axes[int(j/2)][j%2].plot(np.linspace(0.,1.,100),
             bowing_curve(np.linspace(0.,1.,100),data2[i][j].Eg_params[0],
                          data2[i][j].Eg_params[1],data2[i][j].Eg_params[2]),
                          label="%s, bowing=%s"%(titles[i],round(data2[i][j].Eg_params[2],2)))
        axes[int(j/2)][j%2].scatter(data2[i][j].main,data2[i][j].Eg,c=colors2[i])
                          #label="%s, bowing=%s"%(titles[i],round(data2[i][j].Eg_params[2],2)))
    axes[int(j/2)][j%2].plot(np.linspace(0.,1.,100),bowing_curve(np.linspace(0.,1.,100),donati_bowing[name][1] , 
                                                                 donati_bowing[name][0], donati_bowing[name][2]),
                             label='Donati bowing %s'%donati_bowing[name][2],color='k')
    axes[int(j/2)][j%2].set_xlim(0.,1.)
    
    #axes[int(j/2)][j%2].set_size_inches(10,5)
    axes[int(j/2)][j%2].set_title(name)
    axes[int(j/2)][j%2].legend()
    
#fig_2.title('In_AsSb')
#fig_3.title('InGa_Sb')
#fig_4.title('InGa_As')
fig1.savefig('%s.png'%filename,format='png')
fig1.savefig('%s.pdf'%filename,format='pdf')