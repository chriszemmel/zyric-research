"""Shared definitions for the minimal resistor kit experiment."""
from fractions import Fraction
E24 = [10,11,12,13,15,16,18,20,22,24,27,30,33,36,39,43,47,51,56,62,68,75,82,91]
E12 = E24[::2]
E6 = E24[::4]
DECADES = 7  # 1.0 ohm ... 9.1 Mohm
def values(series=E24, decades=DECADES):
    """All standard values, as integers in units of 0.1 ohm (10 -> 1.0 ohm)."""
    return [m * 10**d for d in range(decades) for m in series]
def fmt(v):
    """Format a value given in 0.1-ohm units, e.g. 47000 -> 4.7k."""
    ohm = Fraction(v, 10)
    for unit, scale in (("M", 10**6), ("k", 10**3), ("", 1)):
        if ohm >= scale:
            x = ohm / scale
            s = f"{float(x):g}"
            return s + unit if unit else s + "R"
    return f"{float(ohm):g}R"
