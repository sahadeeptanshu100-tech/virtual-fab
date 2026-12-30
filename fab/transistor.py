"""Why did transistors go 3D?

Drive current rises with the width of channel the gate touches.
Standing the channel up (FinFET) or stacking sheets (gate-all-around)
fits more gated width into the same strip of wafer.
"""


def finfet_width(fins, fin_height, fin_width):
    """The gate touches two sides and the top of each fin (nm)."""
    return fins * (2 * fin_height + fin_width)


def gaa_width(sheets, sheet_width, sheet_thickness):
    """The gate touches all four sides of each sheet (nm)."""
    return sheets * 2 * (sheet_width + sheet_thickness)


def gain_over_flat(gated_width, footprint):
    """Gated width divided by the wafer width used. A flat device scores 1."""
    return gated_width / footprint
