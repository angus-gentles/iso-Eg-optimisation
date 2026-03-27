#!/usr/bin/env bash
#SBATCH -J trying
#SBATCH --output=do_test.txt
#SBATCH -N 1
#SBATCH --ntasks-per-node=128
#SBATCH --partition=zen3_0512
#SBATCH --qos=zen3_0512_devel
# SBATCH --time 00:10:00
#SBATCH --time 00:10:00   # max runtime hh:mm:ss
source ~/tools/setup_data_qe7.3.1.sh
cur=$(pwd)
cd In3Ga1As
mpirun -np 128 pw.x -in In0.75Ga0.25As1.0Sb0.0_square_rep_16.relax.in > In0.75Ga0.25As1.0Sb0.0_square_rep_16.relax.out
cd $cur
cd InAs
mpirun -np 128 pw.x -in In1.0Ga0.0As1.0Sb0.0_prim.relax.in > In1.0Ga0.0As1.0Sb0.0_prim.relax.out
rm -rf meff/
cp -r tmp/ meff/
mpirun -np 128 pw.x -in In1.0Ga0.0As1.0Sb0.0_prim.meff.in > In1.0Ga0.0As1.0Sb0.0_prim.meff.out
rm -rf short_band/
cp -r tmp/ short_band/
mpirun -np 128 pw.x -in In1.0Ga0.0As1.0Sb0.0_prim.short_bands.in > In1.0Ga0.0As1.0Sb0.0_prim.short_bands.out
cd $cur
