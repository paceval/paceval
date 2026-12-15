"""Three runtime policy revisions, same host, same snapshots. Native + exact oracle."""
import argparse, json, time, copy, csv, hashlib, platform
from pathlib import Path
import numpy as np
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from pece.text_policy import *
from pece.native import Native
from pece.audit import pub, sign

def pack(version,scenarios=32):
 rules=[]
 def add(i,name,unit,desc,e):rules.append(dict(id=f'S{i:02d}-{name}',unit=unit,description=desc,expr=e))
 for i in range(scenarios):
  fee=100+25*i; fixed=5000+100*i; reserve=0 if version==1 else 12000+200*i
  e=f'budget-q*(price+{fee})-{fixed}' if version==1 else f'budget-q*(price+{fee})-{fixed}-{reserve}'
  if version==3:e=f'budget-q*(price+{fee}+carbon*2)-{fixed}-{reserve}'
  add(i,'budget','EUR-cent','Worst-case landed cost and reserve',e)
  add(i,'stock','item','Warehouse headroom under scenario',f'capacity-stock-q-{i*3}')
  add(i,'risk','EUR-cent','Remaining exposure headroom',f'riskcap-exposure-q*(price+{i*10})')
  add(i,'carbon','gCO2e','Carbon headroom with scenario uplift',f'carboncap-q*(carbon+{i*2})' if version<3 else f'carboncap-q*(carbon+{i*3})')
 rules.append(dict(id='minimum-need',unit='item',description='Minimum requested order quantity',expr='q-need'))
 return dict(schema='PECE-text-policy-1',id='synthetic-procurement-stress',version=version,variables=list(DOM),rules=rules)

