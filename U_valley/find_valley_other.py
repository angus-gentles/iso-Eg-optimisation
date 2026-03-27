#!/usr/bin/env python3
import numpy as np
import matplotlib.pyplot as plt 
from local.stage_functions import run_stage,extract_stage_data,run_stage_bound
from local.meff import meff_kpoints_eigenvalues,get_xml_info
import sys

from find_valley import *

def main(bina,keys,r_start,old_point):
    data_file='data_%s_1.csv'%bina
    print(bina,keys,r_start,old_point)
    try:
        # Try to open and check the number of lines in the file
        with open(data_file, 'r') as file:
            lines = file.readlines()

    except FileNotFoundError:
        # If the file is not found, create it and write a single line
        print(f"File at {data_file} not found. Creating it with one line...")
        with open(data_file,'w') as fd:
            fd.write('U_%s,U_%s,a(A),Eg(eV),meff\n'%tuple(keys))
        lines=['U_%s,U_%s,a(A),Eg(eV),meff\n'%tuple(keys)]

    if len(lines)==1:
        run_stage({keys[0]:r_start[0],keys[1]:r_start[1]},keys,bina,bina,stage_method=run_stage)
        data_out=extract_stage_data(bina,bina)
        with open(data_file,'a') as fd:
            fd.write("%s,%s,%s,%s,%s\n"%(r_start[0],r_start[1],data_out['a'],data_out['Eg'],data_out['meff']))
    elif len(lines)>2:
        prev=[float(value) for value in lines[-1].strip().split(',')]
        uprev=[float(value) for value in lines[-2].strip().split(',')]
        r_start=[prev[0],prev[1]]
        old_point=[uprev[0],uprev[1]]
    else:
        exit('really shite, only one point on the line')
    #print(prev,uprev)
    #exit('before doing stuff')
    iterations=5000
    for i in range(iterations):
        r_new,data_out_new=stage(r_start,old_point,keys,bina)
        r_new=np.round(r_new,2)
        with open(data_file,'a') as fd:
            fd.write("%s,%s,%s,%s,%s\n"%(r_new[0],r_new[1],data_out_new['a'],data_out_new['Eg'],data_out_new['meff']))
        old_point=r_start
        r_start=r_new 

if __name__=='__main__':
    args=sys.argv[1:]
    bina=args[0]
    keys=[args[1],args[2]]
    r_start=np.array([float(args[3]),float(args[4])])
    old_point=np.array([float(args[5]),float(args[6])])
    main(bina,keys,r_start,old_point)
