#!/usr/bin/env python3
from __future__ import annotations
import hashlib,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from lab_authority import authenticate, LaboratoryAuthority

class LaboratoryTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.evidence=b'E'*32;self.grant=b'G'*32
        self.policy=hashlib.sha256(b'normal 0 CHW\nrecovery 2 HLW\n').hexdigest()
        self.path=Path(self.temp.name)/'state.json'
        self.a=LaboratoryAuthority(self.path,self.evidence,self.grant,self.policy)
        self.now=2000000000
    def tearDown(self):self.temp.cleanup()
    def make(self,**changes):
        x={'session':'synthetic-session','nonce':1,'timestamp':self.now,'policy_sha256':self.policy,
           'action':'APPROVE','intent_digest':'a'*64,'safe':True,'owner_available':True,'recovery_available':False,'slack':7}
        x.update(changes)
        return authenticate(self.evidence,x)
    def test_valid(self):self.assertEqual(self.a.evaluate(self.make(),self.now)['status'],'LAB_GRANT')
    def test_replay(self):
        req=self.make()
        self.assertEqual(self.a.evaluate(req,self.now)['status'],'LAB_GRANT')
        self.assertEqual(self.a.evaluate(req,self.now)['status'],'HOLD')
    def test_durable_replay(self):
        req=self.make(); self.assertEqual(self.a.evaluate(req,self.now)['status'],'LAB_GRANT')
        reload=LaboratoryAuthority(self.path,self.evidence,self.grant,self.policy)
        self.assertEqual(reload.evaluate(req,self.now)['status'],'HOLD')
    def test_modified_frame(self):
        req=self.make();req['intent_digest']='b'*64
        self.assertEqual(self.a.evaluate(req,self.now)['status'],'HOLD')
    def test_wrong_policy(self):self.assertEqual(self.a.evaluate(self.make(policy_sha256='0'*64),self.now)['status'],'HOLD')
    def test_stale(self):self.assertEqual(self.a.evaluate(self.make(timestamp=self.now-31),self.now)['status'],'HOLD')
    def test_future(self):self.assertEqual(self.a.evaluate(self.make(timestamp=self.now+4),self.now)['status'],'HOLD')
    def test_invalid_safe(self):self.assertEqual(self.a.evaluate(self.make(safe=False),self.now)['status'],'HOLD')
    def test_invalid_slack(self):self.assertEqual(self.a.evaluate(self.make(slack=0),self.now)['status'],'HOLD')
    def test_unavailable_owner(self):self.assertEqual(self.a.evaluate(self.make(owner_available=False),self.now)['status'],'HOLD')
    def test_valid_recovery(self):self.assertEqual(self.a.evaluate(self.make(action='RECOVER_REQUEST',owner_available=False,recovery_available=True),self.now)['status'],'LAB_GRANT')
    def test_invalid_recovery(self):self.assertEqual(self.a.evaluate(self.make(action='RECOVER_REQUEST'),self.now)['status'],'HOLD')
    def test_missing_field(self):
        req=self.make();del req['nonce'];self.assertEqual(self.a.evaluate(req,self.now)['status'],'HOLD')
    def test_wrong_nonce_type(self):self.assertEqual(self.a.evaluate(self.make(nonce=True),self.now)['status'],'HOLD')
    def test_separate_keys_required(self):
        with self.assertRaises(Exception):LaboratoryAuthority(self.path,self.evidence,self.evidence,self.policy)
if __name__=='__main__':unittest.main(verbosity=2)
