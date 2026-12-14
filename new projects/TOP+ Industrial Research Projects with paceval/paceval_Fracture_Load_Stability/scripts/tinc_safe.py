"""Validated TINC calculations and a conservative additive-block recovery path.

Important: splitting is ONLY allowed for sums of complete mathematical addends.
For all other expressions, an SDK TINC failure is reported, not concealed.
Partial TINC bounds are added with outward rounding. This protects the
summation in Python; the individual bounds remain subject to paceval TINC.
"""
from __future__ import annotations
import math
import re
from dataclasses import dataclass
from typing import Optional
import numpy as np


@dataclass
class TincResult:
    values: np.ndarray
    lower: np.ndarray
    upper: np.ndarray
    method: str
    pieces: int
    diagnostic: str = ''


def split_top_level_sum(expression: str):
    """Parse an additive *top-level* sum without altering enclosed addends.

    Only plus operators at parenthesis depth zero are split. A top-level
    subtraction is rejected: silently rewriting it can change error bounds.
    """
    depth = 0
    start = 0
    terms = []
    for i, c in enumerate(expression):
        if c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
            if depth < 0:
                raise ValueError('Unbalanced formula parentheses')
        elif depth == 0 and c in '+-' and i>0 and expression[i-1] in 'eE' and i+1<len(expression) and expression[i+1].isdigit():
            # Preserve a numeric exponent such as 1e+10 or 1e-10.
            continue
        elif depth == 0 and c == '+':
            if not expression[start:i].strip():
                raise ValueError('Empty additive term')
            terms.append(expression[start:i].strip())
            start = i + 1
        elif depth == 0 and c == '-':
            # Negative constants/exponents/expressions may not be split safely.
            raise ValueError('Top-level subtraction is not eligible for additive TINC recovery')
    if depth or not expression[start:].strip():
        raise ValueError('Malformed additive expression')
    terms.append(expression[start:].strip())
    return terms


def _outward_add(a, b, direction):
    z = a + b
    if not math.isfinite(z):
        raise ArithmeticError('Nonfinite partial interval sum')
    return math.nextafter(z, -math.inf if direction < 0 else math.inf)


def add_intervals_outward(lowers: np.ndarray, uppers: np.ndarray):
    """Outward-rounded sum of certified finite interval endpoints (terms, points)."""
    if lowers.ndim != 2 or lowers.shape != uppers.shape or not lowers.shape[0]:
        raise ValueError('Expected corresponding (pieces, points) arrays')
    if not (np.isfinite(lowers).all() and np.isfinite(uppers).all() and np.all(lowers <= uppers)):
        raise ValueError('Untrusted or nonfinite partial intervals')
    n = lowers.shape[1]
    lo = np.zeros(n)
    hi = np.zeros(n)
    for row in range(lowers.shape[0]):
        for col in range(n):
            lo[col] = _outward_add(float(lo[col]), float(lowers[row,col]), -1)
            hi[col] = _outward_add(float(hi[col]), float(uppers[row,col]), 1)
    return lo, hi


def evaluate_additive_tinc(engine, expression: str, variables: str, inputs,
                           max_terms_per_piece: int = 25,
                           force_split: bool = False) -> TincResult:
    """Check native whole-graph TINC first; recover with certified additive blocks.

    The sum is valid only when top-level terms represent an actual additive
    decomposition. This function will not invent bounds for general functions.
    """
    from engine import PacevalError
    x = np.asarray(inputs, dtype=np.float64)
    if x.ndim != 2 or not np.isfinite(x).all():
        raise ValueError('Inputs must be a finite two-dimensional array')
    whole_error = ''
    if not force_split:
        hs=[]
        try:
            hs = engine.create([expression], variables, tinc=True)
            vals, lo, hi = engine.batch(hs, x)
            return TincResult(vals[:,0], lo[:,0], hi[:,0], 'native_whole_expression', 1)
        except PacevalError as exc:
            whole_error = str(exc)
        finally:
            if hs: engine.drop(hs)
    terms = split_top_level_sum(expression)
    if len(terms) < 2:
        raise PacevalError(f'TINC whole expression failed and cannot split safely: {whole_error}')
    if max_terms_per_piece <= 0:
        raise ValueError('max_terms_per_piece must be positive')
    # Each complete term stays intact. A failed block is recursively subdivided.
    blocks = ['+'.join(terms[i:i+max_terms_per_piece])
              for i in range(0,len(terms),max_terms_per_piece)]
    solved=[]

    def solve(block):
        hs=[]
        try:
            hs=engine.create([block], variables, tinc=True)
            vals,lo,hi=engine.batch(hs,x)
            solved.append((vals[:,0].copy(),lo[:,0].copy(),hi[:,0].copy()))
            return
        except PacevalError as exc:
            msg = str(exc)
        finally:
            if hs: engine.drop(hs)
        component=split_top_level_sum(block)
        if len(component)<2:
            raise PacevalError(f'TINC atom failed; no trusted fallback: {msg}')
        half=len(component)//2
        solve('+'.join(component[:half]))
        solve('+'.join(component[half:]))
    for block in blocks:
        solve(block)
    values = np.asarray([math.fsum(float(part[0][i]) for part in solved) for i in range(len(x))])
    lo,hi=add_intervals_outward(np.array([part[1] for part in solved]),
                                np.array([part[2] for part in solved]))
    if not (np.isfinite(values).all() and np.all(lo<=values) and np.all(values<=hi)):
        raise PacevalError('Split TINC interval did not enclose nominal result')
    return TincResult(values,lo,hi,'native_split_additive_tinc_outward',len(solved),whole_error)
