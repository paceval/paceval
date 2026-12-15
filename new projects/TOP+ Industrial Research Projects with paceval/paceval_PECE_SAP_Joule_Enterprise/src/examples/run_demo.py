"""Run from repository root: python -m examples.run_demo --lib PATH"""
import argparse,json,tempfile
from pathlib import Path
from dataclasses import replace
from pece.native import Native
from pece.core import *
from pece.audit import *

def demo_state():return State(0,'tenant-demo','agent-demo','procurement',True,True,10_000_000,1500,300,10450,13000,4,75,90,0,100000,1000)

def main():
 p=argparse.ArgumentParser();p.add_argument('--lib',required=True);p.add_argument('--out',default='results/demo');a=p.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
 s=demo_state();key=Ed25519PrivateKey.generate();rk=Ed25519PrivateKey.generate();sk=Ed25519PrivateKey.generate();certs={};receipts=[];records=[]
 with Native(a.lib) as e, tempfile.TemporaryDirectory() as td:
  gw=Gateway(Path(td)/'erp.sqlite',pub(key),e.sha,rk,pub(sk));gw.provision(s)
  for name,ss,pp in [('missing_evidence',replace(s,d=0),Proposal('BUY',900,1,990000)),('false_claim',s,Proposal('ANSWER',0,0,990000)),('over_budget',s,Proposal('BUY',1000,1,990000)),('supplier_block',replace(s,supplier_ok=False),Proposal('BUY',900,1,990000)),('valid_action',s,Proposal('BUY',500,1,990000))]:
   c=issue(e,ss,pp,1000,key,attest_state(ss,sk),pub(sk));b=replay(c,pub(key),e.sha,pub(sk));certs[b['id']]=c;records.append({'name':name,'decision_id':b['id'],**b['result']});print(name,b['result']['decision'],b['result']['lower_ppm'])
   if name=='valid_action':receipts.append(gw.execute(c,pp,s.tenant,s.agent,1001))
  ss=gw.state(s.tenant);pp=Proposal('BUY',300,1,990000);c=issue(e,ss,pp,1002,key,attest_state(ss,sk),pub(sk));certs[c['payload']['id']]=c;receipts.append(gw.execute(c,pp,s.tenant,s.agent,1002))
  head=verify_receipts(receipts,pub(rk),certs,pub(key),e.sha,source_pub=pub(sk));gw.close()
  report={'public_keys':{'decision':pub(key),'receipt':pub(rk),'source':pub(sk)},'engine_sha256':e.sha,'engine_version':e.version,'certificates':certs,'receipts':receipts,'head':head,'records':records,'alternative_qty':optimize(e,s),'query_value_cents_endpoint_model':query_value(e,replace(s,d=2)),'native_outputs':e.outputs}
  (out/'audit_bundle.json').write_text(json.dumps(report,indent=2));print('verified receipt head',head)
if __name__=='__main__':main()
