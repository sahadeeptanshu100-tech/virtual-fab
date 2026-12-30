"""Does the result survive better control pulses?   python pulse_test.py
Repeats the main grid for close pairs with 2 + 16 pulse shapes instead of 2. The extra ones are Fourier pulses,
w(u) = l1 (1-cos 2 pi u)/2 + l2 (1-cos 4 pi u)/2 + l3 (1-cos 6 pi u)/2 with l1 = 1 - l3, as used for fast adiabatic gates."""
import os,sys,pickle,time
import numpy as np
from multiprocessing import Pool
import qgate
from qgate import Pair,idle,comp,scan
LAM=[(a,b) for a in (-.15,0.,.15,.3) for b in (-.1,0.,.1,.2) if (a,b)!=(0.,0.)]+[(.15,.3)]
_old=qgate.shape
def shape(u,r):
    if r<1: return _old(u,r)
    a,b=LAM[int(r)-1]; c=lambda n:(1-np.cos(2*np.pi*n*u))/2
    w=np.clip((1-b)*c(1)+a*c(2)+b*c(3),0,None); return w/w.max()
qgate.shape=shape
SHAPES=(0.5,0.3)+tuple(range(1,len(LAM)+1))
TGG=np.array([20,24,28,33,39,46,55,66,80,100.]); OUT=".cache/grid_pulses.pkl"
def one(a,shapes=SHAPES):
    EC,d,fm,b,b12=a; f1,f2=fm+d/2,fm-d/2; P=Pair(f1,f2,EC,EC,.158,b,b,b12)
    fi,zi=idle(P,f2); _,px,pc,dd=comp(P,fi); al=[P.lv[i][2]-2*P.lv[i][1] for i in (0,1)]
    return a,dict(fi=fi,zz=zi,px=px,pc=pc,d=dd,al=al,cz=scan(P,fi,f2,TG=TGG,RAMP=shapes))
if __name__=="__main__":
    ECs=(.12,.15,.175,.2,.225,.25,.3); dl=np.r_[.0025,np.arange(.01,.45,.01)]; t=time.time()
    with Pool(4) as p: res=p.map(one,[(E,d,4.5,.0247,-.00109) for E in ECs for d in dl],chunksize=2)
    pickle.dump(dict(TG=TGG,res=res,SHAPES=SHAPES,LAM=LAM),open(OUT,"wb")); print(len(res),"designs, %.0f s"%(time.time()-t))
