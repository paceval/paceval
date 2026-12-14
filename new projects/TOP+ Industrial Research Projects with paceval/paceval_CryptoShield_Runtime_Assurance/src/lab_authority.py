#!/usr/bin/env python3
"""LABORATORY-ONLY signed evidence gate, intentionally not a Bitcoin signer.

This component demonstrates authenticated request binding and durable replay rejection.
It must not be used with funds, real wallets, production policy, or secret keys.
"""
from __future__ import annotations
import hmac, hashlib, json, os, stat, tempfile, time
from pathlib import Path

class EvidenceError(Exception): pass
REQUIRED={'session','nonce','timestamp','policy_sha256','action','intent_digest','safe','owner_available','recovery_available','slack','cryptographic_tag'}

def canonical(doc):
    return json.dumps(doc,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii')

def check_hex(s,n):
    return isinstance(s,str) and len(s)==n and all(ch in '0123456789abcdef' for ch in s)

def hmac_sha(key,data):
    if not isinstance(key,bytes) or len(key)!=32:raise EvidenceError('LAB key must be 32 bytes')
    return hmac.new(key,canonical(data),hashlib.sha256).hexdigest()

def authenticate(key,frame):
    body=dict(frame); body.pop('cryptographic_tag',None)
    body['cryptographic_tag']=hmac_sha(key,body)
    return body

class LaboratoryAuthority:
    def __init__(self, state_path:Path, evidence_key:bytes, grant_key:bytes, policy_sha256:str):
        if evidence_key==grant_key:raise EvidenceError('Grant and evidence keys must differ')
        if not check_hex(policy_sha256,64):raise EvidenceError('Bad policy digest')
        self.path=Path(state_path);self.evidence_key=evidence_key;self.grant_key=grant_key;self.policy_sha256=policy_sha256
    def _load(self):
        if not self.path.exists():return {'last_nonces':{}}
        data=json.loads(self.path.read_text())
        if set(data)!={'last_nonces'} or not isinstance(data['last_nonces'],dict):raise EvidenceError('Malformed persisted replay state')
        return data
    def _commit(self,state):
        self.path.parent.mkdir(parents=True,exist_ok=True)
        fd,name=tempfile.mkstemp(prefix='.nonce_',dir=str(self.path.parent))
        try:
            os.fchmod(fd,0o600)
            with os.fdopen(fd,'wb') as f:
                f.write(canonical(state));f.flush();os.fsync(f.fileno())
            os.replace(name,self.path)
            fd=os.open(str(self.path.parent),os.O_RDONLY)
            try:os.fsync(fd)
            finally:os.close(fd)
        except BaseException:
            if os.path.exists(name):os.unlink(name)
            raise
    def evaluate(self,request:dict,now:int|None=None):
        # Fail closed: no grant on missing, stale, future, malformed or replayed evidence.
        try:
            if not isinstance(request,dict) or set(request)!=REQUIRED:raise EvidenceError('Wrong frame schema')
            body={k:v for k,v in request.items() if k!='cryptographic_tag'}
            if not check_hex(request['cryptographic_tag'],64):raise EvidenceError('Invalid evidence tag')
            expected=hmac_sha(self.evidence_key,body)
            if not hmac.compare_digest(expected,request['cryptographic_tag']):raise EvidenceError('Unauthenticated evidence')
            if not check_hex(request['intent_digest'],64):raise EvidenceError('Invalid transaction intent hash')
            if request['policy_sha256']!=self.policy_sha256:raise EvidenceError('Policy version mismatch')
            if not isinstance(request['session'],str) or not (1<=len(request['session'])<=64) or not request['session'].isascii():raise EvidenceError('Invalid session')
            if not isinstance(request['nonce'],int) or isinstance(request['nonce'],bool) or not (0<=request['nonce']<2**63):raise EvidenceError('Invalid nonce')
            if not isinstance(request['timestamp'],int) or isinstance(request['timestamp'],bool):raise EvidenceError('Invalid timestamp')
            now=int(time.time()) if now is None else now
            if not (now-30<=request['timestamp']<=now+3):raise EvidenceError('Stale/future evidence')
            if request['action'] not in ('APPROVE','RECOVER_REQUEST'):raise EvidenceError('Invalid action')
            for k in ('safe','owner_available','recovery_available'):
                if type(request[k]) is not bool:raise EvidenceError('Nonboolean '+k)
            if type(request['slack']) is not int or request['slack']<=0:raise EvidenceError('No positive slack')
            if not request['safe']:raise EvidenceError('Unsafe policy')
            if request['action']=='APPROVE' and not request['owner_available']:raise EvidenceError('Owner signature unavailable')
            if request['action']=='RECOVER_REQUEST' and not request['recovery_available']:raise EvidenceError('Recovery credentials unavailable')
            state=self._load()
            last=state['last_nonces'].get(request['session'],-1)
            if type(last) is not int or request['nonce']<=last:raise EvidenceError('Replay or rollback')
            # Persist nonce *before* granting; surviving a crash can deny a grant but cannot replay.
            state['last_nonces'][request['session']]=request['nonce']
            self._commit(state)
            grant={'session':request['session'],'nonce':request['nonce'],'action':request['action'],
                   'intent_digest':request['intent_digest'],'policy_sha256':self.policy_sha256,
                   'laboratory_only':True,'not_a_bitcoin_signature':True}
            grant['grant_tag']=hmac_sha(self.grant_key,grant)
            return {'status':'LAB_GRANT','grant':grant}
        except (EvidenceError,OSError,ValueError,TypeError,json.JSONDecodeError) as e:
            return {'status':'HOLD','reason':str(e)}
