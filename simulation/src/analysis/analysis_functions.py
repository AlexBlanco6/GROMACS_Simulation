#!/usr/bin/env python
# -*- coding: utf-8 -*-

# analysis functions

import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import mean_squared_error, mean_absolute_error
from ..utils import get_fes_files
from scipy.signal import find_peaks
import seaborn as sns
import subprocess
import json
import glob
import os


def format_pmf_ax(dir,directory, fig, ax, hills, last_fes):

    """
    Axes format fro PMF graphs
    """
    ax.set_title(f"{directory} simulation's PMF", fontsize=30)
    ax.set_xlabel(" Distance (nm)", fontsize=26)
    ax.set_ylabel(" Free Energy (kJ/mol)", fontsize=26)
    ax.set_xlim(-0.2, 1) 
    ax.set_ylim(0, 40)
    # ax.set_xlim(np.min(hills), np.max(hills))
    # ax.set_ylim(0)
    ax.tick_params(direction='in', axis='both', which='major', length=12, width=1.5, labelsize=22)
    ax.tick_params(direction='in', axis='both', which='minor', length=6, width=0.75)
    ax.xaxis.set_ticks_position('both')
    ax.yaxis.set_ticks_position('both')
    ax.minorticks_on()

    plt.tight_layout()

    fig.savefig(os.path.join(dir,f"40_A_PMF_{last_fes}_{directory}.png"))


def format_colvar_ax(dir,directory, fig, ax, w, cv, n):

    """
    Axes format for COLVAR graphs
    """
    ax.set_title(f"walker {n}" , fontsize = 22) #  initial distance = {cv[n]}", fontsize = 22)
    ax.set_ylabel("Projection", fontsize = 21)
    ax.set_xlabel("Time (ns)", fontsize = 21)
    ax.set_ylim(-1,0.2)
    ax.tick_params(direction='in', axis='both', which='major', length=12, width=1.5, labelsize=20)
    ax.tick_params(direction='in', axis='both', which='minor', length=6, width=0.75)
    ax.xaxis.set_ticks_position('both')
    ax.yaxis.set_ticks_position('both')
    ax.minorticks_on()

    #plt.suptitle(f"{directory} simulation, {w} walkers", fontsize=39, y=1.00)  
    plt.tight_layout()

    fig.savefig(os.path.join(dir,f"COLVAR_{directory}.png"))
  
def format_deltapmf_ax(dir, dir_name, fig, ax, method):

    """
    Axes format fro PMF graphs
    """
    ax.set_title(f"{method} Difference Between PMFs and last PMF", fontsize=30)
    ax.set_xlabel(" Distance (nm)", fontsize=26)
    ax.set_ylabel(f"{method}  (kJ/mol)", fontsize=26)
    ax.tick_params(direction='in', axis='both', which='major', length=12, width=1.5, labelsize=22)
    ax.tick_params(direction='in', axis='both', which='minor', length=6, width=0.75)
    ax.xaxis.set_ticks_position('both')
    ax.yaxis.set_ticks_position('both')
    ax.minorticks_on()

    plt.tight_layout()

    fig.savefig(os.path.join(dir,f"B_DeltaPMF_{dir_name}.png"))


