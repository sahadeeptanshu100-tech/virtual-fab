"""Reproduce the study:  python run_study.py   (about 20 minutes on 4 cores; finished steps are kept in .cache/)"""
import csv,os,subprocess,sys
import numpy as np
SPREADS=(0,.0025,.005,.0075,.01,.0125,.015,.02,.025,.03,.04,.05)
def step(out,*cmd):
    if not os.path.exists(out): subprocess.run([sys.executable,*cmd],check=True)
def main():
    os.makedirs(".cache",exist_ok=True)
    step(".cache/grid_main.pkl","runner.py","4.5","0.0247","-0.00109","0.12,0.15,0.175,0.2,0.225,0.25,0.3",".cache/grid_main.pkl")
    step(".cache/grid_pulses.pkl","pulse_test.py")
    step(".cache/direct_mc.pkl","direct_mc.py")
    import pickle
    from ana import Grid,spreadstats,errors
    G=Grid(".cache/grid_main.pkl"); d0=np.arange(.02,.70,.005)
    regimes=(("close","below the nonlinearity",lambda E:d0[d0<1.12*E]),("wide","above 1.25 x the nonlinearity",lambda E:d0[d0>=1.4*E]))
    def table(title,G,keep,spreads=(0,.005,.01,.02,.03)):
        print("\n"+title+"\nspread  "+"".join("%8.0f"%(1e3*E) for E in G.EC)+"    best")
        for s in spreads:
            v=[spreadstats(G,E,s,keep(E))[:,1].min() for E in G.EC]
            print("%5.1f%%  "%(100*s)+"".join("%8.2f"%(1e3*x) for x in v)+"  %6.0f"%(1e3*G.EC[int(np.argmin(v))]))
    head=": error that 90% of chips beat, x1000, for each EC/h in MHz"
    for name,text,keep in regimes: table("%s spacing (%s)"%(name,text)+head,G,keep)
    # the pulse grid stops at 440 MHz, so stay where 3 sigma of a 2% spread still fits
    table("close spacing with 18 pulse shapes"+head,Grid(".cache/grid_pulses.pkl"),regimes[0][2],(0,.005,.01,.02))
    for out,G,regs,spreads in (("results_18_pulses.csv",Grid(".cache/grid_pulses.pkl"),regimes[:1],(0,.005,.01,.02)),("results.csv",G,regimes,SPREADS)):
      with open(out,"w",newline="") as f:
        w=csv.writer(f); w.writerow("spacing_regime,junction_spread_percent,EC_MHz,best_spacing_MHz,mean_error,p90_error,median_error,yield_below_3e-3,yield_below_5e-3".split(","))
        for name,_,keep in regs:
            for s in spreads:
                for E in G.EC:
                    q=spreadstats(G,E,s,keep(E),thr=(3e-3,5e-3)); i=int(np.argmin(q[:,1]))
                    w.writerow([name,"%g"%(100*s),"%g"%(1e3*E),"%g"%round(1e3*keep(E)[i])]+["%.5g"%x for x in q[i]])
    D=pickle.load(open(".cache/direct_mc.pkl","rb")); print("\n1,200 directly simulated chips against the shortcut (90% error, x1000)")
    for k,(reg,E,d,s) in enumerate(D["DES"]):
        e=np.array([errors(r,D["TG"],E,f=np.mean(f))[2] for j,f,r in D["res"] if j==k]); q=spreadstats(G,E,s,[d])[0]
        print("EC %3.0f MHz, spacing %3.0f MHz, spread %.0f%%: direct %.2f, shortcut %.2f"%(1e3*E,1e3*d,100*s,1e3*np.percentile(e,90),1e3*q[1]))
if __name__=="__main__": main()
