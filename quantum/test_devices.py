"""The model against published measurements. Nothing here is fitted except one stray capacitance."""
import numpy as np, pytest
from scipy.optimize import brentq
from qchip import *
from qgate import B_DEV

@pytest.mark.parametrize("S,W,L,f,measured",[(8,4,130,6.094,224),(16,8,130,6.158,228),(24,12,130,6.071,222),(8,8,165,6.080,220),(16,16,165,5.883,225),(24,24,165,5.846,223)])
def test_pad_size_gives_nonlinearity(S,W,L,f,measured):
    """arXiv:1304.2322, Table I (MHz); 13.5 fF of stray capacitance fitted to all six"""
    e,_=levels(f,EC_from_C(cross_C(L,S,W)+13.5e-15)); assert -(e[2]-2*e[1])*1e3==pytest.approx(measured,abs=8)

def test_transmon_levels():
    """arXiv:2011.01261, qubit 1: EJ/h 12.2 GHz, EC/h 0.195 GHz"""
    e,_=transmon(12.2,.195); assert e[1]==pytest.approx(4.16,abs=.01); assert (e[2]-2*e[1])*1e3==pytest.approx(-220,abs=3)

def test_coupling_switches_off_where_measured():
    """arXiv:2011.01261: ZZ vanishes with the coupler at 5.45 GHz"""
    P=Pair(4.16,4.00,.195,.19,.085,.0725/4.16,.0715/4.16,.005/4.16); assert brentq(lambda x:P.zz(x)[0],5.2,5.6)==pytest.approx(5.45,abs=.05)

def test_residual_zz_of_fixed_frequency_device():
    """arXiv:2604.05048: 27.3 kHz with the coupler at 2.644 GHz"""
    P=Pair(3.588,3.686,.19626,.19264,.15231,*B_DEV); assert P.zz(2.644)[0]*1e6==pytest.approx(27.3,rel=.25)

def test_enough_levels():
    a=(3.588,3.686,.19626,.19264,.15231)+B_DEV; assert Pair(*a).zz(2.644)[0]==pytest.approx(Pair(*a,sp=Space(6)).zz(2.644)[0],abs=2e-6)
