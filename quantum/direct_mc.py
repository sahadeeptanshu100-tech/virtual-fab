
import sys,pickle,numpy as np,time
from multiprocessing import Pool
from qgate import *
TGG=np.array([20,24,28,33,39,46,55,66,80,100.])
DES=[("in",0.20,.115,.02),("in",0.30,.180,.02),("out",0.15,.390,.02),("in",0.15,.085,.01),("in",0.25,.145,.01)]
def one(a):
    k,i=a; reg,EC,d0,sg=DES[k]; rng=np.random.default_rng([k,i]); x=rng.standard_normal(6)
    fm=4.5; ej=[ratio_for(fm+s*d0/2,EC)*EC for s in (1,-1)]
    e=[EC*(1+.005*x[2]),EC*(1+.005*x[3])]                      # 0.5% capacitance spread
    f=[float(f01_of(ej[j]*(1+sg*x[j]),e[j])) for j in (0,1)]
    P=Pair(f[0],f[1],e[0],e[1],0.158,.0247*(1+.01*x[4]),.0247*(1+.01*x[5]),-.00109); flo=min(f)
    fi,zi=idle(P,flo); _,px,pc,d=comp(P,fi); al=[P.lv[0][2]-2*P.lv[0][1],P.lv[1][2]-2*P.lv[1][1]]
    return k,f,dict(fi=fi,zz=zi,px=px,pc=pc,d=d,al=al,cz=scan(P,fi,flo,TG=TGG))
if __name__=="__main__":
    t=time.time()
    with Pool(4) as p: res=p.map(one,[(k,i) for k in range(len(DES)) for i in range(240)],chunksize=4)
    pickle.dump(dict(TG=TGG,DES=DES,res=res),open(".cache/direct_mc.pkl","wb")); print("direct MC %.0fs"%(time.time()-t))
