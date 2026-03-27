#!/usr/bin/env bash
#SBATCH -J UaxGA
#SBATCH -N 1
# SBATCH -n 32
#SBATCH --output=GA_Ua.txt
#SBATCH --partition=zen2_0256_a40x2
#SBATCH --qos=zen2_0256_a40x2
#SBATCH --time 01:00:00

source setup_conda.sh
conda activate alloy_bayes
source ~/tools/setup_data_qe7.3.1.sh
export I_MPI_PMI_LIBRARY=/opt/sw/slurm/x86_64/alma8.8/22-05-2-1/lib/libpmi.so
./axis_process_other.py GaAs Ga-4p As-4p 0.0 5.0 0.05
