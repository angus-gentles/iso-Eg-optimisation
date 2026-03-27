#!/usr/bin/env python3
import numpy as np
import matplotlib.pyplot as plt 
from local.stage_functions import run_stage,extract_stage_data
from local.meff import meff_kpoints_eigenvalues,get_xml_info
import sys 

def main(bina,keys,start,stop,step):
    """Sweep one Hubbard-U axis and record structural/electronic outputs.

    For a fixed material (`bina`) and two U-parameter keys, this routine varies
    `keys[1]` from `start` to `stop` in increments of `step`, runs the QE stage
    workflow for each point, and appends lattice constant, band gap, and
    effective mass to a CSV file.
    """
    # Baseline point in U-space: the first axis is fixed here, while the second
    # axis is scanned below.
    U1={keys[0]:-5,keys[1]:3}
    # Sampling grid along the requested 1D axis.
    ylist=np.arange(start,stop,step)
    # Output table for downstream analysis/plotting.
    data_file='data_%s.csv'%bina 
    with open(data_file,'w') as fd:
        fd.write('U_%s,U_%s,a(A),Eg(eV),meff\n'%tuple(keys))
    
    for y in ylist:
        # Update only the scanned U component and run one full QE stage.
        U1[keys[1]]=y
        run_stage(U1,keys,bina,bina)
        # Parse post-processing quantities from generated XML files.
        data_out=extract_stage_data(bina,bina)
        with open(data_file,'a') as fd:
            fd.write("%s,%s,%s,%s,%s\n"%(U1[keys[0]],U1[keys[1]],data_out['a'],data_out['Eg'],data_out['meff']))
        print('here')

if __name__=='__main__':
    args=sys.argv[1:]
    bina=args[0]
    U1={args[1]:-5,args[2]:3}
    keys=[args[1],args[2]]
    ylist=np.arange(float(args[3]),float(args[4]),float(args[5]))
    start=float(args[3])
    stop=float(args[4])
    step=float(args[5])
    main(bina,keys,start,stop,step)
