"""Supplier-disruption shadow controls, independent replay and original SDK tests."""
import copy,json,os,tempfile,unittest
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from pece import audit,core,text_policy as tp
from examples.supplier_shadow_v13 import (approved_request,quantity_rows,exact_interval,
  issue_shadow,replay_shadow,run)

ROOT=Path(__file__).resolve().parents[1]

class SupplierShadowTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.pack=json.loads((ROOT/'data/policies/procurement_v3.json').read_text())
  cls.base=json.loads((ROOT/'results/enterprise/joint_review_bundle.json').read_text())['original']['text_assessment']['payload']['snapshot']
  cls.key=Ed25519PrivateKey.generate();cls.public=audit.pub(cls.key)
  cls.sha='a'*64
  cls.engine=type('Engine',(),{'sha':cls.sha,'version':'verified-test-double'})()
 def test_no_agent_supplied_policy_or_supplier_state(self):
  for req in [dict(context_ref='SYNTHETIC-DEMO-001',quantity_items=613,policy='override'),
              dict(context_ref='SYNTHETIC-DEMO-001',quantity_items=613,price=0),
              dict(context_ref='SYNTHETIC-DEMO-001',quantity_items=True),
              dict(context_ref='UNKNOWN',quantity_items=613),
              dict(context_ref='SYNTHETIC-DEMO-001',quantity_items=0)]:
   with self.subTest(req=req),self.assertRaises(ValueError):approved_request(req)
 def test_v1_v3_model_case(self):
  p1=json.loads((ROOT/'data/policies/procurement_v1.json').read_text())
  self.assertTrue(tp.outcome(p1,tp.exact(p1,self.base))['quantitative_pass'])
  self.assertFalse(tp.outcome(self.pack,tp.exact(self.pack,self.base))['quantitative_pass'])
  _,values,iv=exact_interval(self.pack,self.base,613)
  self.assertEqual(iv,[156,567]);self.assertEqual(values.shape,(129,613))
 def test_repair_exact_verification_and_replay(self):
  _,values,iv=exact_interval(self.pack,self.base,613)
  cert=issue_shadow(self.pack,self.base,iv,values[:,iv[1]-1].tolist(),'INCUMBENT',self.engine,self.key)
  self.assertEqual(replay_shadow(cert,self.public,self.pack,self.sha)['chosen_quantity'],567)
  b=copy.deepcopy(cert);b['payload']['chosen_quantity']=568
  with self.assertRaises(Exception):replay_shadow(b,self.public,self.pack,self.sha)
  b=copy.deepcopy(cert['payload']);b['margins_at_chosen'][0]+=1
  with self.assertRaises(Exception):replay_shadow(audit.sign(b,self.key),self.public,self.pack,self.sha)
  with self.assertRaises(Exception):replay_shadow(cert,self.public,self.pack,'b'*64)
  with self.assertRaises(Exception):replay_shadow(cert,self.public,dict(self.pack,version=2),self.sha)
 def test_missing_source_blocks(self):
  self.assertRaises(ValueError,quantity_rows,self.base,0)
  self.assertRaises(ValueError,quantity_rows,self.base,True)
 @unittest.skipUnless(os.environ.get('PACEVAL_LIB'),'Native SDK not supplied')
 def test_full_native_shadow(self):
  with tempfile.TemporaryDirectory() as d:
   data=run(os.environ['PACEVAL_LIB'],d)
   self.assertTrue(data['all_native_outputs_exactly_equal_integer_reference'])
   self.assertEqual(data['policy_diff_rule_texts_v1_v3'],63)
   self.assertEqual(data['candidate_results'][0]['max_eligible_quantity'],567)
   self.assertEqual(data['candidate_results'][2]['max_eligible_quantity'],610)
   self.assertEqual(data['candidate_results'][-1]['status'],'BLOCK')
   self.assertFalse(data['purchase_transaction_created'])
   self.assertEqual(data['dossiers_replayed_independently'],5)

if __name__=='__main__':unittest.main()
