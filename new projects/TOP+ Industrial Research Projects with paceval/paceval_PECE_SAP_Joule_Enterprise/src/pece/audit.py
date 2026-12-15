"""Signed replayable decision record and atomic local mock ERP enforcement."""
from dataclasses import asdict,replace
import json, sqlite3, uuid, re
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey,Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import Encoding,PublicFormat
from .core import *
from .oracle import replay_result
def pub(key):return key.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw).hex()
def sign(payload,key):return {'payload':payload,'signature':key.sign(canonical(payload)).hex()}
def verify_sig(cert,keyhex):
 if set(cert)!= {'payload','signature'}:raise ValueError('envelope')
 Ed25519PublicKey.from_public_bytes(bytes.fromhex(keyhex)).verify(bytes.fromhex(cert['signature']),canonical(cert['payload']))
 return cert['payload']
def attest_state(s,source_key):
 return sign({'schema':'PECE-source-demo-1','source':POLICY['source'],'state':asdict(s),'state_hash':digest(asdict(s))},source_key)
def verify_source(attestation,source_pub,s):
 b=verify_sig(attestation,source_pub)
 if canonical(b)!=canonical({'schema':'PECE-source-demo-1','source':POLICY['source'],'state':asdict(s),'state_hash':digest(asdict(s))}):raise ValueError('source snapshot mismatch')
def issue(engine,s,p,now,key,source_attestation=None,source_pub=None):
 if source_pub is not None:verify_source(source_attestation,source_pub,s)
 if (source_attestation is None)!=(source_pub is None):raise ValueError('source trust configuration')
 result=certify_math(engine,s,p,now)
 payload={'schema':'PMDC-demo-2','id':uuid.uuid4().hex,'policy_hash':POLICY_HASH,'engine_sha256':engine.sha,'engine_version':engine.version,'issued_at':now,'expires_at':min(now+POLICY['ttl'],s.observed_at+POLICY['ttl']),'state':asdict(s),'state_hash':digest(asdict(s)),'proposal':asdict(p),'result':result,'source_attestation':source_attestation}
 return sign(payload,key)
def replay(cert,keyhex,expected_engine_sha=None,source_pub=None):
 b=verify_sig(cert,keyhex)
 if set(b)!={'schema','id','policy_hash','engine_sha256','engine_version','issued_at','expires_at','state','state_hash','proposal','result','source_attestation'}:raise ValueError('payload fields')
 if not isinstance(b['engine_version'],str) or not re.fullmatch('[0-9a-f]{64}',b['engine_sha256']):raise ValueError('engine metadata')
 if b['schema']!='PMDC-demo-2' or b['policy_hash']!=POLICY_HASH or not re.fullmatch('[0-9a-f]{32}',b['id']):raise ValueError('policy/schema/id')
 if expected_engine_sha is not None and b['engine_sha256']!=expected_engine_sha:raise ValueError('engine mismatch')
 s=State(**b['state']);p=Proposal(**b['proposal']);t=b['issued_at']
 if source_pub is not None:verify_source(b['source_attestation'],source_pub,s)
 if type(t)!=int or b['state_hash']!=digest(asdict(s)) or type(b['expires_at'])!=int or b['expires_at']!=min(t+POLICY['ttl'],s.observed_at+POLICY['ttl']):raise ValueError('state or expiry')
 if canonical(b['result'])!=canonical(replay_result(s,p,t)):raise ValueError('independent math replay mismatch')
 return b
