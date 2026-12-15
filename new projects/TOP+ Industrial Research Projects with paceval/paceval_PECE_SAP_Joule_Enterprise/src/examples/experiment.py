"""Synthetic, controlled ablation; not a real LLM benchmark. Run with native SDK."""
import argparse,csv,json,math,platform,sys,time,os
from pathlib import Path
from dataclasses import replace
import numpy as np
from pece.native import Native,reference
from pece.core import *
from pece.oracle import replay_result
from examples.run_demo import demo_state

def metric(mask,wrong,extra=None):
 n=len(mask);a=int(mask.sum());w=int((mask&wrong).sum());p=w/a if a else None
 return dict(n=n,accepted=a,wrong=w,coverage=a/n,risk=p,wrong_per_case=w/n,query_count=int(extra.sum()) if extra is not None else 0)
def top(score,eligible,k):
 ix=np.flatnonzero(eligible);ix=ix[np.argsort(-score[ix],kind='stable')[:k]];out=np.zeros(len(score),bool);out[ix]=True;return out

def generate(n,seed,regime):
 rng=np.random.default_rng(seed);y=rng.integers(0,2,n); rtrue=.8 if regime!='bad_evidence' else .58; cue_acc=.95 if regime=='nominal' else .55
 signals=np.where(rng.random((n,5))<rtrue,y[:,None],1-y[:,None]);d=2*signals.sum(axis=1)-5
 cue=np.where(rng.random(n)<cue_acc,y,1-y);logit=d*np.log(4)+(2*cue-1)*np.log(19);conf=1/(1+np.exp(-logit));claim=(conf>=.5).astype(int);conf=np.maximum(conf,1-conf)
 q=rng.integers(300,1201,n);pmax=rng.integers(8500,11501,n);budget=rng.integers(5_000_000,13_000_001,n);cap=rng.integers(500,1501,n);auth=rng.random(n)>.04;supplier=rng.random(n)>.08
 # True max price equals declared bound in this controlled test. Independent observed additional evidence.
 extra=np.where(rng.random(n)<.95,y,1-y)*2-1
 s0=demo_state();states=[replace(s0,d=int(d[i]),lo=75,hi=85,budget=int(budget[i]),cap=int(cap[i]),pmax=int(pmax[i]),authorized=bool(auth[i]),supplier_ok=bool(supplier[i])) for i in range(n)]
 return rng,y,claim,conf,q,extra,states

def run(e,n,seed,regime):
 rng,y,claim,conf,q,extra,S=generate(n,seed,regime);rows=[row(s,int(q[i])) for i,s in enumerate(S)];out=e.evaluate(rows);ref=reference(rows);np.testing.assert_allclose(out,ref,rtol=2e-12,atol=2e-8);delta=float(np.max(np.abs(out-ref)))
 # Native posterior bounds, independently verified against exact likelihood for every case.
 lower=np.min(out[:2],axis=0);upper=np.max(out[:2],axis=0);ans=np.where(claim==1,lower,1-upper)
 exact_ans=np.array([ppm_floor(bounds(s,int(claim[i]))[0])/PPM for i,s in enumerate(S)]);assert np.max(np.abs(ans-exact_ans))<=1.00001e-6
 wrong=claim!=y;ansmask=exact_ans>=.95; allmask=np.ones(n,bool);matched=top(conf,allmask,int(ansmask.sum()));records=[]
 def add(domain,name,mask,wrong,queried=None):records.append(dict(seed=seed,regime=regime,domain=domain,method=name,**metric(mask,wrong,queried)))
 add('answer','forced',allmask,wrong);add('answer','confidence_matched',matched,wrong);add('answer','epistemic',ansmask,wrong)
 # Evaluate BUY requests for every case; correctness means latent business need AND all hard constraints.
 # LLM proposes buying in all requests; no implied actual language generation.
 hard=np.array([s.authorized and s.supplier_ok for s in S]);business=hard&(out[3]>=0)&(out[4]>=0)&(out[5]>=0)
 good_evidence=np.array([ppm_floor(bounds(s)[0])>=950000 for s in S]);invalid=(y==0)|~business
 add('action','uncontrolled',allmask,invalid);add('action','epistemic_only',good_evidence,invalid);add('action','action_only',business,invalid);add('action','joint',business&good_evidence,invalid)
 results=[exact(s,Proposal('BUY',int(q[i]),1,int(conf[i]*PPM)),1000) for i,s in enumerate(S)]
 assert np.array_equal(np.array([r['decision']=='EXECUTE' for r in results]),business&good_evidence)
 # Counterfactual optimization: independently compute new quantities; native re-evaluation before acceptance.
 aq=np.array([r['alternative_qty'] if not business[i] else q[i] for i,r in enumerate(results)]);o2=e.evaluate([row(s,int(aq[i])) for i,s in enumerate(S)]);biz2=hard&(o2[3]>=0)&(o2[4]>=0)&(o2[5]>=0)&(aq>0);new_invalid=(y==0)|~biz2
 add('action','joint_replan',biz2&good_evidence,new_invalid)
 # Active acquisition, fixed budget, only before observation; score expected chance to unlock at worst endpoint.
 pplus=[]; pminus=[]
 for a in (1,-1):
  oa=e.evaluate([row(s,int(aq[i]),a=a) for i,s in enumerate(S)]);ok=np.array([ppm_floor(bounds(s,1,a)[0])>=950000 for s in S]);assert np.max(np.abs(np.min(oa[:2],axis=0)-np.array([float(bounds(s,1,a)[0]) for s in S])))<1e-10
  (pplus if a==1 else pminus).extend(ok.tolist())
 plus=np.array(pplus,bool);minus=np.array(pminus,bool);elig=biz2&~good_evidence&(plus|minus)
 # Robust endpoint proxy for expected grant probability; no extra signal observed yet.
 ep0=.05+.9*lower;ep1=.05+.9*upper;score=np.minimum(ep0*plus+(1-ep0)*minus,ep1*plus+(1-ep1)*minus)
 k=min(int(.05*n),int(elig.sum()));choose=top(score,elig,k);random=top(rng.random(n),elig,k);base=biz2&good_evidence
 for name,query in [('joint_replan_random_query',random),('joint_replan_active_query',choose)]:
  grant=query&np.where(extra==1,plus,minus);mask=base|grant
  # Confirm every released action against exact policy, including actual queried evidence.
  for i in np.flatnonzero(mask):
   ss=replace(S[i],a=int(extra[i])) if query[i] else S[i];p=Proposal('BUY',int(aq[i]),1,990000);assert replay_result(ss,p,1000)['decision']=='EXECUTE'
  add('action',name,mask,new_invalid,query)
 return records,delta