def main():
 p=argparse.ArgumentParser();p.add_argument('--lib',required=True);p.add_argument('--out',default='results/enterprise');p.add_argument('--rows',type=int,default=4096);a=p.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=True);Path('data/policies').mkdir(exist_ok=True)
 rng=np.random.default_rng(20261213);n=a.rows;q=rng.integers(200,1500,n);price=rng.integers(7000,16000,n);stock=rng.integers(500,5000,n);carbon=rng.integers(100,600,n)
 rows=np.column_stack([q,price,q*(price+rng.integers(100,1300,n))+rng.integers(-300000,300000,n),stock,stock+q+rng.integers(-100,800,n),rng.integers(100000,1000000,n),np.zeros(n,dtype=int),carbon,q*(carbon+rng.integers(-20,200,n)),rng.integers(100,200,n)]).astype(np.int64)
 rows[:,6]=rows[:,5]+q*price+rng.integers(-200000,1000000,n)
 # Seeded synthetic evidence snapshots, not SAP data.
 np.save(out/'snapshots.npy',rows);metrics=[];passes=[];packs={};certs=[];key=Ed25519PrivateKey.generate();pk=pub(key);outputs=[]
 def x_at(i):return dict(zip(DOM,map(int,rows[i])))
 for v in (1,2,3):
  path=Path('data/policies')/f'procurement_v{v}.json';path.write_text(json.dumps(pack(v),indent=2)+'\n');policy=json.loads(path.read_text());validate(policy);packs[digest(policy)]=policy
  t=time.perf_counter();engine=Native(a.lib,[r['expr'] for r in policy['rules']],VARS);creation=time.perf_counter()-t
  with engine:
   t=time.perf_counter();values=engine.evaluate(rows);native_time=time.perf_counter()-t
   t=time.perf_counter();oracle=batch_exact(policy,rows);oracle_time=time.perf_counter()-t
   if not np.array_equal(values,oracle):raise AssertionError('native/exact mismatch')
   ok=np.all(oracle>=0,axis=0);passes.append(ok);outputs.append(oracle);np.save(out/f'margins_v{v}.npy',oracle)
   # 16 passed and 16 rejected where available; independent scalar replay.
   chosen=list(np.flatnonzero(ok)[:16])+list(np.flatnonzero(~ok)[:16]);
   for i in chosen:
    cert=issue(policy,x_at(i),oracle[:,i].tolist(),engine,key,f'case-{i}');replay(cert,pk,packs);certs.append(cert)
   metrics.append(dict(version=v,rules=len(policy['rules']),snapshots=n,outputs=int(oracle.size),matches=int(np.sum(values==oracle)),pass_count=int(ok.sum()),creation_seconds=creation,native_seconds=native_time,exact_batch_seconds=oracle_time,policy_sha256=digest(policy),engine_version=engine.version,engine_sha256=engine.sha,certificates=len(chosen)))
   print(metrics[-1],flush=True)
 # Verify archived versions after activation of latest revision, with externally pinned registry in production.
 for cert in certs:replay(cert,pk,packs)
 changed=[]
 for i in range(2):
  diff=passes[i]!=passes[i+1]; changed.append(dict(from_version=i+1,to_version=i+2,changed_decisions=int(diff.sum()),newly_rejected=int((passes[i]&~passes[i+1]).sum()),newly_accepted=int((~passes[i]&passes[i+1]).sum()),changed_rule_values=int(np.sum(outputs[i]!=outputs[i+1]))))
 # A previously passing snapshot now fails, find the maximum feasible quantity, exact and native over complete range.
 indices=np.flatnonzero(passes[0]&~passes[2]);i=int(indices[0]) if len(indices) else int(np.flatnonzero(~passes[2])[0]);x=x_at(i);p3=pack(3);candidates=np.repeat(rows[i:i+1],x['q'],axis=0);candidates[:,0]=np.arange(1,x['q']+1)
 with Native(a.lib,[r['expr'] for r in p3['rules']],VARS) as en:
  z=en.evaluate(candidates);ref=batch_exact(p3,candidates);assert np.array_equal(z,ref);feasible=np.flatnonzero(np.all(ref>=0,axis=0));best=int(feasible[-1]+1) if len(feasible) else None
  repair={'case_id':f'case-{i}','snapshot':x,'old_v1':outcome(pack(1),outputs[0][:,i].tolist()),'new_v3':outcome(p3,outputs[2][:,i].tolist()),'candidate_count':len(candidates),'native_outputs':int(z.size),'max_feasible_quantity':best,'requires_full_PMDC_and_gateway':True}
  if best is not None:
   new=dict(x,q=best);cert=issue(p3,new,ref[:,best-1].tolist(),en,key,f'case-{i}-repair');replay(cert,pk,packs);certs.append(cert)
 # Tampering even with an authorized signing key should fail arithmetic replay.
 tests={}
 def rejected(name,fn):
  try:fn()
  except Exception:tests[name]=True
  else:raise AssertionError(name)
 c=copy.deepcopy(certs[0]);c['payload']['snapshot']['q']+=1;rejected('unsigned_snapshot_change',lambda:replay(c,pk,packs))
 c=copy.deepcopy(certs[0]['payload']);c['assessment']['margins'][0]+=1;rejected('signed_false_margin',lambda:replay(sign(c,key),pk,packs))
 c=copy.deepcopy(certs[0]['payload']);c['policy_version']=3;rejected('signed_wrong_version',lambda:replay(sign(c,key),pk,packs))
 rejected('unapproved_policy',lambda:replay(certs[0],pk,{}));rejected('expression_injection',lambda:expression('__import__("os")'));rejected('precision_overflow',lambda:expression('budget*budget*budget'));rejected('division_not_in_grammar',lambda:expression('q/2'))
 tests['all_archived_replays']=True
 report=dict(schema='PECE-enterprise-study-1',seed=20261213,synthetic=True,platform=platform.platform(),metrics=metrics,policy_changes=changed,repair=repair,tests=tests,certificate_count=len(certs),total_native_outputs=sum(m['outputs'] for m in metrics)+repair['native_outputs'],host_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
 (out/'report.json').write_text(json.dumps(report,indent=2)+'\n');(out/'audit_bundle.json').write_text(json.dumps(dict(demo_key_only=pk,policy_registry=packs,certificates=certs),indent=2)+'\n');print('changes',changed,'repair',x['q'],best,'outputs',report['total_native_outputs'],'tests',tests,flush=True)
if __name__=='__main__':main()
