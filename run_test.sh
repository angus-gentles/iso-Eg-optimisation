#!/usr/bin/env bash
#SBATCH -J trying
#SBATCH --output=do_tern.txt
#SBATCH -N 1
#SBATCH --ntasks-per-node=128
#SBATCH --partition=zen3_0512
#SBATCH --qos=zen3_0512_devel
# SBATCH --time 00:10:00
#SBATCH --time 00:10:00   # max runtime hh:mm:ss
source ~/tools/setup_data_qe7.3.1.sh
source setup_conda.sh
conda activate alloy_bayes
cur=$(pwd)
./process_ternary.py InGaAs
