
import pickle,numpy as np
from qchip import transmon,ratio_for
def S2(delta,T):
    """|spectrum|^2 of a cosine-shaped pulse of length T (ns) at detuning delta (GHz), 1 at zero"""
    x=np.abs(delta)*T; x=np.where(np.abs(x-1)<1e-6,1+1e-6,x)
    return (np.sinc(x)/(1-x**2))**2
def errors(r,TG,EC,T1ref=100e3,t1q=25.,X=0.01,f=4.5,ratio_c=4.,bulk=0.0,tphi=1.0,T1mode="surface",charge=True):
    """error per CZ, per sqrt(X) and per two-qubit Clifford for one design (times in ns)"""
    g0=(1/T1ref)*f/4.5; G=g0*((1-bulk)*EC/0.2+bulk) if T1mode=="surface" else g0
    Gq=G*(1+1/tphi); Gc=ratio_c/T1ref*2
    cz=r["cz"][:,0]+0.8*TG*Gq+0.8*r["cz"][:,1]*Gc
    e2=np.nanmin(cz) if np.isfinite(cz).any() else 0.5; iT=np.nanargmin(cz) if np.isfinite(cz).any() else -1
    a=np.abs(r["al"][0]); d=r["d"]
    addr=(np.pi/2)**2/6*(r["px"]+X)*(S2(d,t1q)+0.5*(S2(d-a,t1q)+S2(d+a,t1q)))   # 0-1 and 1-2 transitions of the neighbour
    zz=0.8*(2*np.pi*r["zz"]*t1q/4)**2*1.25
    q=(2*np.pi*disp(EC,f)/2/np.sqrt(2))**2 if charge else 0.0    # slow offset-charge drift: mean-square detuning, (rad/ns)^2
    j=iT if iT>=0 else 0; e2=e2+0.4*q*TG[j]**2
    e1=q*t1q**2/6+t1q/3*(Gq+r["pc"]/2*Gc)+addr+zz
    return e2,e1,1.5*e2+4.65*e1,iT
_dc={}
def disp(EC,f):
    k=(EC,round(f,3))
    if k not in _dc: r=ratio_for(f,EC); _dc[k]=abs(transmon(r,1,0.)[0][1]-transmon(r,1,.5)[0][1])*EC
    return _dc[k]
class Grid:
    def __init__(s,path):
        D=pickle.load(open(path,"rb")); s.TG=D["TG"]; s.R={}
        for (EC,d,fm,b,b12),r in D["res"]: s.R.setdefault(EC,[]).append((d,r))
        s.fm=fm; s.EC=sorted(s.R)
    def curve(s,EC,**k):
        d=np.array([x for x,_ in s.R[EC]]); e=np.array([errors(r,s.TG,EC,f=s.fm,**k)[:3] for _,r in s.R[EC]]); return d,e
def sens(EC,fm):  # df per unit relative EJ
    r=ratio_for(fm,EC); h=1e-3
    return (transmon(r*(1+h),1)[0][1]-transmon(r*(1-h),1)[0][1])/(2*h)*EC
_xi=np.random.default_rng(0).standard_normal(20000)
def spreadstats(G,EC,sig,d0s,thr=None,**k):
    d,e=G.curve(EC,**k); sd=np.sqrt(2)*sig*sens(EC,G.fm); out=[]
    for d0 in d0s:
        x=np.abs(d0+sd*_xi); y=np.interp(x,d,e[:,2]); out.append((y.mean(),np.percentile(y,90),np.median(y))+tuple((y<t).mean() for t in (thr or [])))
    return np.array(out)
