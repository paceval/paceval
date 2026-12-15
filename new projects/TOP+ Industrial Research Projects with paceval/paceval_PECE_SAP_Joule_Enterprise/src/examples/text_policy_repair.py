"""Derive a complete feasible integer quantity interval for each snapshot.
For this grammar, certify structural affinity in q before endpoint reasoning.
The result is a quantitative repair, never an authorization or order.
"""
import argparse,json,ast
from pathlib import Path
import numpy as np
from pece.text_policy import *
from pece.native import Native

def degree(n):
 if isinstance(n,ast.Constant):return 0
 if isinstance(n,ast.Name):return int(n.id=='q')
 a,b=degree(n.left),degree(n.right)
 return a+b if isinstance(n.op,ast.Mult) else max(a,b)

def main():
 p=argparse.ArgumentParser();p.add_argument('--lib',required=True);p.add_argument('--out',default='results/enterprise');a=p.parse_args();out=Path(a.out)
 pack=json.loads(Path('data/policies/procurement_v3.json').read_text());trees=validate(pack)
 if any(degree(t)>1 for t in trees):raise ValueError('non-affine quantity rule')
 rows=np.load(out/'snapshots.npy');orig=np.load(out/'margins_v3.npy');n=len(rows);q=rows[:,0];lo=np.ones(n,dtype=np.int64);hi=q.copy();impossible=np.zeros(n,dtype=bool)
 at1=rows.copy();at1[:,0]=1;at2=at1.copy();at2[:,0]=2
 y1,y2=batch_exact(pack,at1),batch_exact(pack,at2);slope=y2-y1;intercept=y1-slope
 # For a*q+b >=0: a>0 implies q>=ceil(-b/a), a<0 implies q<=floor(b/-a).
 for aa,bb in zip(slope,intercept):
  pos=aa>0;neg=aa<0;zero=aa==0
  lo[pos]=np.maximum(lo[pos],-np.floor_divide(bb[pos],aa[pos]));hi[neg]=np.minimum(hi[neg],np.floor_divide(bb[neg],-aa[neg]));impossible|=zero&(bb<0)
 feasible=(lo<=hi)&~impossible;original_ok=np.all(orig>=0,axis=0);assert np.all(~original_ok|feasible);repaired=feasible&~original_ok
 # Choose largest feasible quantity <= proposed q; verify all feasible candidates and the adjacent infeasible candidate.
 cand=rows[feasible].copy();cand[:,0]=hi[feasible];nextrows=rows[repaired].copy();nextrows[:,0]=hi[repaired]+1
 with Native(a.lib,[r['expr'] for r in pack['rules']],VARS) as en:
  ref=batch_exact(pack,cand);r=en.evaluate(cand);assert np.array_equal(r,ref) and np.all(r>=0)
  outputs=r.size
  if len(nextrows):
   ref=batch_exact(pack,nextrows);r=en.evaluate(nextrows);assert np.array_equal(r,ref) and np.all(np.any(r<0,axis=0));outputs+=r.size
 # Independently brute-force a deterministic subset of 24 cases, including no solution and repairs.
 sample=np.concatenate([np.flatnonzero(repaired)[:12],np.flatnonzero(~feasible)[:6],np.flatnonzero(original_ok)[:6]])
 for i in sample:
  candidates=np.repeat(rows[i:i+1],int(q[i]),axis=0);candidates[:,0]=np.arange(1,q[i]+1);ok=np.flatnonzero(np.all(batch_exact(pack,candidates)>=0,axis=0));assert bool(len(ok))==bool(feasible[i]);assert not len(ok) or int(ok[-1]+1)==hi[i]
 np.savez_compressed(out/'repair_intervals.npz',lower=lo,upper=hi,feasible=feasible,original_ok=original_ok,repaired=repaired)
 result=dict(snapshots=n,original_quantitatively_eligible=int(original_ok.sum()),additional_repairable=int(repaired.sum()),quantitatively_eligible_after_repair=int(feasible.sum()),no_feasible_downward_quantity=int((~feasible).sum()),native_outputs=int(outputs),brute_force_cases=len(sample),original_quantity_total=int(q[feasible].sum()),repaired_quantity_total=int(hi[feasible].sum()),all_repaired_and_boundary_checks_exact=True,all_rules_structurally_affine_in_q=True)
 (out/'repair_report.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