class Gateway:
 """Trusted mock ERP state and trusted policy/signer configured out of band.
 SQLite transaction serializes state comparison, budget decrement, nonce and receipt.
 Not a real SAP connector. The calling identity is trusted transport metadata here.
 """
 def __init__(self,path,decision_pub,engine_sha,receipt_key,source_pub=None):
  self.db=sqlite3.connect(path,isolation_level=None,timeout=10);self.decision_pub=decision_pub;self.engine_sha=engine_sha;self.receipt_key=receipt_key;self.source_pub=source_pub
  self.db.executescript('CREATE TABLE IF NOT EXISTS state (tenant TEXT PRIMARY KEY, body TEXT NOT NULL); CREATE TABLE IF NOT EXISTS ledger (seq INTEGER PRIMARY KEY, id TEXT UNIQUE NOT NULL, body TEXT NOT NULL);')
 def provision(self,s):
  # trusted administration only; no agent tool exposes this
  validate(s,Proposal('ANSWER',0,1,0));self.db.execute('INSERT INTO state VALUES (?,?)',(s.tenant,canonical(asdict(s)).decode()))
 def state(self,tenant):
  r=self.db.execute('SELECT body FROM state WHERE tenant=?',(tenant,)).fetchone()
  if not r:raise ValueError('unknown tenant')
  return State(**json.loads(r[0]))
 def execute(self,cert,proposal,tenant,actor,now):
  b=replay(cert,self.decision_pub,self.engine_sha,self.source_pub);s=State(**b['state']);p=Proposal(**b['proposal'])
  if b['result']['decision']!='EXECUTE' or p.kind!='BUY' or asdict(proposal)!=asdict(p) or s.tenant!=tenant or s.agent!=actor or type(now)!=int or not b['issued_at']<=now<=b['expires_at']:raise ValueError('not authorized for execution')
  self.db.execute('BEGIN IMMEDIATE')
  try:
   if self.db.execute('SELECT 1 FROM ledger WHERE id=?',(b['id'],)).fetchone():raise ValueError('replay')
   actual=self.state(tenant)
   if digest(asdict(actual))!=b['state_hash'] or exact(actual,p,now)['decision']!='EXECUTE':raise ValueError('stale or changed state')
   new=replace(actual,revision=actual.revision+1,budget=actual.budget-b['result']['cost_cents'],cap=actual.cap-p.quantity,riskleft=actual.riskleft-b['result']['risk_ppm'])
   prev=self.db.execute('SELECT seq,body FROM ledger ORDER BY seq DESC LIMIT 1').fetchone();seq=prev[0]+1 if prev else 1
   payload={'schema':'PMDC-receipt-demo-1','seq':seq,'previous':digest(json.loads(prev[1])) if prev else 'GENESIS','decision_id':b['id'],'certificate_hash':digest(cert),'tenant':tenant,'actor':actor,'action':asdict(p),'time':now,'before':asdict(actual),'after':asdict(new)}
   receipt=sign(payload,self.receipt_key)
   self.db.execute('UPDATE state SET body=? WHERE tenant=?',(canonical(asdict(new)).decode(),tenant));self.db.execute('INSERT INTO ledger VALUES (?,?,?)',(seq,b['id'],canonical(receipt).decode()));self.db.execute('COMMIT');return receipt
  except BaseException:self.db.execute('ROLLBACK');raise
 def close(self):self.db.close()
def verify_receipts(receipts,receipt_pub,certs,decision_pub,engine_sha=None,expected_head=None,source_pub=None):
 prev='GENESIS';states={};ids=set()
 for i,rec in enumerate(receipts,1):
  r=verify_sig(rec,receipt_pub);c=certs[r['decision_id']];b=replay(c,decision_pub,engine_sha,source_pub);s=State(**r['before']);p=Proposal(**r['action'])
  if r['schema']!='PMDC-receipt-demo-1' or r['seq']!=i or r['previous']!=prev or r['decision_id'] in ids or r['certificate_hash']!=digest(c) or r['before']!=b['state'] or r['action']!=b['proposal'] or r['tenant']!=s.tenant or r['actor']!=s.agent or b['result']['decision']!='EXECUTE' or not b['issued_at']<=r['time']<=b['expires_at']:raise ValueError('receipt binding')
  if s.tenant in states and states[s.tenant]!=r['before']:raise ValueError('state chain')
  new=replace(s,revision=s.revision+1,budget=s.budget-b['result']['cost_cents'],cap=s.cap-p.quantity,riskleft=s.riskleft-b['result']['risk_ppm'])
  if asdict(new)!=r['after']:raise ValueError('state transition')
  states[s.tenant]=r['after'];ids.add(r['decision_id']);prev=digest(rec)
 if expected_head is not None and prev!=expected_head:raise ValueError('head mismatch')
 return prev