class argparse_plot():
    def __init__(self, 
                 directory= None):
        
        self.directory = directory

    def PMF(self,last_fes, get_fes):
        """ 
        Create PMF graph from data of directory,

        Args:
            directory (str/path): Directory path from the directory data.
            last_fes (bool): Default (False) change to True if want only the last PMF.
        Returns:    
            None
        """
        try:
            with open(os.path.join(self.directory, "config.json"), "r") as f:
                config = json.load(f)

            dir_name = config.get("dir_name", "test")
            environment = config.get("environment", "/mnt/netapp2/Store_uni/home/empresa/mdu/rga/conda/envs/myenv/bin/python")
        except FileNotFoundError:
            print(">>> ERROR: config.json file not found in the directory")
            environment = "/mnt/netapp2/Store_uni/home/empresa/mdu/rga/conda/envs/myenv/bin/python"
            dir_name = "test"

        
        os.chdir(self.directory)
        
        fig, ax = plt.subplots(1,1 , figsize = (15,10))
        
        if last_fes == True:
            if get_fes == True:
                get_fes_files(environment, last_fes)
            else:
                print(">>> OBTAINING FES FILES...")

            HILLS_opes = np.loadtxt(os.path.join(self.directory, "fes.dat"), comments=("#"))  
            ax.plot(-HILLS_opes[:,0],HILLS_opes[:,1], color = "dodgerblue", alpha =1, linewidth = 3)
            format_pmf_ax(self.directory, dir_name, fig, ax, HILLS_opes[:,0], last_fes)

        
        else:
            if get_fes == True:
                get_fes_files(environment, last_fes == False)
            else:
                print(">>> OBTAINING FES FILES...")
          
            files = sorted(glob.glob("fes_*.dat"), key=lambda x: int(x.split("_")[1].split(".")[0]))
            colors = sns.color_palette("Spectral_r", n_colors=len(files) - 1)
            for i in range(2, len(files)):
                HILLS_opes = np.loadtxt(files[i], comments=("#"))
                ax.plot(-HILLS_opes[:,0], HILLS_opes[:,1], color=colors[i - 1])
                #print(f">>> PMF {i-1}/{len(files)-1} PLOTTED")
                
            sm = plt.cm.ScalarMappable(cmap='Spectral_r', norm=plt.Normalize(vmin=0, vmax=len(files)-2))
            cbar = plt.colorbar(sm, ax=ax)
            cbar.set_label("FES INDEX")

            format_pmf_ax(self.directory, dir_name, fig, ax, HILLS_opes[:,0], last_fes)
        print(">>> PMF FIGURE PLOTTED")


    def COLVAR(self):

        """ 
        Create COLVAR graph from data of directory

        Args:
            directory (str/path): Directory path from the directory data
            
        Returns:    
            None
        """
        try:
            with open(os.path.join(self.directory, "config.json"), "r") as f:
                config = json.load(f)

            cv = config.get("cv", [0])
            n_walkers = len(cv)
            dir_name = config.get("dir_name", "test")
        except FileNotFoundError:
            print(">>> ERROR: config.json file not found in the directory")
            cv = [1,2,3,4,5,6]
            n_walkers = len(cv)
            dir_name = "test"
    


        os.chdir(self.directory)

        n_rows = int(np.sqrt(n_walkers))
        fig, ax = plt.subplots(n_rows, n_rows + 1, figsize = (15,10))
        a = False
        for n, ax in enumerate(ax.ravel()):
            try:
                colvar_data = np.loadtxt(os.path.join(self.directory, f"{n}", f"COLVAR.{n}"), comments=("#"), usecols=(0,1))  
            except OSError:
                a = True
                continue
            ax.plot(colvar_data[:,0]/1000,colvar_data[:,1], color = "dodgerblue")
        
            format_colvar_ax(self.directory, dir_name, fig , ax, n_walkers, cv, n+1)
            if a:
                ax[n,n].axis('off')
            a = False
        print(">>> COLVAR FIGURE PLOTTED")


    def delta_PMF(self, method, get_fes):

        try:
            with open(os.path.join(self.directory, "config.json"), "r") as f:
                config = json.load(f)

            dir_name = config.get("dir_name", "test")
            environment = config.get("environment", "/mnt/netapp2/Store_uni/home/empresa/mdu/rga/conda/envs/myenv/bin/python")
        except FileNotFoundError:
            print(">>> ERROR: config.json file not found in the directory")
            environment = "/mnt/netapp2/Store_uni/home/empresa/mdu/rga/conda/envs/myenv/bin/python"
            dir_name = "test"


            
        os.chdir(self.directory)

        if get_fes == True:
            get_fes_files(environment, last_fes = False)
        else:
            print(">>> OBTAINING FES FILES...")

        files = sorted(glob.glob("fes_*.dat"), key=lambda x: int(x.split("_")[1].split(".")[0]))
        fig, ax = plt.subplots(1,1 , figsize = (15,10))

        
        last_file = int(files[-1].split("_")[1].split(".")[0])
        n_last_file = int(files[-1].split("_")[1].split(".")[0][-1:])
        diff_val = []
        last_col = np.loadtxt(files[-1], comments=("#"))[:, 1]
        for i in range(n_last_file-1, len(files), 25):
            curr_col = np.loadtxt(files[i], comments=("#"))[:, 1]
            if method == "MAE":
                diff_val.append(mean_absolute_error(curr_col, last_col))
            elif method == "MSE":
                diff_val.append(mean_squared_error(curr_col, last_col))
            else:
                raise ValueError("Invalid method. Please choose either 'MAE' or 'MSE'.")
            
        time_ns = [(n_last_file + 25*i)*(134.6/last_file) for i in range(len(diff_val))]
        ax.plot(time_ns, diff_val, color= "dodgerblue", marker = ".", markersize = 10)
        format_deltapmf_ax(self.directory, dir_name, fig, ax, method)
        print(">>> DELTA PMF FIGURE PLOTTED")
            

