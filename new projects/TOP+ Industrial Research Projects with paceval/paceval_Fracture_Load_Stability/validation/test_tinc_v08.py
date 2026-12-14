"""Mechanical and fail-closed regression tests for TINC integration."""
from __future__ import annotations
import os
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from engine import PacevalError
from scripts.tinc_safe import split_top_level_sum, add_intervals_outward, evaluate_additive_tinc


class FakeSDK:
    """Simulate a whole-graph SDK failure to verify exact recovery behavior."""
    def __init__(self):
        self.created=[]
    def create(self,expressions,variables,tinc=False):
        self.created.append(expressions[0])
        if not tinc: raise AssertionError('Non-TINC recovery forbidden')
        if len(split_top_level_sum(expressions[0]))>2:
            raise PacevalError('simulated recoverable native arithmetic problem')
        return [expressions[0]]
    def batch(self,handles,x):
        expression=handles[0]
        # Reference only for isolated fake arithmetic in the unit test, never a production SDK fallback.
        from decimal import Decimal
        values=np.array([sum(float(Decimal(t.strip('() '))) for t in split_top_level_sum(expression)) for v in x])
        return values[:,None],np.nextafter(values[:,None],-np.inf),np.nextafter(values[:,None],np.inf)
    def drop(self,hs):pass

class TestTincV08(unittest.TestCase):
    def test_only_exact_top_level_addends(self):
        self.assertEqual(split_top_level_sum('(x+y)+(x*y)+(3*x)'),['(x+y)','(x*y)','(3*x)'])
        self.assertEqual(split_top_level_sum('1e+10+2e-10'),['1e+10','2e-10'])
        with self.assertRaises(ValueError):split_top_level_sum('(x+y)-(x*y)')
        with self.assertRaises(ValueError):split_top_level_sum('(x+y')
    def test_outward_recombination(self):
        lo,hi=add_intervals_outward(np.array([[.1,.1],[.2,-.2]]),np.array([[.1,.1],[.2,-.2]]))
        self.assertLessEqual(lo[0],.3)
        self.assertGreaterEqual(hi[0],.3)
        self.assertLessEqual(lo[1],-.1)
        self.assertGreaterEqual(hi[1],-.1)
    def test_untrusted_partial_interval_rejected(self):
        with self.assertRaises(ValueError):add_intervals_outward(np.array([[2.]]),np.array([[1.]]))
        with self.assertRaises(ValueError):add_intervals_outward(np.array([[np.inf]]),np.array([[np.inf]]))
    def test_recover_only_additive(self):
        e=FakeSDK()
        r=evaluate_additive_tinc(e,'(1)+(2)+(3)+(4)+(5)','x',np.array([[0.],[1.]]))
        self.assertEqual(r.method,'native_split_additive_tinc_outward')
        self.assertEqual(r.pieces,3)
        self.assertTrue(np.all(r.lower <= 15))
        self.assertTrue(np.all(r.upper >= 15))
    def test_unsplittable_failure_stays_failure(self):
        # Even recursive splitting cannot bypass an error in an atomic addend.
        class AlwaysBroken(FakeSDK):
            def create(self,*args,**kwargs):raise PacevalError('native arithmetic failure')
        with self.assertRaises(PacevalError):
            evaluate_additive_tinc(AlwaysBroken(),'(1)+(2)+(3)','x',[[1.]])
    def test_nan_rejected(self):
        with self.assertRaises(ValueError):evaluate_additive_tinc(FakeSDK(),'(1)+(2)','x',[[float('nan')]])

if __name__=='__main__':unittest.main()
