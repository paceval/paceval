#!/usr/bin/env python3
"""Original-SDK TINC regression suite; exports only numerical and audit evidence.

This never uses Python to impersonate an SDK result. The independent Python
sum is an oracle to check whether the returned SDK intervals cover a reference
computed from the same decimal coefficients at the chosen input points.
"""
from __future__ import annotations
import hashlib
import json
import math
import os
import re
import sys
from pathlib import Path

import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
sys.path.insert(0,str(ROOT))
from engine import Engine, PacevalError
from scripts.tinc_safe import evaluate_additive_tinc, split_top_level_sum


def main():
    if not os.environ.get('PACEVAL_LIB'):
        raise RuntimeError('Original paceval required: export PACEVAL_LIB=/absolute/path/to/authorized.so')
    expression=(ROOT/'functions/selected_energy_0000.txt').read_text(encoding='ascii').strip()
    terms=re.findall(r'\(([-+0-9.eE]+)\)\*(u[xyz]|r[xyz])\*(u[xyz]|r[xyz])',expression)
    if len(terms) != 4200 or len(split_top_level_sum(expression)) != 200:
        raise AssertionError('The selected expression was modified or cannot be split as documented')
    variables='ux uy uz rx ry rz'
    names=variables.split()
    # Deterministic random and structured inputs, including zero and sign changes.
    rng=np.random.default_rng(42)
    x=np.vstack((rng.normal(size=(8,6))*[.03,.03,.03,.002,.002,.002],
                 np.zeros((1,6)),
                 np.diag([.01,-.01,.02,-.002,.002,-.001]),
                 [[-.03,.025,-.015,.002,-.001,.003]]))
    assert len(x)==16
    reference=np.array([math.fsum(float(c)*float(row[names.index(a)])*float(row[names.index(b)])
                                  for c,a,b in terms) for row in x])
    engine=Engine()
    try:
        whole=evaluate_additive_tinc(engine,expression,variables,x)
        split=evaluate_additive_tinc(engine,expression,variables,x,max_terms_per_piece=25,force_split=True)
        comparisons={}
        for label,result in [('whole',whole),('split',split)]:
            inclusion=(result.lower<=reference)&(reference<=result.upper)
            if not np.all(inclusion):
                raise AssertionError(f'Native TINC {label} failed to enclose independent reference at indices {np.where(~inclusion)[0].tolist()}')
            scaled_error=np.abs(result.values-reference)/np.maximum(1,np.abs(reference))
            if not np.max(scaled_error)<1e-10:
                raise AssertionError(f'Native TINC {label} nominal results differ from reference')
            comparisons[label]=dict(status='verified',method=result.method,parts=result.pieces,
                                    cases=len(x),reference_enclosed=int(np.sum(inclusion)),
                                    max_scaled_numerical_difference=float(np.max(scaled_error)),
                                    max_interval_span=float(np.max(result.upper-result.lower)))
        if not (np.all(split.lower <= whole.values) and np.all(whole.values <= split.upper)):
            raise AssertionError('Independent full-graph nominal result falls outside split TINC bounds')
        # Representative further historical FE blocks from both original
        # graph families; they are physically derived, not arbitrary stress
        # strings. Native TINC is independently checked in each case.
        extra=[]
        for fname in ['energy_0000.txt','energy_0010.txt','energy_0035.txt','selected_energy_0013.txt']:
            expr=(ROOT/'functions'/fname).read_text(encoding='ascii').strip()
            tms=re.findall(r'\(([-+0-9.eE]+)\)\*(u[xyz]|r[xyz])\*(u[xyz]|r[xyz])',expr)
            if len(tms)!=4200:
                raise AssertionError(f'Unexpected archived graph structure: {fname}')
            v=evaluate_additive_tinc(engine,expr,variables,x[:8],max_terms_per_piece=25)
            target=np.array([math.fsum(float(c)*float(row[names.index(a)])*float(row[names.index(b)])
                                       for c,a,b in tms) for row in x[:8]])
            enclosed=(v.lower<=target)&(target<=v.upper)
            if not bool(np.all(enclosed)):
                raise AssertionError(f'Additional native TINC test failed: {fname}')
            extra.append(dict(file=fname,formula_sha256=hashlib.sha256(expr.encode()).hexdigest(),
                              characters=len(expr),method=v.method,inputs=len(target),
                              reference_enclosed=int(np.sum(enclosed))))
        # Arithmetic domain errors are not "repaired" by dishonest zero-width intervals.
        blocked={}
        for formula,row in [('sqrt(x)',[[-1.0]]),('1/(x-x)',[[1.0]])]:
            hs=engine.create([formula],'x',True)
            try:
                try:
                    engine.batch(hs,row)
                except PacevalError as exc:
                    blocked[formula]=dict(status='rejected_as_expected',diagnostics=str(exc)[:280])
                else:
                    raise AssertionError(f'Invalid numerical domain was accepted for {formula}')
            finally:
                engine.drop(hs)
        try:
            hs=engine.create(['x+1'],'x',True)
            try:
                engine.batch(hs,[[float('nan')]])
            finally:
                engine.drop(hs)
        except ValueError:
            blocked['NaN input']=dict(status='rejected_as_expected')
        else:
            raise AssertionError('Nonfinite input not rejected')
        report=dict(project='Fracture Load Stability',release='V0.8',date='2026-12-14',
                    sdk_origin='user-supplied original shared library',sdk_version=engine.version,
                    library_sha256=engine.library_sha256,formula_sha256=hashlib.sha256(expression.encode()).hexdigest(),
                    formula_characters=len(expression),analytic_terms=len(terms),
                    numerical_checks=comparisons,additional_fe_block_checks=extra,fail_closed_cases=blocked,
                    certification_scope='SDK TINC intervals for finite fixed input points only; no FE solver or biological uncertainty coverage',
                    clinical_clearance='none')
        path=ROOT/'results/tinc_validation_v08.json'
        path.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        print(json.dumps({k:v for k,v in report.items() if k not in ('sdk_version','fail_closed_cases')},indent=2))
        return report
    finally:
        engine.close()


if __name__=='__main__':
    main()
