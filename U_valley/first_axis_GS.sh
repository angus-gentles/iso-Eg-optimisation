#!/usr/bin/env bash
#SBATCH -J UaxGS
#SBATCH -N 1
# SBATCH -n 32
#SBATCH --output=GA_Ua.txt
#SBATCH --partition=zen3_0512
#SBATCH --qos=zen3_0512
#SBATCH --time 72:00:00

source setup_conda.sh
conda activate alloy_bayes
source ~/tools/setup_data_qe7.3.1.sh
export I_MPI_PMI_LIBRARY=/opt/sw/slurm/x86_64/alma8.8/22-05-2-1/lib/libpmi.so
./axis_process_other.py GaSb Ga-4p Sb-5p 0.0 5.0 0.5
