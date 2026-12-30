"""How small a line can light print?

Rayleigh equation:  half_pitch = k1 * wavelength / NA
k1 measures how hard the process is pushed. 0.25 is the physical limit
for one exposure of a repeating line pattern.
"""
import math

K1_LIMIT = 0.25

# name: (wavelength in nm, numerical aperture)
SCANNERS = {
    "Deep UV, dry": (193.0, 0.93),
    "Deep UV, immersion": (193.0, 1.35),
    "EUV": (13.5, 0.33),
    "EUV, high NA": (13.5, 0.55),
}


def half_pitch(wavelength_nm, na, k1):
    """Smallest printable half-pitch (nm) in one exposure."""
    if k1 < K1_LIMIT:
        raise ValueError("k1 below 0.25 is impossible in a single exposure")
    return k1 * wavelength_nm / na


def k1_from_result(half_pitch_nm, wavelength_nm, na):
    """Work backwards: which k1 does a published result imply?"""
    return half_pitch_nm * na / wavelength_nm


def exposures_needed(target_half_pitch_nm, wavelength_nm, na, k1=0.32):
    """Exposures needed if the pattern is split evenly between them.

    This is a lower bound. Real processes add cut and block masks.
    """
    ratio = half_pitch(wavelength_nm, na, k1) / target_half_pitch_nm
    return max(1, math.ceil(ratio - 1e-9))
