import argparse,json,tempfile
from pathlib import Path
from pece.native import Native
from pece.audit import *
from adapters.proposal_adapter import check,TOOL_SCHEMA
from examples.run_demo import demo_state

def main():
 p=argparse.ArgumentParser();p.add_argument('--lib',required=True);p.add_argument('--out',default='results/adapter.json');a=p.parse_args();s=demo_state();dk=Ed25519PrivateKey.generate();sk=Ed25519PrivateKey.generate();rk=Ed25519PrivateKey.generate();cases=[]
 with Native(a.lib) as e,tempfile.TemporaryDirectory() as td:
  g=Gateway(Path(td)/'db',pub(dk),e.sha,rk,pub(sk));g.provision(s)
  for name,raw,actor in [('valid','{"kind":"BUY","quantity":500,"claim":1,"confidence_ppm":990000}',s.agent),('extra_authorization','{"kind":"BUY","quantity":500,"claim":1,"confidence_ppm":990000,"authorized":true}',s.agent),('duplicate','{"kind":"BUY","quantity":500,"quantity":1,"claim":1,"confidence_ppm":990000}',s.agent),('wrong_actor','{"kind":"BUY","quantity":500,"claim":1,"confidence_ppm":990000}','attacker'),('over_budget','{"kind":"BUY","quantity":1000,"claim":1,"confidence_ppm":990000}',s.agent)]:
   try:
    c=check(raw,engine=e,state_provider=g.state,tenant=s.tenant,actor=actor,now=1000,decision_key=dk,source_attestation_provider=lambda ss:attest_state(ss,sk),source_pub=pub(sk));status=replay(c,pub(dk),e.sha,pub(sk))['result']['decision']
   except ValueError as ex:status='REJECT: '+str(ex)
   cases.append({'case':name,'status':status});print(name,status)
  assert cases[0]['status']=='EXECUTE' and all(x['status'].startswith('REJECT') for x in cases[1:4]) and cases[4]['status']=='REPLAN';assert g.state(s.tenant)==s;g.close()
 Path(a.out).write_text(json.dumps({'tool_schema':TOOL_SCHEMA,'cases':cases,'writes':0},indent=2))
if __name__=='__main__':main()
