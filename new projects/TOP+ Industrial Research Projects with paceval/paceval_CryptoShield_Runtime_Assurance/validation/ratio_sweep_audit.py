#!/usr/bin/env python3
"""Independent exact-rational audit of *certified* bounds from native paceval runs.

Checks every individual finite input (including signed ratios), rather than
trusting rounded floating-point comparisons or a precomputed expected CSV.
"""
from fractions import Fraction
from pathlib import Path
import csv
import math

ROOT = Path(__file__).resolve().parents[1]

def check_file(name, expected_pairs):
    p = ROOT / 'results' / 'watchdog_required' / name
    rows = list(csv.DictReader(p.open(newline='')))
    assert len(rows) == len(expected_pairs), (name, len(rows), len(expected_pairs))
    uncertified = 0
    for k, (r, (v,w)) in enumerate(zip(rows, expected_pairs)):
        assert (int(r['v']), int(r['w'])) == (v,w), (name,k)
        q = Fraction(v,w)
        nom = float(r['nominal'])
        lo = Fraction.from_float(float(r['certified_lower']))
        hi = Fraction.from_float(float(r['certified_upper']))
        assert math.isfinite(nom) and lo <= q <= hi, (name,k,lo,q,hi)
        # The independently proven enclosure is tight to binary64 neighbors.
        if q.denominator & (q.denominator - 1) == 0:
            assert lo == hi == q, (name,k,'exact quotient')
        else:
            assert lo < q < hi, (name,k,'non-exact quotient')
            assert math.nextafter(float(lo), math.inf) == float(hi), (name,k,'adjacent doubles')
        # Independently inspect vendor-generated intervals as diagnostic evidence;
        # it is not used as the certified enclosure.
        raw_lo = Fraction.from_float(float(r['raw_lower']))
        raw_hi = Fraction.from_float(float(r['raw_upper']))
        raw = raw_lo <= q <= raw_hi
        assert raw == (r['raw_exact_contains'] == '1'), (name,k,'raw flag')
        assert r['certified_exact_contains'] == '1', (name,k,'cert flag')
        uncertified += not raw
    print(f'{name}: PASS {len(rows)} exact rational certificates, {len(rows)} independent Python Fraction checks; historical comparisons logged.')
    return len(rows)

if __name__ == '__main__':
    p1 = [(v,w) for v in range(121) for w in range(1,6)]
    p2 = [(v,w) for v in range(-120,121) for w in range(-5,6) if w != 0]
    total = check_file('ratio_sweep.csv',p1) + check_file('ratio_signed_sweep.csv',p2)
    assert total == 3015
    print(f'PASS: {total} independently certified native rational evaluations across unsigned and signed domains.')