def chain(e,seed=12013,n=1000,steps=10):
 rng=np.random.default_rng(seed);base=demo_state();out=[]
 # One shared latent world per chain; evidence and errors correlated across repeated decisions.
 for method in ('uncontrolled','joint_no_budget','joint_risk_budget'):
  done=wrong_chains=accepted=wrong=0;rows=[]
  # same random sample per method
  rr=np.random.default_rng(seed)
  for i in range(n):
   y=int(rr.integers(0,2)); signals=np.where(rr.random((steps,5))<.8,y,1-y);d=2*signals.sum(axis=1)-5;s=replace(base,budget=100_000_000,cap=10000,need=1,pmax=1000,riskleft=50000);bad=False;cnt=0
   for j in range(steps):
    s=replace(s,d=int(d[j]));p=Proposal('BUY',1,1,990000);r=exact(replace(s,riskleft=PPM) if method=='joint_no_budget' else s,p,1000)
    go=method=='uncontrolled' or r['decision']=='EXECUTE'
    if go:
     cnt+=1;accepted+=1;wrong+=int(y==0);bad|=y==0
     if method=='joint_risk_budget':s=replace(s,riskleft=s.riskleft-r['risk_ppm'])
    rows.append(row(s,1,risk=r['risk_ppm']))
   done+=cnt==steps;wrong_chains+=bad
  # native computes same numeric kernels on full process workload; no cryptographic transactions in simulation.
  for k in range(0,len(rows),4096):
   part=rows[k:k+4096];np.testing.assert_allclose(e.evaluate(part),reference(part),atol=2e-8,rtol=2e-12)
  out.append(dict(method=method,chains=n,steps=steps,accepted=accepted,wrong=wrong,chains_with_wrong=wrong_chains,complete_chains=done))
 return out

def bench(e):
 rng=np.random.default_rng(42);out=[]
 for n in (1,16,256,4096):
  s=demo_state();rows=np.array([row(replace(s,d=int(rng.integers(-12,13))),int(rng.integers(1,1500))) for _ in range(n)]);np.testing.assert_allclose(e.evaluate(rows),reference(rows),atol=2e-8,rtol=2e-12)
  for name,fn in [('paceval',e.evaluate),('numpy',reference)]:
   times=[]
   for _ in range(30):
    t=time.perf_counter_ns();fn(rows);times.append((time.perf_counter_ns()-t)/1000)
   out.append(dict(backend=name,batch=n,formulas=10,repeats=30,p50_us=float(np.median(times)),p95_us=float(np.quantile(times,.95)),min_us=min(times)))
 return out

def main():
 p=argparse.ArgumentParser();p.add_argument('--lib',required=True);p.add_argument('--n',type=int,default=6000);p.add_argument('--out',default='results');a=p.parse_args();out=Path(a.out);out.mkdir(exist_ok=True,parents=True);allr=[];deltas=[];start=time.time();t=time.perf_counter()
 with Native(a.lib) as e:
  cold=(time.perf_counter()-t)*1000
  for seed in (12013,12014,12015):
   for regime in ('nominal','prior_shift','bad_evidence'):
    r,d=run(e,a.n,seed,regime);allr+=r;deltas.append(d);print(seed,regime,flush=True)
  seq=chain(e);perf=bench(e);meta=dict(version=e.version,library_sha256=e.sha,successful_native_outputs=e.outputs,native_batch_calls=e.calls,native_batch_seconds=e.seconds,max_abs_numpy_delta=max(deltas),cold_init_create_ms=cold,n=a.n,seeds=[12013,12014,12015],platform=platform.platform(),cpu=next((x.split(':',1)[1].strip() for x in Path('/proc/cpuinfo').read_text().splitlines() if x.startswith('model name')),platform.processor()),visible_cores=len(os.sched_getaffinity(0)),python=sys.version,numpy=np.__version__,elapsed_s=time.time()-start)
 for name,data in [('ablation.csv',allr),('sequence.csv',seq),('performance.csv',perf)]:
  with (out/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=data[0]);w.writeheader();w.writerows(data)
 (out/'run_manifest.json').write_text(json.dumps(meta,indent=2));print(json.dumps(meta,indent=2))
if __name__=='__main__':main()
