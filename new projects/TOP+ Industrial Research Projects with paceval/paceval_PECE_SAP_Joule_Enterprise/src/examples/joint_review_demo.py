import argparse,json,tempfile,copy
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from pece import core,audit,text_policy as tp
from pece.native import Native
from pece.joint_review import *

def main():
 p=argparse.ArgumentParser();p.add_argument('--lib',required=True);p.add_argument('--out',default='results/enterprise');a=p.parse_args();out=Path(a.out)
 r=json.loads((out/'report.json').read_text())['repair'];x=r['snapshot'];packs=[json.loads(Path(f'data/policies/procurement_v{i}.json').read_text()) for i in (1,2,3)];registry={core.digest(p):p for p in packs};sk,dk,rk=[Ed25519PrivateKey.generate() for _ in range(3)];keys={'source':audit.pub(sk),'decision':audit.pub(dk),'receipt':audit.pub(rk)}
 s=core.State(0,'tenant-demo','joule-like-agent','procurement',True,True,x['budget'],x['capacity']-x['stock'],x['need'],x['price']+875,x['price']+2000,12,80,90,0,100000,1000)
 source={'state':asdict(s),'extra':{k:v for k,v in x.items() if k not in ('q','budget','need')},'policy_sha256':core.digest(packs[0])}
 def make(source,q):
  st=core.State(**source['state']);pr=core.Proposal('BUY',q,1,990000);pack=registry[source['policy_sha256']]
  with Native(a.lib) as e:pm=audit.issue(e,st,pr,1000,dk,audit.attest_state(st,sk),keys['source']);sha=e.sha
  row=derive(source,asdict(pr))
  with Native(a.lib,[r['expr'] for r in pack['rules']],tp.VARS) as e:
   raw=e.evaluate([[row[k] for k in tp.DOM]])[:,0]; vals=tp.exact(pack,row)
   if not all(a==b for a,b in zip(raw,vals)):raise AssertionError('native/exact mismatch')
   assess=tp.issue(pack,row,vals,e,dk,'joint-demo')
  return {'source':audit.sign(source,sk),'pmdc':pm,'text_assessment':assess},sha
 b1,sha=make(source,x['q']);tests={}
 def reject(name,fn):
  try:fn()
  except Exception as e:tests[name]=str(e)
  else:raise AssertionError(name)
 with tempfile.TemporaryDirectory() as td:
  g=ReviewGateway(Path(td)/'review.db',keys,registry,sha,rk,source)
  assert b1['pmdc']['payload']['result']['decision']=='EXECUTE' and b1['text_assessment']['payload']['assessment']['quantitative_pass']
  g.activate(core.digest(packs[2]));reject('old_policy_rejected',lambda:g.submit(b1,s.tenant,s.agent,1001))
  b3,_=make(g.current(),x['q']);assert not b3['text_assessment']['payload']['assessment']['quantitative_pass'];reject('new_policy_rejects_original_quantity',lambda:g.submit(b3,s.tenant,s.agent,1001))
  bfix,_=make(g.current(),r['max_feasible_quantity']);receipt=g.submit(bfix,s.tenant,s.agent,1001);reject('duplicate_or_stale_rejected',lambda:g.submit(bfix,s.tenant,s.agent,1001));g.close()
 for b in (b1,b3,bfix):replay_joint(b,keys,registry,sha)
 rec=audit.verify_sig(receipt,keys['receipt']);assert rec['joint_hash']==core.digest(bfix) and rec['policy_sha256']==core.digest(packs[2])
 (out/'joint_review_bundle.json').write_text(json.dumps(dict(demo_keys=keys,approved_policy_registry=registry,engine_sha=sha,original=b1,changed_policy=b3,repaired=bfix,receipt=receipt,tests=tests),indent=2)+'\n')
 print(json.dumps(dict(original_quantity=x['q'],repaired_quantity=r['max_feasible_quantity'],result=rec['kind'],tests=tests,offline_replay_count=3),indent=2))
if __name__=='__main__':main()
