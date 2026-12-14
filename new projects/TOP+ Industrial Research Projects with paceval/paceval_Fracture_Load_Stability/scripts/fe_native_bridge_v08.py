#!/usr/bin/env python3
"""A NEW small synthetic FE equilibrium, with TWO genuine paceval energy graphs.

This separate case does not change or impersonate the archived A/B models.
The host (SciPy) solves the FE system; paceval genuinely evaluates the frozen
6-DOF displacement-energy and full 6-DOF mixed-load-compliance energy graphs.
Both have TINC enabled and are checked with independent matrix arithmetic.
"""
from __future__ import annotations
import hashlib
import json
import os
import sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
sys.path.insert(0,str(ROOT))
from benchmark import Mesh
from engine import Engine
from scripts.tinc_safe import evaluate_additive_tinc


def quadratic_graph(matrix, names):
    if np.shape(matrix)!=(6,6) or len(names)!=6:
        raise ValueError('Expected symmetric 6x6 matrix and its six variables')
    if not np.allclose(matrix,np.asarray(matrix).T,atol=1e-10,rtol=1e-12):
        raise ValueError('Matrix not symmetric')
    terms=[f'({float(matrix[i,j])*(.5 if i==j else 1):.17g})*{names[i]}*{names[j]}'
           for i in range(6) for j in range(i,6)]
    return '+'.join(f'({t})' for t in terms)


def main():
    if not os.environ.get('PACEVAL_LIB'):
        raise RuntimeError('Authorized original paceval library required')
    alpha=float(json.loads((ROOT/'results/summary.json').read_text())['alpha'])
    m=Mesh(12,2,12,gap_mm=10,hard_fraction=.5,graded=False)
    E=m.material(alpha,1.0,5.0,625.0)
    K,C,U,residual=m.solve(E)
    if residual>1e-8 or not np.all(np.linalg.eigvalsh(K)>0) or not np.all(np.linalg.eigvalsh(C)>0):
        raise AssertionError('Invalid or non-SPD synthetic reduced FE mechanical solution')
    namesq=['ux','uy','uz','rx','ry','rz']
    namesF=['Fx','Fy','Fz','Mx','My','Mz']
    formulas={'mixed_load_synthetic_condensed_energy':(quadratic_graph(K,namesq),namesq),
              'mixed_load_synthetic_compliance_energy':(quadratic_graph(C,namesF),namesF)}
    folder=ROOT/'audit_v08_functions';folder.mkdir(exist_ok=True)
    manif=[]
    for key,(expr,names) in formulas.items():
        file=folder/(key+'.txt');file.write_text(expr+'\n',encoding='ascii')
        manif.append(dict(file=file.name,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
                          characters=len(expr),variables=names,tinc_verified=True))
    # Match each q to its corresponding F = K*q, so both formulae can be
    # compared for the SAME mechanical state, including cross-axis coupling.
    applied=np.array([120.,-60.,80.,900.,-600.,500.])
    rng=np.random.default_rng(20261214)
    loads=np.vstack([applied,np.zeros(6),rng.normal(size=(6,6))*[110,110,110,800,800,800]])
    q=(C@loads.T).T
    sdk=Engine()
    try:
        qexpr='mixed_load_synthetic_condensed_energy'
        fexpr='mixed_load_synthetic_compliance_energy'
        nq=evaluate_additive_tinc(sdk,formulas[qexpr][0],' '.join(namesq),q)
        nF=evaluate_additive_tinc(sdk,formulas[fexpr][0],' '.join(namesF),loads)
        eq=np.einsum('ni,ij,nj->n',q,K,q)*.5
        ef=np.einsum('ni,ij,nj->n',loads,C,loads)*.5
        if not np.allclose(eq,ef,rtol=1e-12,atol=1e-9):
            raise AssertionError('Independent force/displacement energy identity failed')
        checks={}
        for label,result,reference in [('displacement_energy',nq,eq),('force_compliance_energy',nF,ef)]:
            inclusion=(result.lower<=reference)&(reference<=result.upper)
            if not np.all(inclusion):
                raise AssertionError(f'Native TINC failed to contain FE energy: {label}')
            error=np.max(np.abs(result.values-reference)/np.maximum(1,np.abs(reference)))
            if not error<1e-10:
                raise AssertionError(f'Native paceval differed from mechanical reference: {label}')
            checks[label]=dict(mode=result.method,reference_points=len(reference),
                               reference_enclosed=int(np.sum(inclusion)),max_scaled_numerical_difference=float(error))
        exact=float(ef[0])
        diagonal_only=float(.5*np.dot(applied*applied,np.diag(C)))
        r=dict(release='V0.8',experiment='NEW_RUN_SMALL_SYNTHETIC_FE_PLUS_AUTHENTIC_PACEVAL',
               clinical_status='not for patient decisions',mechanical_model='linear isotropic FE, idealized annular tube',
               mesh_tetrahedra=int(len(m.t)),mechanical_residual=float(residual),alpha_from_archived_group_fit=alpha,
               test_material=dict(Esoft_MPa=5,cutoff_mgHA_cm3=625,beta=1),
               reduced_stiffness_Kred=K.tolist(),full_compliance_C=C.tolist(),
               mixed_test_load_N_Nmm=applied.tolist(),generalized_displacement=q[0].tolist(),
               mixed_load_energy_Nmm_from_compliance=exact,
               mixed_load_energy_Nmm_from_stiffness=float(eq[0]),
               diagonal_only_energy_Nmm=diagonal_only,cross_term_energy_Nmm=exact-diagonal_only,
               formulas=manif,sdk_version=sdk.version,library_sha256=sdk.library_sha256,
               native_verified=checks,
               limits='Single small synthetic geometry. No matched A/B off-diagonal compliance, no physical density-scale validation, no failure prediction.')
        (ROOT/'results/mixed_load_small_mesh_v08.json').write_text(json.dumps(r,indent=2)+'\n')
        (folder/'manifest.json').write_text(json.dumps(dict(formulas=manif),indent=2)+'\n')
        print(json.dumps({k:r[k] for k in ('experiment','mesh_tetrahedra','mixed_load_energy_Nmm_from_compliance',
                        'mixed_load_energy_Nmm_from_stiffness','diagonal_only_energy_Nmm','cross_term_energy_Nmm','native_verified')},indent=2))
        return r
    finally:
        sdk.close()

if __name__=='__main__':main()
