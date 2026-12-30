"""How many chips on a wafer work?

One killer defect ruins a chip, so large chips fail more often.
"""
import math
import random

WAFER_DIAMETER_MM = 300.0


def gross_dies(die_area_mm2, diameter=WAFER_DIAMETER_MM):
    """Estimated whole dies per wafer, with a correction for the round edge."""
    r = diameter / 2
    n = math.pi * r**2 / die_area_mm2 - math.pi * diameter / math.sqrt(2 * die_area_mm2)
    return max(0, math.floor(n))


def poisson(die_area_mm2, defects_per_cm2):
    """Yield if defects land at random."""
    return math.exp(-die_area_mm2 / 100 * defects_per_cm2)


def murphy(die_area_mm2, defects_per_cm2):
    """Yield if defect density varies from place to place."""
    x = die_area_mm2 / 100 * defects_per_cm2
    return 1.0 if x == 0 else ((1 - math.exp(-x)) / x) ** 2


def defects_from_yield(die_area_mm2, yield_fraction):
    """Defects per cm2 implied by a yield, using the Poisson model."""
    return -math.log(yield_fraction) / (die_area_mm2 / 100)


def simulate(die_area_mm2, defects_per_cm2, dies=20_000, seed=1):
    """Monte Carlo check: scatter defects over dies and count the clean ones."""
    rng = random.Random(seed)
    hit = set()
    area_cm2 = dies * die_area_mm2 / 100
    # A Poisson process: exponential gaps between defects along the total area.
    position = rng.expovariate(defects_per_cm2) if defects_per_cm2 else area_cm2
    while position < area_cm2:
        hit.add(int(position / (die_area_mm2 / 100)))
        position += rng.expovariate(defects_per_cm2)
    return 1 - len(hit) / dies
