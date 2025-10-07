#!/bin/bash

#load GROMACS and PLUMED
module load cesga/2020 gcc/system openmpi/4.0.5_ft3_cuda gromacs/2021.4-plumed-2.8.0

FRAME_TIME=$1; MINIMA="$2"
# Command to fit the trajectory removing the periodicity. It uses the index file created with makeindex_command.
echo -e 'Other\nSystem' | gmx  trjconv -f topol.xtc -o System.xtc -pbc cluster -ur compact -n newindex.ndx -s topol.tpr

# Command to get the final processed trajectory file.
echo -e 'rigidatoms\nSystem' | gmx trjconv -f System.xtc -o fittedSystem.xtc -fit rot+trans -n newindex.ndx -s topol.tpr

# Command to extract the frame corresponding to the peak we chose, minima or maxima
echo -e "Other" | gmx trjconv -f fittedSystem.xtc -b ${FRAME_TIME} -e ${FRAME_TIME} -o ${MINIMA}.pdb -n newindex.ndx -s topol.tpr
