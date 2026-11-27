"""Core engine: which sets of kit values realise which targets, with exact arithmetic.
Values are integers in units of 0.1 ohm. A 'network' is 1..3 resistors:
  k=1: a            k=2: a+b, a||b
  k=3: a+b+c, a||b||c, (a+b)||c, (a||b)+c
Tolerance tol = p/q (Fraction); a network N realises target T iff |N - T| <= tol*T (exact rationals)."""
import itertools
from fractions import Fraction
import numpy as np

def networks(vals, k, mode):
    """Yield (num, den, members, formula) for all networks of up to k values (with repetition)."""
    for a in vals:
        yield a, 1, (a,), "{0}"
    if k >= 2:
        for a, b in itertools.combinations_with_replacement(vals, 2):
            if 's' in mode: yield a + b, 1, (a, b), "{0}+{1}"
            if 'p' in mode: yield a * b, a + b, (a, b), "{0}||{1}"
    if k >= 3:
        for a, b, c in itertools.combinations_with_replacement(vals, 3):
            if 's' in mode: yield a + b + c, 1, (a, b, c), "{0}+{1}+{2}"
            if 'p' in mode: yield a * b * c, a * b + a * c + b * c, (a, b, c), "{0}||{1}||{2}"
            if 's' in mode and 'p' in mode:
                for x, y, z in ((a, b, c), (a, c, b), (b, c, a)):
                    yield (x + y) * z, x + y + z, (x, y, z), "({0}+{1})||{2}"
                    yield x * y + z * (x + y), x + y, (x, y, z), "({0}||{1})+{2}"

def hits(num, den, targets_sorted, tol):
    """All targets T with |num/den - T| <= tol*T, exact."""
    p, q = tol.numerator, tol.denominator
    out = []
    v = num / den
    import bisect
    i = bisect.bisect_left(targets_sorted, v / (1 + p / q) * (1 - 1e-9))
    i = max(0, i - 1)
    while i < len(targets_sorted):
        T = targets_sorted[i]
        if T * (q - p) * den > num * q: break          # T(1-tol) > value
        if num * q <= T * (q + p) * den: out.append(T)  # value <= T(1+tol)
        i += 1
    return out
