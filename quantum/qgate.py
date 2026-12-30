
from qchip import *
TG=np.array([24,30,36,44,54,66,82,102,130.])   # candidate gate lengths, ns
RAMP=(0.5,0.3)                                 # pulse shapes: full cosine, and flat top with 30% ramps
FCLO,FCOVER=2.0,0.40          # lowest coupler frequency; how far above the lower qubit the coupler can go
def shape(u,r):
    w=np.ones_like(u); a=u<r; b=u>1-r
    w[a]=(1-np.cos(np.pi*u[a]/r))/2; w[b]=(1-np.cos(np.pi*(1-u[b])/r))/2
    return w
def comp(P,fc):
    D=P.dressed(np.array([fc])); w,v,a,b=D[1]; ix=P.sp.S[1][1]
    px=v[0][ix[(0,0,1)],a[0]]**2; pc=v[0][ix[(0,1,0)],a[0]]**2+v[0][ix[(0,1,0)],b[0]]**2
    return D,px,pc,abs(w[0,a[0]]-w[0,b[0]])
def idle(P,flo):
    """coupler idle point below the qubits: the zero of ZZ with least qubit-qubit mixing, or else the smallest |ZZ|"""
    fc=np.linspace(FCLO,flo-0.35,90); z=P.zz(fc); c=[]
    for j in np.where(np.diff(np.sign(z))!=0)[0]:
        f=fc[j]-z[j]*(fc[j+1]-fc[j])/(z[j+1]-z[j])
        for _ in range(3):
            zz,s=P.zz(np.array([f,f+1e-4])); f=np.clip(f-zz*1e-4/(s-zz),fc[j],fc[j+1]) if s!=zz else f
        zz=P.zz(np.array([f]))[0]
        if abs(zz)<2e-6: c.append((comp(P,f)[1],f,zz))
    if c: _,f,zz=min(c); return f,zz
    k=np.abs(z).argmin(); return fc[k],z[k]
def scan(P,fi,flo,NA=60,NG=900,TG=TG,RAMP=RAMP,dtmax=0.5,full=False):
    """simulate every gate length, pulse shape and coupler excursion; keep the best calibrated CZ for each length"""
    g=np.sqrt(P.b[0]*P.b[1])*flo
    th=lambda f: np.arctan2(2*g,flo-f); ti,te=th(fi),th(flo+FCOVER)
    qg=np.linspace(ti,te,NG); fg=flo-2*g/np.tan(qg); fg[0]=fi
    D=P.dressed(np.array([fi])); amps=np.linspace(0.05,1,NA); ev=[]
    for p in (0,1):
        W,V=np.linalg.eigh(P.ham(p,fg)); w0,v0,a,b=D[p]
        ev.append((W,V,v0[0][:,[a[0],b[0]]],P.sp.S[p][0][:,1].astype(float)))
    out=np.full((len(TG),4),np.nan)
    for iT,T in enumerate(TG):
        n=int(np.ceil(T/dtmax)); dt=T/n; u=(np.arange(n)+.5)/n
        for r in RAMP:
            w=shape(u,r); K=np.rint(amps[:,None]*w[None]*(NG-1)).astype(int)
            M=np.zeros((NA,4,4),complex); lc=np.zeros(NA)
            for p in (0,1):
                W,V,psi0,nc=ev[p]; psi=np.repeat(psi0[None].astype(complex),NA,0); ph=np.exp(-2j*np.pi*W*dt)
                for k in range(n):
                    Vk=V[K[:,k]]; psi=Vk@(ph[K[:,k]][:,:,None]*(np.swapaxes(Vk,1,2)@psi))
                    lc+=np.einsum('i,aij->a',nc,np.abs(psi)**2)*dt/4
                m=np.einsum('ij,aik->ajk',psi0,psi); idx=(0,3) if p==0 else (2,1)
                for i in range(2):
                    for j in range(2): M[:,idx[i],idx[j]]=m[:,i,j]
            phi=np.angle(M[:,3,3]*M[:,0,0]*np.conj(M[:,1,1]*M[:,2,2]))
            res=np.angle(np.exp(1j*(phi-np.pi)))
            pops=(np.abs(M)**2).sum((1,2)); dg=np.abs(np.einsum('aii->ai',M))
            for j in np.where((np.sign(res[1:])!=np.sign(res[:-1]))&(np.abs(res[1:]-res[:-1])<2.5))[0]:
                x=res[j]/(res[j]-res[j+1]); q=lambda y:(1-x)*y[j]+x*y[j+1]
                e=1-(q(pops)+q(dg.sum(1))**2)/20
                if not e>=out[iT,0]: out[iT]=(max(e,0),q(lc),q(amps),r)
    return out
B_DEV=(0.02669,0.02296,-0.001088)                  # coupling ratios of the validation device (its Table II)
def characterise(f1,f2,EC,EC2=None,b=0.0247,b12=-0.00109,ECc=0.158,TG=TG):
    """f1 > f2 or f1 < f2; symmetric coupling ratios b; everything the error model needs for one pair"""
    EC2=EC2 or EC; P=Pair(f1,f2,EC,EC2,ECc,b,b,b12); flo=min(f1,f2)
    fi,zi=idle(P,flo); _,px,pc,d=comp(P,fi)
    al=[P.lv[0][2]-2*P.lv[0][1],P.lv[1][2]-2*P.lv[1][1]]
    return dict(fi=fi,zz=zi,px=px,pc=pc,d=d,al=al,cz=scan(P,fi,flo,TG=TG))
