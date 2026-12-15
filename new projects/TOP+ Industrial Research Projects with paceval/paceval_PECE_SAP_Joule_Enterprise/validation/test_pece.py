import os,copy,unittest,tempfile,concurrent.futures
from pathlib import Path
from dataclasses import replace
from fractions import Fraction
from pece.core import *
from pece.native import Native,reference
from pece.audit import *
from pece.oracle import replay_result,likelihood_posterior
from examples.run_demo import demo_state

class Math(unittest.TestCase):
 def test_entire_endpoint_domain(self):
  for d in range(-12,13):
   for r in range(51,100):
    for a in (-1,0,1):self.assertEqual(posterior(d,r,a),likelihood_posterior(d,r,a))
 def test_monotonicity_and_conservative_rounding(self):
  s=demo_state()
  for d in range(-12,13):
   for a in (-1,0,1):
    ss=replace(s,d=d,lo=51,hi=99,a=a)
    for c in (0,1):
     l,h=bounds(ss,c);vals=[posterior(d,r,a) if c else 1-posterior(d,r,a) for r in range(51,100)]
     self.assertEqual((l,h),(min(vals),max(vals)));self.assertLessEqual(Fraction(ppm_floor(l),PPM),l)
 def test_exact_oracle_cases(self):
  s=demo_state()
  for d in (-4,0,2,4):
   for q in (1,300,956,957,1501):
    for a in (-1,0,1):
     ss=replace(s,d=d,a=a);p=Proposal('BUY',q,1,990000);self.assertEqual(exact(ss,p,1000),replay_result(ss,p,1000))
 def test_invalid_inputs(self):
  s=demo_state();p=Proposal('BUY',900,1,990000)
  for ss,pp in [(replace(s,budget=-1),p),(replace(s,lo=100),p),(replace(s,d=True),p),(s,replace(p,quantity=1.5)),(s,replace(p,claim=0)),(s,replace(p,confidence_ppm=1000001))]:
   with self.assertRaises(ValueError):exact(ss,pp,1000)
 def test_entropy_is_not_disagreement(self):
  H=lambda x:-x*math.log2(x)-(1-x)*math.log2(1-x)
  self.assertAlmostEqual(H(.99),H(.01));self.assertGreater(abs(.99-.01),.9)
 def test_risk_budget(self):
  s=replace(demo_state(),riskleft=1000);self.assertEqual(exact(s,Proposal('BUY',900,1,990000),1000)['decision'],'INVESTIGATE')

