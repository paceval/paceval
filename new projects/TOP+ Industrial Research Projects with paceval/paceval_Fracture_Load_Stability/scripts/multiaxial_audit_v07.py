#!/usr/bin/env python3
"""V0.7 research extension: frozen V0.6 multi-axis identifiability audit.

This script replays *archived* FEM-derived six-axis compliances. It does NOT
solve a new FE problem, predict clinical strength or replace paceval with
native computation. If the licensed original runtime is supplied by the user,
it additionally compiles and evaluates genuine persistent paceval graphs and
compares their output to an independent Python/NumPy reference.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, math, os, sys
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODES = ('shear_x', 'shear_y', 'axial_z', 'bending_x', 'bending_y', 'torsion_z')
UNITS = ('N/mm', 'N/mm', 'N/mm', 'Nmm/rad', 'Nmm/rad', 'Nmm/rad')
# Purely illustrative, one-axis-at-a-time virtual test loads. Not gait or patient loads.
LOADS = (100.0, 100.0, 100.0, 1000.0, 1000.0, 1000.0)


def formulas():
    variables = [f'kA{i}' for i in range(6)] + [f'kB{i}' for i in range(6)] + ['vA', 'vB'] + [f'F{i}' for i in range(6)]
    expressions = []
    for i, mode in enumerate(MODES):
        expressions.append((f'ratio_{mode}', f'(kB{i}/kA{i})'))
    for model in ('A','B'):
        for i, mode in enumerate(MODES):
            expressions.append((f'energy_{model}_{mode}', f'((F{i}*F{i})/(2*k{model}{i}))'))
    expressions.append(('torsion_vtr_difference', '(vB-vA)'))
    # Dimensionless total spread in all five NON-torsional directions.
    spread='sqrt('+'+'.join(f'((kB{i}/kA{i}-1)^2)' for i in range(5))+')'
    expressions.append(('non_torsion_dimensionless_spread', spread))
    return variables,expressions


def reference(a,b):
    ka,kb=a['stiffness'],b['stiffness']
    if len(ka)!=6 or len(kb)!=6 or any(v<=0 or not math.isfinite(v) for v in ka+kb):
        raise ValueError('Six finite positive reciprocal-compliance values per model are required')
    ratios=[kb[i]/ka[i] for i in range(6)]
    energyA=[LOADS[i]**2/(2*ka[i]) for i in range(6)]
    energyB=[LOADS[i]**2/(2*kb[i]) for i in range(6)]
    spread=math.sqrt(sum((r-1)**2 for r in ratios[:5]))
    values=ratios+energyA+energyB+[b['VTR']-a['VTR'],spread]
    return dict(ratios=ratios,energies_A=energyA,energies_B=energyB,
                torsion_vtr_difference=b['VTR']-a['VTR'],non_torsion_dimensionless_spread=spread,
                output=values)


def audit(root:Path=ROOT,require_paceval:bool=False):
    cases=json.loads((root/'results/additional.json').read_text(encoding='utf-8'))['equal_torsion_cases']
    if len(cases)!=2: raise ValueError('Expected exactly two original archived equal-torsion models')
    a,b=cases
    r=reference(a,b)
    variables,expressions=formulas()
    graphdir=root/'audit_v07_functions'; graphdir.mkdir(parents=True,exist_ok=True)
    manifest=[]
    for name,formula in expressions:
        f=graphdir/(name+'.txt')
        f.write_text(formula+'\n',encoding='utf-8')
        manifest.append(dict(name=name,file=f.name,variables=variables,characters=len(formula),sha256=hashlib.sha256(f.read_bytes()).hexdigest(),paceval_evaluated=False,tinc_verified=False))
    sdk=dict(status='not_run',reason='PACEVAL_LIB is not configured; no native paceval evaluation was claimed')
    if require_paceval and not os.getenv('PACEVAL_LIB'):
        raise RuntimeError('PACEVAL_LIB must point to the original authorized libpaceval runtime')
    if os.getenv('PACEVAL_LIB'):
        sys.path.insert(0,str(root/'src'))
        from engine import Engine
        e=Engine(); handles=[]
        try:
            handles=e.create([formula for _,formula in expressions], ' '.join(variables))
            inputs=[*a['stiffness'],*b['stiffness'],a['VTR'],b['VTR'],*LOADS]
            out,low,hi=e.batch(handles,[inputs]);actual=out[0].tolist()
            deviations=[abs(x-y)/max(1.0,abs(y)) for x,y in zip(actual,r['output'])]
            maxerr=max(deviations)
            if not maxerr<1e-10: raise AssertionError(f'Native SDK differs from independent reference: {maxerr}')
            # TINC is a separately created computation-object mode; normal
            # graph evaluation does not prove validity of TINC bounds.
            tinc_handles=e.create([formula for _,formula in expressions], ' '.join(variables),tinc=True)
            try:
                tiv,tlo,thi=e.batch(tinc_handles,[inputs])
                inclusive=(tlo[0]<=r['output']) & (np.asarray(r['output'])<=thi[0])
                if not bool(np.all(inclusive)):
                    raise AssertionError('TINC did not enclose an independently computed reference for all 20 graphs')
                if not np.allclose(tiv[0],r['output'],rtol=1e-10,atol=1e-12):
                    raise AssertionError('TINC nominal values and independent reference differ')
                sdk=dict(status='run_verified',sdk_version=e.version,library_sha256=e.library_sha256,
                         graphs=len(expressions),graph_point_evaluations=len(expressions),
                         tinc_graphs=len(expressions),tinc_reference_enclosed=int(np.sum(inclusive)),
                         max_scaled_difference=maxerr)
                for m in manifest:
                    m['paceval_evaluated']=True
                    m['tinc_verified']=True
            finally:
                e.drop(tinc_handles)
        finally:
            if handles:e.drop(handles)
            e.close()
    (graphdir/'manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    outdir=root/'results';outdir.mkdir(parents=True,exist_ok=True)
    with (outdir/'multiaxial_audit_v07.csv').open('w',newline='',encoding='utf-8') as fp:
        w=csv.writer(fp)
        w.writerow(['mode','unit','k_A','k_B','B_to_A_ratio','B_relative_change_percent','single_axis_load','load_unit','energy_A','energy_B','evidence'])
        for i,mode in enumerate(MODES):
            w.writerow([mode,UNITS[i],a['stiffness'][i],b['stiffness'][i],r['ratios'][i],100*(r['ratios'][i]-1),LOADS[i],'N' if i<3 else 'Nmm',r['energies_A'][i],r['energies_B'][i],'RUN-ARCHIVED input + RUN-RELEASE Python derived'])
    report=dict(project='Fracture Load Stability - Research Extension V0.7',release_date='2026-12-14',
                evidence=['RUN-ARCHIVED original V0.6 six stiffness values', 'RUN-RELEASE native-independent arithmetic for ratios and one-axis energy'],
                label='nonclinical research only; NOT failure or safe load',
                original_model_cases=cases,mode_names=list(MODES),mode_units=list(UNITS),
                single_axis_loads=list(LOADS),load_units=['N']*3+['Nmm']*3,
                six_ratios_B_to_A=r['ratios'],relative_change_percent=[100*(v-1) for v in r['ratios']],
                single_axis_energy_A_Nmm=r['energies_A'],single_axis_energy_B_Nmm=r['energies_B'],
                torsion_VTR_abs_difference=r['torsion_vtr_difference'],non_torsion_dimensionless_spread=r['non_torsion_dimensionless_spread'],
                note='k_j = 1/C_jj; energies 0.5*F_j^2*C_jj are valid separately for single nonzero axis with remaining reaction loads zero. Do not add these to obtain true simultaneous mixed-load energy without C off-diagonal terms.',
                sdk=sdk)
    (outdir/'multiaxial_audit_v07.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    return report


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--require-paceval',action='store_true',help='Fail unless PACEVAL_LIB is configured and real native graphs can execute')
    args=cli.parse_args()
    report=audit(require_paceval=args.require_paceval)
    print('V0.7 independent audit complete. paceval status:',report['sdk']['status'])
    print('B/A stiffness ratios:',[round(v,5) for v in report['six_ratios_B_to_A']])
    print('Non-torsion dimensionless spread:',report['non_torsion_dimensionless_spread'])
