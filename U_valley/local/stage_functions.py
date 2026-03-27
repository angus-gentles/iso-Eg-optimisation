#!/usr/bin/env python3

import subprocess 
import numpy as np
import os 
import sys 
import glob
import re
import shutil
from local.xml_bandgap import get_Eg_xml,read_qe_xml_latt
from local.meff import get_xml_info,meff_kpoints_eigenvalues

def extract_base(input_string):
    if '.' in input_string:
        return '.'.join(input_string.split('.')[:-1])
    else:
        return input_string
    
def run_stage(U,keys,int_dir,bina):
    """Execute one QE calculation stage for a selected U-parameter point.

    Workflow:
    1) unpack the stage template archive,
    2) substitute `<key>` placeholders in all `*.in` files,
    3) run relaxation SCF,
    4) prepare a clean `meff/` copy of `tmp/`,
    5) run effective-mass input(s).
    """
    # Enter the stage-specific working directory (one directory per sampled
    # U-point in the larger optimization workflow).
    os.chdir(int_dir)
    run1=subprocess.run(['tar -xf %s.base.tar'%bina],shell=True)
    list_1=os.listdir()
    list_in=[]
    # Collect all QE input files generated from the template archive.
    for item in list_1:
        if '.in' in item:
            list_in.append(item)
    for infile in list_in:
        with open(infile,'r') as fi:
            s=fi.read()
        # Replace symbolic tags (e.g., <Ga-4p>) with current numeric U values.
        for key in keys:
            s=re.sub('<%s>'%key,str(U[key]),s)
        #s=re.sub('<%s>'%'As-4p',str(U['As-4p']),s)
        with open(infile,'w') as fo:
            fo.write(s)
    # Run the structural/electronic relaxation step(s).
    for item in list_in:
        if 'relax.in' in item:
            base=extract_base(item)
            run2=subprocess.run(['srun --mpi=pmi2 -n ${SLURM_NPROCS} pw.x -i %s.in > %s.out'%(base,base)],shell=True)
    directory = 'tmp/*.save'
    pattern = 'wfc*.dat'
    # Remove wavefunction files to reduce disk usage before duplicating tmp.
    for filename in glob.glob(os.path.join(directory, pattern)):
        os.remove(filename)
    # Rebuild meff working directory from the latest relaxed tmp tree.
    subprocess.run(['rm -r ./meff/'],shell=True)
    shutil.copytree('tmp','meff')
    # Run effective-mass calculation input(s) using the copied restart data.
    for item in list_in:
        if 'meff.in' in item:
            base=extract_base(item)
            run3=subprocess.run(['srun --mpi=pmi2 -n ${SLURM_NPROCS} pw.x -i %s.in > %s.out'%(base,base)],shell=True)
    data={}
    # Return to parent directory to keep caller-side path handling consistent.
    os.chdir('..')

#--overlap \
#            --cpu-bind=mask_cpu:${arr2_cpu[j]} \
cpu_maps={'GaAs':'0xFFFFFFFF',
          'InAs':'0xFFFFFFFF00000000',
          'GaSb':'0xFFFFFFFF0000000000000000',
          'InSb':'0xFFFFFFFF000000000000000000000000'}

def run_stage_bound(U,keys,int_dir,bina):
    os.chdir(int_dir)
    cpumap=cpu_maps[bina]
    run1=subprocess.run(['tar -xf %s.base.tar'%bina],shell=True)
    list_1=os.listdir()
    list_in=[]
    nprocs=32
    for item in list_1:
        if '.in' in item:
            list_in.append(item)
    for infile in list_in:
        with open(infile,'r') as fi:
            s=fi.read()
        for key in keys:
            s=re.sub('<%s>'%key,str(U[key]),s)
        with open(infile,'w') as fo:
            fo.write(s)
    for item in list_in:
        if 'relax.in' in item:
            base=extract_base(item)
            run2=subprocess.run(['srun --mpi=pmi2 -n %s --overlap --cpu-bind=mask_cpu:%s pw.x -i %s.in > %s.out'%(nprocs,cpumap,base,base)],shell=True)
    directory = 'tmp/*.save'
    pattern = 'wfc*.dat'
    for filename in glob.glob(os.path.join(directory, pattern)):
        os.remove(filename)
    subprocess.run(['rm -r ./meff/'],shell=True)
    shutil.copytree('tmp','meff')
    for item in list_in:
        if 'meff.in' in item:
            base=extract_base(item)
            run3=subprocess.run(['srun --mpi=pmi2 -n %s --overlap --cpu-bind=mask_cpu:%s pw.x -i %s.in > %s.out'%(nprocs,cpumap,base,base)],shell=True)
    data={}
    os.chdir('..')

def extract_stage_data(bina,int_dir):
    """Extract key observables from QE XML outputs of one stage.

    Returns a dictionary with:
    - `Eg`: band gap from `tmp/<bina>.xml`
    - `meff`: effective mass estimated around the selected band index
    - `a`: lattice constant (Angstrom)
    """
    os.chdir(int_dir)
    data_out={}
    # Band gap from the main XML produced in tmp/.
    Eg=get_Eg_xml('tmp/%s.xml'%bina)
    data_out['Eg']=get_Eg_xml('tmp/%s.xml'%bina)
    # Load k-point/band data from the meff calculation branch.
    k_points,eigenvalues,a,occupations=get_xml_info('meff/%s'%('%s.xml'%bina))
    print(a)
    # HOMO estimate from occupations is computed, then overridden by the
    # project-specific fixed index used for consistent meff evaluation.
    homo_i=int(int(np.sum(occupations[0]))-1)
    homo_i=13
    meff=meff_kpoints_eigenvalues(k_points,eigenvalues,a,homo_i+1)
    data_out['meff']=meff 
    # Lattice constant in Angstrom from the relaxed structure XML.
    a_ang=read_qe_xml_latt('tmp/%s.xml'%bina)
    data_out['a']=a_ang
    os.chdir('..')
    return data_out


if __name__=="__main__":
    #print(extract_base('GaAs.relax.in'))
    data_file='data_GaAs.csv'
    with open(data_file,'w') as fd:
        fd.write('U_%s,U_%s,a(A),Eg(eV),meff\n'%('Ga-4p','As-4p'))
    U1={'Ga-4p':5,'As-4p':3}
    keys=['Ga-4p','As-4p']
    run_stage(U1,keys,'test1')
    data_out=extract_stage_data('GaAs','test1')
    with open(data_file,'a') as fd:
        fd.write("%s,%s,%s,%s,%s\n"%(U1['Ga-4p'],U1['As-4p'],data_out['a'],data_out['Eg'],data_out['meff']))


    print(data_out)
    #run_stage({'Ga-4p':5,'As-4p':3},'test1')
