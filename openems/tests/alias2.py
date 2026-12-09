import _paths
import pickle,re,numpy as np
"""Predicted contamination of each saved frequency if fields are sampled every N steps (N = Nyquist number in the log)"""
import sys
# Usage: alias2.py RUN_FOLDER NYQUIST_HZ ...   NYQUIST_HZ is the 'Nyquist rate ... @ Hz' figure in that run's openEMS log. The sampling frequency is twice that divided by the oversampling in use.
for p,fs in ((sys.argv[i],2*float(sys.argv[i+1])) for i in range(1,len(sys.argv),2)):
    M=pickle.load(open(p+'/model.pkl','rb')); b=np.loadtxt(p+'/port_it_1',comments='%'); F=lambda f: abs((b[:,1]*np.exp(-2j*np.pi*f*b[:,0])).sum())
    print(p.split('/')[-1],'sampling %.1f MHz:'%(fs/1e6),'; '.join('%.1f <- %.1f MHz: %.1f%% of current'%(f/1e6,(fs-f)/1e6,100*F(fs-f)/F(f)) for f in M['freqs']))
