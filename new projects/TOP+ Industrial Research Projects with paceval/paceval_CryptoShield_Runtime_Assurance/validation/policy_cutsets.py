#!/usr/bin/env python3
"""Independent exact enumeration of abstract compromise and owner-outage cut sets.
This deliberately does not parse Bitcoin descriptors or claim enforceability.
"""
from __future__ import annotations
import csv, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
KEYS='CHLW'
COMP='CHLWS'

def paths(path):
    z=[]
    for line in Path(path).read_text().splitlines():
        x=line.partition('#')[0].strip()
        if x:
            role,activate,creds=x.split()
            z.append((role,int(activate),creds))
    return z

def minsets(universe, predicate):
    candidates=[]
    for n in range(1<<len(universe)):
        f=frozenset(v for i,v in enumerate(universe) if n&(1<<i))
        if predicate(f): candidates.append(f)
    return sorted([f for f in candidates if not any(x < f for x in candidates)], key=lambda s:(len(s),''.join(sorted(s))))

def all_sets(ps,t):
    def danger(c):
        eff=set(c)
        if 'S' in c: eff |= {'C','L'}
        return any(t>=a and all(k in eff for k in keys) for role,a,keys in ps)
    def outage(o):
        return not any(t>=a and all(k not in o for k in keys) for role,a,keys in ps)
    return minsets(COMP,danger),minsets(KEYS,outage)

def main():
    rows=[]; summary={}
    for name in ('baseline','watchdog_required'):
        ps=paths(ROOT/'data'/f'{name}.policy')
        summary[name]={}
        for t in (0,1,2):
            c,o=all_sets(ps,t)
            summary[name][str(t)]={'compromise':[''.join(x for x in COMP if x in s) or '(empty)' for s in c], 'owner_outage':[''.join(x for x in KEYS if x in s) or '(empty)' for s in o]}
            for kind,ss in (('compromise',c),('owner_outage',o)):
                for s in ss:
                    rows.append({'policy':name,'tick':t,'type':kind,'set':''.join(x for x in (COMP if kind=='compromise' else KEYS) if x in s) or '(empty)'})
    with (ROOT/'results'/'minimal_cutsets_v03.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['policy','tick','type','set']);w.writeheader();w.writerows(rows)
    (ROOT/'results'/'cutset_summary_v03.json').write_text(json.dumps(summary,indent=2)+'\n')
    # Closed-form independent expectations for mandatory-W: all compromise-path cuts include W
    for t,sets in summary['watchdog_required'].items():
        assert all('W' in s for s in sets['compromise']), (t,sets)
        assert 'W' in sets['owner_outage'], (t,sets)
    assert 'W' not in summary['baseline']['2']['compromise'][0] or len(summary['baseline']['2']['compromise'])>1
    print('Independent cut-set enumeration: PASS',len(rows),'minimal set records, six policy/time combinations')
    for name in summary:
        print(name,summary[name])

if __name__=='__main__':main()
