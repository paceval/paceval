"""Second iteration of value-of-information experiment with heterogeneous payoffs.
Separate controlled experiment, not evidence of an LLM or real procurement gain.
"""
import argparse,csv,json
from pathlib import Path
import numpy as np
from pece.native import Native,reference
from pece.core import *
from dataclasses import replace
from examples.run_demo import demo_state
from examples.experiment import top

def run(e,n,seed,regime):
 rng=np.random.default_rng(seed);y=rng.integers(0,2,n);r=rng.integers(60,91,n);lo=r-5;hi=r+5;actual=r/100 if regime=='calibrated' else np.full(n,.53);d=2*(np.where(rng.random((n,3))<actual[:,None],y[:,None],1-y[:,None])).sum(1)-3
 benefit=rng.integers(10000,500001,n);loss=rng.integers(10000,500001,n);cost=rng.integers(500,10001,n);extra=np.where(rng.random(n)<.95,y,1-y)*2-1
 S=[replace(demo_state(),d=int(d[i]),lo=int(lo[i]),hi=int(hi[i])) for i in range(n)];rows=[row(s) for s in S];o=e.evaluate(rows);np.testing.assert_allclose(o,reference(rows),atol=2e-8,rtol=2e-12);p0=o[0];p1=o[1];lower=np.minimum(p0,p1);base=np.array([ppm_floor(bounds(s)[0])>=950000 for s in S]);assert np.array_equal(base,lower>=.95)
 ok={};conditional={}
 for a in (1,-1):
  rr=[row(s,a=a) for s in S];o2=e.evaluate(rr);np.testing.assert_allclose(o2,reference(rr),atol=2e-8,rtol=2e-12);ok[a]=np.array([ppm_floor(bounds(s,1,a)[0])>=950000 for s in S]);conditional[a]=o2[:2]
 # expected incremental net utility for one query given that initial gate has not passed.
 # No realized signal or label is used for scoring.
 gains=[]
 for endpoint,p in enumerate((p0,p1)):
  rr=[]
  for a in (1,-1):
   rr.extend(row(s,prob=float(conditional[a][endpoint,i]),benefit=int(benefit[i]) if ok[a][i] else 0,loss=int(loss[i]) if ok[a][i] else 0) for i,s in enumerate(S))
  o3=e.evaluate(rr);np.testing.assert_allclose(o3,reference(rr),atol=2e-8,rtol=2e-12);g=(.05+.9*p)*o3[9,:n]+(.95-.9*p)*o3[9,n:]-cost;direct=ok[1]*(.95*p*benefit-.05*(1-p)*loss)+ok[-1]*(.05*p*benefit-.95*(1-p)*loss)-cost;np.testing.assert_allclose(g,direct,atol=2e-8,rtol=2e-12);gains.append(g)
 score=np.minimum(*gains);eligible=~base&(ok[1]|ok[-1]);k=min(int(.1*n),int(eligible.sum()),int((eligible&(score>0)).sum()));records=[]
 for name,priority in [('random',rng.random(n)),('uncertainty',-abs((p0+p1)/2-.5)),('utility',score)]:
  q=top(priority,eligible,k);go=q&np.where(extra==1,ok[1],ok[-1]);net=int((go*np.where(y==1,benefit,-loss)-q*cost).sum());wrong=int((go&(y==0)).sum());records.append(dict(seed=seed,regime=regime,method=name,n=n,query_count=int(q.sum()),additional_accept=int(go.sum()),wrong=wrong,net_utility_cents=net,net_per_query_cents=net/k if k else None))
 return records

def main():
 p=argparse.ArgumentParser();p.add_argument('--lib',required=True);p.add_argument('--out',default='results/active_utility.csv');p.add_argument('--n',type=int,default=12000);a=p.parse_args();rows=[]
 with Native(a.lib) as e:
  for seed in (12013,12014,12015):
   for regime in ('calibrated','miscalibrated'):rows+=run(e,a.n,seed,regime)
  meta={'native_outputs':e.outputs,'batch_calls':e.calls,'library_sha256':e.sha,'version':e.version,'n':a.n,'seeds':[12013,12014,12015]}
 with open(a.out,'w',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
 Path(a.out).with_suffix('.json').write_text(json.dumps(meta,indent=2));print(json.dumps(meta,indent=2))
if __name__=='__main__':main()