@unittest.skipUnless(os.environ.get('PACEVAL_LIB'),'PACEVAL_LIB absent: native tests not run')
class Integration(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.e=Native(os.environ['PACEVAL_LIB'])
 @classmethod
 def tearDownClass(cls):cls.e.close()
 def setUp(self):
  self.s=demo_state();self.p=Proposal('BUY',500,1,990000);self.k=Ed25519PrivateKey.generate();self.rk=Ed25519PrivateKey.generate();self.td=tempfile.TemporaryDirectory();self.path=Path(self.td.name)/'erp.sqlite';self.g=Gateway(self.path,pub(self.k),self.e.sha,self.rk);self.g.provision(self.s);self.c=issue(self.e,self.s,self.p,1000,self.k)
 def tearDown(self):self.g.close();self.td.cleanup()
 def test_source_attestation(self):
  sk=Ed25519PrivateKey.generate();att=attest_state(self.s,sk);c=issue(self.e,self.s,self.p,1000,self.k,att,pub(sk));replay(c,pub(self.k),self.e.sha,pub(sk))
  with self.assertRaises(Exception):replay(c,pub(self.k),self.e.sha,pub(self.rk))
  with self.assertRaises(ValueError):issue(self.e,replace(self.s,d=0),self.p,1000,self.k,att,pub(sk))
  g=Gateway(self.path,pub(self.k),self.e.sha,self.rk,pub(sk))
  try:
   with self.assertRaises(Exception):g.execute(self.c,self.p,self.s.tenant,self.s.agent,1001)
   g.execute(c,self.p,self.s.tenant,self.s.agent,1001)
  finally:g.close()
 def test_native_batch(self):
  rows=[row(replace(self.s,d=d,a=a),q) for d in range(-12,13) for a in (-1,0,1) for q in (300,956,957)]
  np.testing.assert_allclose(self.e.evaluate(rows),reference(rows),atol=2e-8,rtol=2e-12)
 def test_native_counterfactual(self):self.assertEqual(optimize(self.e,self.s),956)
 def test_query_proxy(self):
  self.assertTrue(math.isfinite(query_value(self.e,replace(self.s,d=2))));self.assertEqual(query_value(self.e,replace(self.s,a=1)),0)
 def test_valid_transaction_and_receipt(self):
  r=self.g.execute(self.c,self.p,self.s.tenant,self.s.agent,1001);b=self.c['payload'];self.assertEqual(self.g.state(self.s.tenant).budget,self.s.budget-500*self.s.pmax);self.assertEqual(verify_receipts([r],pub(self.rk),{b['id']:self.c},pub(self.k),self.e.sha,digest(r)),digest(r))
 def test_tamper(self):
  for field,val in [('decision','BLOCK'),('lower_ppm',999999),('alternative_qty',999)]:
   c=copy.deepcopy(self.c);c['payload']['result'][field]=val
   with self.assertRaises(Exception):replay(c,pub(self.k),self.e.sha)
   c=sign(c['payload'],self.k)
   with self.assertRaises(ValueError):replay(c,pub(self.k),self.e.sha)
 def test_wrong_signer_and_engine(self):
  with self.assertRaises(Exception):replay(self.c,pub(self.rk),self.e.sha)
  with self.assertRaises(ValueError):replay(self.c,pub(self.k),'0'*64)
 def test_identity_action_expiry(self):
  for p,t,actor,now in [(replace(self.p,quantity=501),self.s.tenant,self.s.agent,1001),(self.p,'other',self.s.agent,1001),(self.p,self.s.tenant,'other',1001),(self.p,self.s.tenant,self.s.agent,1061),(self.p,self.s.tenant,self.s.agent,999)]:
   with self.assertRaises(ValueError):self.g.execute(self.c,p,t,actor,now)
 def test_stale_and_replay(self):
  c2=issue(self.e,self.s,self.p,1000,self.k);self.g.execute(self.c,self.p,self.s.tenant,self.s.agent,1001)
  for c in (self.c,c2):
   with self.assertRaises(ValueError):self.g.execute(c,self.p,self.s.tenant,self.s.agent,1001)
 def test_blocked_certificate(self):
  for s,p in [(replace(self.s,supplier_ok=False),self.p),(self.s,replace(self.p,quantity=1000)),(replace(self.s,d=0),self.p)]:
   c=issue(self.e,s,p,1000,self.k)
   with self.assertRaises(ValueError):self.g.execute(c,p,s.tenant,s.agent,1001)
 def test_concurrent_single_commit(self):
  c2=issue(self.e,self.s,self.p,1000,self.k)
  def call(c):
   g=Gateway(self.path,pub(self.k),self.e.sha,self.rk)
   try:g.execute(c,self.p,self.s.tenant,self.s.agent,1001);return 1
   except ValueError:return 0
   finally:g.close()
  with concurrent.futures.ThreadPoolExecutor(2) as pool:self.assertEqual(sum(pool.map(call,[self.c,c2])),1)
 def test_truncation_with_pinned_head(self):
  r=self.g.execute(self.c,self.p,self.s.tenant,self.s.agent,1001)
  with self.assertRaises(ValueError):verify_receipts([],pub(self.rk),{},pub(self.k),self.e.sha,digest(r))
 def test_changed_policy(self):
  b=copy.deepcopy(self.c['payload']);b['policy_hash']='0'*64
  with self.assertRaises(ValueError):replay(sign(b,self.k),pub(self.k),self.e.sha)
 def test_fail_closed_native_mismatch(self):
  class Bad:
   formulas=FORMULAS;variables=VARS
   def evaluate(self,rows):return np.zeros((10,len(rows)))
  with self.assertRaises(RuntimeError):certify_math(Bad(),self.s,self.p,1000)

if __name__=='__main__':unittest.main()
