"""Local atomic requisition submission for review, NOT a purchase or SAP write.
Current trusted source state and approved text-policy revision are checked together.
"""
import sqlite3,json
from dataclasses import asdict,replace
from . import core,audit,text_policy as tp

def derive(source,proposal):
 s=core.State(**source['state']);p=core.Proposal(**proposal)
 if p.kind!='BUY':raise ValueError('only requisition')
 x=dict(source['extra'],q=p.quantity,budget=s.budget,need=s.need)
 # price and original pmax are different documented concepts, but the bound
 # in the core must at least cover the trusted nominal price.
 if x['price']>s.pmax or x['capacity']-x['stock']!=s.cap:raise ValueError('source mapping')
 return tp.snapshot(x)

def replay_joint(bundle,keys,registry,engine_sha):
 if set(bundle)!={'source','pmdc','text_assessment'}:raise ValueError('bundle fields')
 source=audit.verify_sig(bundle['source'],keys['source'])
 if set(source)!={'state','extra','policy_sha256'}:raise ValueError('source fields')
 p=audit.replay(bundle['pmdc'],keys['decision'],engine_sha,keys['source']);t=tp.replay(bundle['text_assessment'],keys['decision'],registry)
 if p['state']!=source['state'] or t['policy_sha256']!=source['policy_sha256'] or t['snapshot']!=derive(source,p['proposal']) or t['engine_sha256']!=engine_sha:raise ValueError('joint binding')
 return source,p,t

class ReviewGateway:
 def __init__(self,path,keys,registry,engine_sha,receipt_key,initial_source):
  self.db=sqlite3.connect(path,isolation_level=None);self.keys=keys;self.registry=registry;self.sha=engine_sha;self.rk=receipt_key
  self.db.executescript('CREATE TABLE current (body TEXT NOT NULL); CREATE TABLE submissions (id TEXT PRIMARY KEY, receipt TEXT NOT NULL);')
  self.db.execute('INSERT INTO current VALUES (?)',(core.canonical(initial_source).decode(),))
 def current(self):return json.loads(self.db.execute('SELECT body FROM current').fetchone()[0])
 def activate(self,pack_hash):
  # trusted policy administration only; not exposed to agents
  if pack_hash not in self.registry:raise ValueError('unknown policy')
  self.db.execute('BEGIN IMMEDIATE')
  try:
   s=self.current();s['policy_sha256']=pack_hash;s['state']['revision']+=1
   self.db.execute('UPDATE current SET body=?',(core.canonical(s).decode(),));self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
 def submit(self,bundle,tenant,actor,now):
  source,p,t=replay_joint(bundle,self.keys,self.registry,self.sha)
  if p['result']['decision']!='EXECUTE' or not t['assessment']['quantitative_pass'] or p['state']['tenant']!=tenant or p['state']['agent']!=actor or type(now)!=int or not p['issued_at']<=now<=p['expires_at']:raise ValueError('not eligible for review submission')
  self.db.execute('BEGIN IMMEDIATE')
  try:
   if self.current()!=source:raise ValueError('policy or source state changed')
   if self.db.execute('SELECT 1 FROM submissions WHERE id=?',(p['id'],)).fetchone():raise ValueError('duplicate submission')
   new=dict(source,state=dict(source['state'],revision=source['state']['revision']+1))
   receipt=audit.sign({'schema':'PECE-review-receipt-1','kind':'SUBMITTED_FOR_HUMAN_REVIEW_NOT_PURCHASE','joint_hash':core.digest(bundle),'policy_sha256':source['policy_sha256'],'pmdc_id':p['id'],'quantity':p['proposal']['quantity'],'before_revision':source['state']['revision'],'after_revision':new['state']['revision'],'time':now},self.rk)
   self.db.execute('INSERT INTO submissions VALUES (?,?)',(p['id'],core.canonical(receipt).decode()));self.db.execute('UPDATE current SET body=?',(core.canonical(new).decode(),));self.db.execute('COMMIT');return receipt
  except BaseException:self.db.execute('ROLLBACK');raise
 def close(self):self.db.close()
