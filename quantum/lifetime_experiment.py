"""Experiment 1: what if qubits live longer?   python lifetime_experiment.py   (needs .cache/grid_main.pkl from run_study.py)
Lifetime is quoted for a 200 MHz pad. Smaller pads live shorter in this model, bigger pads longer."""
import numpy as np
from ana import Grid,spreadstats
LIFETIMES=(100,200,300,500)      # microseconds; the published study used 100
ARM={150:232,175:195,200:167,225:146,250:128,300:102}   # arm length in micrometres, from the study
G=Grid(".cache/grid_main.pkl"); d0=np.arange(.02,.70,.005)
def table(title,ratio):
    print("\n"+title+"\nerror that 90% of chips beat, x1000, for each pad (EC/h in MHz)")
    print("spread life  "+"".join("%7.0f"%(1e3*E) for E in G.EC)+"   best arm")
    for s in (0,.005,.01,.02):
        for T in LIFETIMES:
            v=[1e3*spreadstats(G,E,s,d0[d0<1.12*E],T1ref=T*1e3,ratio_c=ratio(T))[:,1].min() for E in G.EC]
            b=round(1e3*G.EC[int(np.argmin(v))]); print("%4.1f%% %4d  "%(100*s,T)+"".join("%7.2f"%x for x in v)+"   %s"%(ARM.get(b,"over 232")))
table("Only the qubits live longer (coupler unchanged)",lambda T:4*T/100)
table("Qubits and coupler both live longer",lambda T:4)
# Why don't smaller pads win? Switch off drifting stray charge, which hits small pads hardest, at 1% spread.
print("\n1% spread, only the qubits live longer, with and without stray-charge drift")
for T in (100,300):
    for on in (True,False):
        v=[1e3*spreadstats(G,E,.01,d0[d0<1.12*E],T1ref=T*1e3,ratio_c=4*T/100,charge=on)[:,1].min() for E in G.EC]
        b=round(1e3*G.EC[int(np.argmin(v))]); print("%4d us, charge drift %-3s "%(T,"on" if on else "off")+"".join("%7.2f"%x for x in v)+"   %s"%ARM.get(b,"over 232"))
