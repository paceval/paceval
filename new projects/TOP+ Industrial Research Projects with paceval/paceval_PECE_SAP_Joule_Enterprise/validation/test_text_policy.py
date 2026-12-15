import copy, unittest
from pece.text_policy import *
from pece.audit import pub,sign
from examples.text_policy_experiment import pack
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from types import SimpleNamespace
class TextPolicyTests(unittest.TestCase):
 def setUp(self):
  self.p=pack(1);self.x={'q':613,'price':15127,'budget':9944439,'stock':3459,'capacity':4736,'exposure':242925,'riskcap':9842319,'carbon':329,'carboncap':239683,'need':156};self.key=Ed25519PrivateKey.generate();self.pk=pub(self.key);self.reg={digest(self.p):self.p}
 def test_valid(self):self.assertTrue(outcome(self.p,exact(self.p,self.x))['quantitative_pass'])
 def test_changed_formula(self):self.assertFalse(outcome(pack(3),exact(pack(3),self.x))['quantitative_pass'])
 def test_grammar(self):
  for f in ('__import__("os")','q/2','budget*budget*budget','price**2','unknown+1','q<1','1.5+q'):
   with self.subTest(f=f),self.assertRaises(ValueError):expression(f)
 def test_domain(self):
  with self.assertRaises(ValueError):exact(self.p,dict(self.x,q=0))
 def test_replay(self):
  c=issue(self.p,self.x,exact(self.p,self.x),SimpleNamespace(version='test-only',sha='a'*64),self.key,'case');self.assertEqual(replay(c,self.pk,self.reg)['policy_version'],1)
  payload=copy.deepcopy(c['payload']);payload['assessment']['margins'][0]+=1
  with self.assertRaises(ValueError):replay(sign(payload,self.key),self.pk,self.reg)
 def test_unapproved_policy(self):
  c=issue(self.p,self.x,exact(self.p,self.x),SimpleNamespace(version='test-only',sha='a'*64),self.key,'case')
  with self.assertRaises(KeyError):replay(c,self.pk,{})
if __name__=='__main__':unittest.main()
