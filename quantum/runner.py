
import os,sys,pickle,numpy as np,time
from multiprocessing import Pool
from qgate import *
TGG=np.array([20,24,28,33,39,46,55,66,80,100.])
def one(a):
    EC,d,fm,b,b12=a
    try: r=characterise(fm+d/2,fm-d/2,EC,b=b,b12=b12,TG=TGG)
    except Exception as e: return a,None
    return a,r
if __name__=="__main__":
    fm=float(sys.argv[1]); b=float(sys.argv[2]); b12=float(sys.argv[3]); ECs=[float(x) for x in sys.argv[4].split(",")]; out=sys.argv[5]
    st=float(sys.argv[6]) if len(sys.argv)>6 else 1
    dl=np.r_[np.arange(0.0025,.45,.005*st),np.arange(.45,.86,.0125*st)]
    jobs=[(E,d,fm,b,b12) for E in ECs for d in dl]; t=time.time()
    with Pool(4) as p: res=p.map(one,jobs,chunksize=4)
    pickle.dump(dict(TG=TGG,res=res),open(out,"wb")); print(len(jobs),"designs",sum(r is None for _,r in res),"failed %.0fs"%(time.time()-t))
