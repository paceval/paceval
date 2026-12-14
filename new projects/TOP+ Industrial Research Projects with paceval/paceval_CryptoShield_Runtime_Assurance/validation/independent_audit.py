#!/usr/bin/env python3
"""Independent exact oracle over frozen C++/authentic paceval CSV output.
No paceval emulation is ever credited as engine execution.
"""
from __future__ import annotations
import csv, json, math, sys, hashlib
from fractions import Fraction
from pathlib import Path

ROOT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[1]

def paths(fname):
    out=[]
    for raw in (ROOT/'data'/fname).read_text().splitlines():
        x=raw.partition('#')[0].strip()
        if not x:continue
        role,tick,creds=x.split()
        assert role in ('normal','recovery') and tick in ('0','1','2')
        out.append((role,int(tick),creds))
    return out

def expected(policy,c,o,t,deadline,flags):
    comp={k:bool(c&(1<<i)) or (bool(c&16) and k in ('C','L')) for i,k in enumerate('CHLW')}
    avail={k:bool(o&(1<<i)) for i,k in enumerate('CHLW')}
    now=any(t>=activation and all(comp[k] for k in keys) for role,activation,keys in policy)
    future=any(t+2>=activation and all(comp[k] for k in keys) for role,activation,keys in policy)
    normal=any(role=='normal' and t>=activation and all(avail[k] for k in keys) for role,activation,keys in policy)
    recovery=any(role=='recovery' and t>=activation and all(avail[k] for k in keys) for role,activation,keys in policy)
    gate=all('W' in creds for _,_,creds in policy) and not future and deadline>5 and all(flags)
    return [int(now),int(future),int(normal),int(recovery),deadline-5,int(gate), 'HOLD' if not gate else 'APPROVE' if normal else 'RECOVER_REQUEST' if recovery else 'HOLD']

def verify_one(name,filename):
    policy=paths(filename)
    p=ROOT/'results'/name
    meta=json.loads((p/'execution_summary.json').read_text())
    assert meta['graph_count']==7 and meta['state_rows']==4608 and meta['negative_gate_flag_rows']==6
    assert meta['all_declared_paths_require_W']==all('W' in creds for _,_,creds in policy)
    formulas=list(csv.DictReader((p/'graph_manifest.csv').open()))
    assert len(formulas)==7 and all(row['tinc']=='1' for row in formulas)
    assert '(deadline-5)>0' in formulas[5]['expression']
    assert '((tick+2)>=' in formulas[1]['expression']
    assert '42/5' not in formulas[-1]['expression'] # ratio remains parameterized
    counts={'HOLD':0,'APPROVE':0,'RECOVER_REQUEST':0}
    n=0
    with (p/'states.csv').open(newline='') as f:
        reader=csv.DictReader(f)
        for row in reader:
            index=int(row['index']);assert index==n
            c=int(row['compromised_mask']) if index<4608 else 0
            owner=int(row['owner_mask'])
            flags=[int(row[x]) for x in ('auth','fresh','version','nonce','link','oracle')]
            got=[int(row[x]) for x in ('unsafe_now','unsafe_horizon','normal_available','recovery_available','slack','gate')]+[row['action']]
            want=expected(policy,c,owner,int(row['tick']),int(row['deadline']),flags)
            assert got==want,(name,index,got,want)
            lo=Fraction.from_float(float(row['ratio_raw_lower']))
            hi=Fraction.from_float(float(row['ratio_raw_upper']))
            gl=Fraction.from_float(float(row['ratio_certified_lower']))
            gh=Fraction.from_float(float(row['ratio_certified_upper']))
            exact=Fraction(42,5)
            assert gl<=exact<=gh
            # Vendor interval is tracked only for provenance, not accepted as a certificate.
            assert lo<=hi
            assert abs(float(row['ratio_certified_lower'])-8.4)<1e-14
            counts[row['action']]+=1
            n+=1
    assert n==4614
    assert meta['decisions']==counts
    assert meta['certified_ratio_intervals_verified']==4614
    print(f'{name}: PASS {n} independently rechecked state/action records; certified Fraction bounds; policy paths={policy} ; decisions={counts}')
    return counts

if __name__=='__main__':
    a=verify_one('baseline','baseline.policy')
    b=verify_one('watchdog_required','watchdog_required.policy')
    assert a!=b
    print('AUDIT PASS: original paceval data separately checked, baseline vs mandatory-W model distinguished')
