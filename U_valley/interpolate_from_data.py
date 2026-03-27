#!/usr/bin/env python3

import numpy as np
import matplotlib.pyplot as plt 
from scipy.optimize import curve_fit

def bilinear_function(r,a,b,c):
    return a+b*r[0]+c*r[1]

class TransGroup :
    def __init__(self):
        self.members=np.array([[0.01,0.0],[-0.01,0.],[0.,0.01],[0.,-0.01]])

    def apply(self,r):
        output=[]
        for g in self.members:
            output.append(r+g)
        output=np.array(output)
        return output

def bilinear(r,r_closest,Eg_closest):
    #print(r_closest,Eg_closest)
    sigma=np.square(np.linalg.norm(r_closest,axis=1))
    params,covar=curve_fit(bilinear_function,r_closest.transpose(),Eg_closest,sigma=sigma,absolute_sigma=True)
    #params,covar=curve_fit(bilinear_function,r_closest,Eg_closest)
    z=bilinear_function(r,params[0],params[1],params[2])
    return z

transgroup=TransGroup()
Eg_exp={'GaAs':1.519,'InAs':0.417,'GaSb':0.812,'InSb':0.235}
# -10.0,7.85
bina='GaAs'
keys=['Ga-4p','As-4p']
y_start=7.85
x_start=-10.0
infile='data_%s_1.csv'%bina
outfile='data_int_%s_1.csv'%bina

data1=np.loadtxt(infile,delimiter=',',skiprows=1)
data_Eg=np.zeros((len(data1),3))
data_Eg[:,0:2]=data1[:,0:2]
data_Eg[:,2]=data1[:,3]

r=np.array([x_start,y_start])
r_old=np.array((x_start-0.01,y_start))

diff=data_Eg[:,0:2]-r 
diff_norms=np.linalg.norm(diff,axis=1)

def stage(r,old_point,bina):
    r_group=transgroup.apply(r)
    same=np.logical_not(np.logical_and(np.isclose(r_group,old_point)[:,0],np.isclose(r_group,old_point)[:,1]))
    new_points=r_group[same]
    Egs=[]
    del_Eg=3.0
    diff=data_Eg[:,0:2]-r
    
    diff_norms=np.linalg.norm(diff,axis=1)
    closest=np.argsort(diff_norms)[0:7]
    r_closest=data_Eg[closest,0:2]
    Eg_closest=data_Eg[closest,2]
    for i,point in enumerate(new_points):
        Eg= bilinear(point,r_closest,Eg_closest)
        Egs.append(Eg)
        del_Eg_new=np.abs(Eg-Eg_exp[bina])
        if del_Eg_new<del_Eg and point[0]>=r[0]:
            lowest_ind=i
            del_Eg=del_Eg_new
    r_new=np.round(new_points[lowest_ind],2);Eg_new=Egs[lowest_ind]
    return r_new,Eg_new



data_file=outfile

with open(data_file,'w') as fd:
    fd.write('U_%s,U_%s,Eg(eV)\n'%tuple(keys))
r=r_old.copy()
counter=10
rs=[]
Egs=[]
counter=0
max_counter=50
while r[0]<data_Eg[:,0].max() and r[0]<=5.0 :
    r_new,Eg_new=stage(r,r_old,bina)
    rs.append(r_new)
    Egs.append(Eg_new)
    with open(data_file,'a') as fi:
        fi.write("%s,%s,%s\n"%(r_new[0],r_new[1],Eg_new))
    r_old=r
    r=r_new
    counter+=1
