
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
import numpy as np
from scipy.special import ellipk
from scipy.optimize import brentq
E0,E,H=8.8541878128e-12,1.602176634e-19,6.62607015e-34

# ---- geometry -> capacitance (Barends 2013, ref. 30: C = 8 L (e0+es) K(k)/K(k')) ----
def cross_C(L_um,S_um,W_um,er=10.0):
    k=S_um/(S_um+2*W_um)
    return 8*L_um*1e-6*E0*(1+er)*ellipk(k*k)/ellipk(1-k*k)/1  # farad, L = single arm
def EC_from_C(C): return E*E/(2*C)/H/1e9   # GHz

# ---- single transmon in the charge basis ----
def transmon(EJ,EC,ng=0.0,nmax=20,lev=5):
    n=np.arange(-nmax,nmax+1)
    M=np.diag(4*EC*(n-ng)**2)-EJ/2*(np.eye(2*nmax+1,k=1)+np.eye(2*nmax+1,k=-1))
    w,v=np.linalg.eigh(M)
    N=v[:,:lev].T@(n[:,None]*v[:,:lev])
    return w[:lev]-w[0],N
_x=np.geomspace(8,2500,500)
_t=[transmon(x,1.0) for x in _x]
_e=np.array([a for a,_ in _t]);
_n=np.array([[abs(N[j,j+1]/N[0,1]) for j in range(4)] for _,N in _t])
def ratio_for(f01,EC): return np.interp(f01/EC,_e[:,1],_x)        # EJ/EC giving f01
def levels(f01,EC):
    r=ratio_for(f01,EC)
    return np.array([np.interp(r,_x,_e[:,j]) for j in range(5)])*EC,np.array([np.interp(r,_x,_n[:,j]) for j in range(4)])
def f01_of(EJ,EC): return np.interp(EJ/EC,_x,_e[:,1])*EC

# ---- three coupled transmons, all counter-rotating terms kept, up to NT excitations ----
NT=4
class Space:
    def __init__(s,NT=NT):
        s.st=[(a,c,b) for a in range(5) for c in range(5) for b in range(5) if a+c+b<=NT]
        s.par=[[i for i,x in enumerate(s.st) if sum(x)%2==p] for p in (0,1)]
        s.S=[]
        for p in (0,1):
            L=[s.st[i] for i in s.par[p]]; ix={x:i for i,x in enumerate(L)}
            ops={}
            for (u,v) in ((0,1),(1,2),(0,2)):
                rows=[]
                for i,x in enumerate(L):
                    for du,dv in ((1,-1),(-1,1),(1,1),(-1,-1)):
                        y=list(x);y[u]+=du;y[v]+=dv;y=tuple(y)
                        if y in ix and ix[y]>i:
                            sg=1 if du==-dv else -1
                            rows.append((i,ix[y],min(x[u],y[u]),min(x[v],y[v]),sg))
                ops[(u,v)]=np.array(rows)
            s.S.append((np.array(L),ix,ops))
SP=Space()
def build(p,lv,nm,fc_lv,fc_nm,g1c,g2c,g12,sp=SP):
    """lv,nm: levels and matrix elements of qubits 1,2; coupler arrays may carry a leading batch axis"""
    L,ix,ops=sp.S[p]; B=fc_lv.shape[0]; d=len(L)
    Hm=np.zeros((B,d,d)); r=np.arange(d)
    Hm[:,r,r]=lv[0][L[:,0]]+lv[1][L[:,2]]+fc_lv[:,L[:,1]]
    for key,g in (((0,1),g1c),((1,2),g2c),((0,2),g12)):
        R=ops[key]
        a=nm[0][R[:,2]][None] if key[0]==0 else fc_nm[:,R[:,2]]
        b=nm[1][R[:,3]][None] if key[1]==2 else fc_nm[:,R[:,3]]
        x=(np.atleast_1d(g)[:,None]*R[:,4])*a*b
        Hm[:,R[:,0],R[:,1]]=x; Hm[:,R[:,1],R[:,0]]=x
    return Hm
class Pair:
    """f1,f2 (GHz), EC of the qubits, EC of coupler, coupling ratios b = g/sqrt(fi fj)"""
    def __init__(s,f1,f2,EC1,EC2,ECc=0.085,b1c=0.01743,b2c=0.01743,b12=0.0012,sp=SP):
        s.f1,s.f2,s.ECc,s.b=f1,f2,ECc,(b1c,b2c,b12); s.sp=sp
        a,b=levels(f1,EC1),levels(f2,EC2); s.lv=(a[0],b[0]); s.nm=(a[1],b[1])
    def ham(s,p,fc):
        fc=np.atleast_1d(fc); r=ratio_for(fc,s.ECc)
        cl=np.stack([np.interp(r,_x,_e[:,j]) for j in range(5)],1)*s.ECc
        cn=np.stack([np.interp(r,_x,_n[:,j]) for j in range(4)],1)
        return build(p,s.lv,s.nm,cl,cn,s.b[0]*np.sqrt(s.f1*fc),s.b[1]*np.sqrt(s.f2*fc),np.full(len(fc),s.b[2]*np.sqrt(s.f1*s.f2)),s.sp)
    def dressed(s,fc):
        """energies, vectors and overlap-labelled indices of 00,11 (even) and 10,01 (odd)"""
        out=[]
        for p,labs in ((0,((0,0,0),(1,0,1))),(1,((1,0,0),(0,0,1)))):
            w,v=np.linalg.eigh(s.ham(p,fc)); ix=s.sp.S[p][1]
            o=v[:,[ix[l] for l in labs],:]**2
            k0=o[:,0].argmax(1); o1=o[:,1].copy(); o1[np.arange(len(k0)),k0]=-1; k1=o1.argmax(1)
            out.append((w,v,k0,k1))
        return out
    def zz(s,fc):
        (w,_,a,b),(u,_,c,d)=s.dressed(fc); i=np.arange(len(a))
        return (w[i,b]+w[i,a]-u[i,c]-u[i,d])