def find_locals(x, prominence_min, prominence_max, distance, x_0, number_of_peaks, minima =  True):
    """
    Find the local minima or maxima of a 2D array.
    Args:
        x (np.array): 2D array with the data.
        prominence_min (float): Minimum prominence of the peaks.
        prominence_max (float): Maximum prominence of the peaks.
        distance (int): Minimum distance between peaks. 
        x_0 (float): Reference x value to select the closest peaks.
        number_of_peaks (int): Number of peaks to return.
        minima (bool): If True, find minima. If False, find maxima.
    Returns:
        peaks (list): List of indices of the peaks.
    """

    peaks, properties = find_peaks((-1)**(minima)*x[:,1], prominence=(prominence_min,prominence_max), distance= distance)
    threshold = prominence_min
    while len(peaks) < number_of_peaks and threshold > 0:
        peaks, properties = find_peaks((-1)**(minima)*x[:,1], prominence=(threshold,prominence_max), distance= distance)
        threshold -= 0.1

    if len(peaks) >= number_of_peaks:
        peaks = sorted(peaks, key=lambda i: np.abs(x[i,0] - x_0))[:number_of_peaks]
    
    return peaks 


def get_frame_time(directory, number_of_peaks, minima = True):
    """
    Get the frame time and colvar index of the frame where the projection is closest to the x value of the peak.
    Args:
        directory (str/path): Directory path from the directory data.
        number_of_peaks (int): Number of peaks to consider.
        minima (bool): If True, find minima. If False, find maxima.
    Returns:
        frame_time (int): Time of the frame where the projection is closest to the x value of the peak.
        colvar_index (int): Colvar index of the frame.
    """

    # Get fes files
    fes_files = glob.glob(f"{directory}/fes_*.dat")
    
    if fes_files:
        fes = sorted(fes_files, key=lambda x: int(x.split("_")[-1].split(".")[0]))[-1]  # sort fes files and get last one
    else:
        get_fes_files("python", last_fes = False) # if not fes files, create them
        fes = sorted(glob.glob(f"{directory}/fes_*.dat"), key=lambda x: int(x.split("_")[-1].split(".")[0]))[-1]

    # load data and get -1 < x < 0.1 interval
    x_temp = np.loadtxt(fes, usecols=(0,1))
    x = x_temp[(x_temp[:,0] < 0.1) &  (x_temp[:,0] > -1.0)]

    x_0 = x[np.argmin(x[:,1]), 0] # fes minima 

    if minima == True:
        peaks = find_locals(x, prominence_min=1, prominence_max=np.inf, distance=25, x_0=x_0, number_of_peaks=number_of_peaks, minima=minima)
    else:
        peaks = find_locals(x, prominence_min=2, prominence_max=50, distance=25, x_0=x_0, number_of_peaks=number_of_peaks, minima=minima)

    # plot results to visualize minima and maxima in graph
    # fig, ax =  plt.subplots(figsize=(8, 4))
    # ax.plot(x[:,0], x[:,1])
    # ax.plot(x[peaks, 0], x[peaks, 1], "x", color='red')
    # ax.plot(x[minima, 0], x[minima, 1], "o", color='y')
    # ax.set_xlabel("distance (nm)")
    # ax.set_ylabel("Free energy (kJ/mol)")
    # ax.set_title(fes.split("/")[-3] + " " + fes.split("/")[-2])
    # plt.show()

    # get x value of the peak
    x_max = x[peaks,0]

    # if more than one peak, create lists to store values
    if not isinstance(x_max, (list, np.ndarray)):
        x_values = [x_max]
    else:
        x_values = x_max

    distance_difference = np.inf
    frame_time = [0] * len(x_values) # time of the frame where the projection is closest to the x value of the peak
    colvar_index = [0] * len(x_values) # colvar index of the frame

    for i in range(6):

        colvar = np.loadtxt(f"{directory}/{i}/COLVAR.{i}", usecols=(0,1))
        proj = colvar[:,1]  # could be filtered to minimize calculations
        time_list = colvar[:,0] # time in ps

        for j, x_max in enumerate(x_values):

            difference_array = np.abs(proj - x_max)  # difference array between x value of the peak and projections
            distance_difference_temp = np.min(difference_array) # minimum of the array

            if distance_difference_temp < distance_difference: # update distance if new minimum found
                
                distance_difference = distance_difference_temp
                frame_time[j] = round(time_list[np.argmin(difference_array)]/20) *20 #  get time nearest multiple of 20
                colvar_index[j] = i   # colavr index
    
    return frame_time, colvar_index