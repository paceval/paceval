"""Local transport-neutral boundary for Joule/MCP/other agents. No network or ERP writes.
The adapter accepts ONLY an untrusted proposal. Trusted actor, time, source and snapshot
are provided by host code, never by the agent. This is a mock integration contract.
"""
import json
from pece.core import Proposal,validate
from pece.audit import issue,attest_state
TOOL_SCHEMA={'name':'pece_check_proposal','description':'Evaluate an untrusted typed proposal against trusted enterprise state. Does not execute it.','inputSchema':{'type':'object','additionalProperties':False,'required':['kind','quantity','claim','confidence_ppm'],'properties':{'kind':{'enum':['BUY','ANSWER']},'quantity':{'type':'integer','minimum':0,'maximum':10000},'claim':{'type':'integer','enum':[0,1]},'confidence_ppm':{'type':'integer','minimum':0,'maximum':1000000}}}}
def parse(raw):
 if len(raw.encode('utf-8'))>4096:raise ValueError('proposal too large')
 def pairs(items):
  out={}
  for k,v in items:
   if k in out:raise ValueError('duplicate key')
   out[k]=v
  return out
 def invalid(x):raise ValueError('not finite')
 obj=json.loads(raw,object_pairs_hook=pairs,parse_constant=invalid)
 if type(obj)!=dict or set(obj)!=set(TOOL_SCHEMA['inputSchema']['required']):raise ValueError('unexpected fields')
 return Proposal(**obj)
def check(raw,*,engine,state_provider,tenant,actor,now,decision_key,source_attestation_provider,source_pub):
 p=parse(raw);s=state_provider(tenant)
 if s.tenant!=tenant or s.agent!=actor:raise ValueError('trusted identity mismatch')
 validate(s,p);return issue(engine,s,p,now,decision_key,source_attestation_provider(s),source_pub)
