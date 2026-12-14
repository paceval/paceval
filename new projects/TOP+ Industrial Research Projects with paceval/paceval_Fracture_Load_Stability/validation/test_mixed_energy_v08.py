"""Independent numerical invariants for the new (small) synthetic FE run."""
import hashlib,json,sys,unittest
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
class TestMixedEnergyV08(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.a=json.loads((ROOT/'results/mixed_load_small_mesh_v08.json').read_text())
    def test_compliance_identity_and_coupling(self):
        a=self.a;K=np.array(a['reduced_stiffness_Kred']);C=np.array(a['full_compliance_C']);F=np.array(a['mixed_test_load_N_Nmm']);q=np.array(a['generalized_displacement'])
        self.assertEqual(K.shape,(6,6));self.assertEqual(C.shape,(6,6))
        self.assertGreater(float(np.min(np.linalg.eigvalsh(K))),0)
        self.assertTrue(np.allclose(C@K,np.eye(6),atol=1e-8))
        self.assertTrue(np.allclose(q,C@F,atol=1e-9))
        self.assertAlmostEqual(.5*F@C@F,.5*q@K@q,places=8)
        self.assertAlmostEqual(.5*F@C@F,a['mixed_load_energy_Nmm_from_compliance'],places=8)
        self.assertAlmostEqual(.5*np.dot(F*F,np.diag(C)),a['diagonal_only_energy_Nmm'],places=8)
        self.assertGreater(abs(a['cross_term_energy_Nmm']),0.1)
    def test_graph_manifest_and_tinc_reference(self):
        a=self.a;self.assertEqual(len(a['formulas']),2)
        for item in a['formulas']:
            file=ROOT/'audit_v08_functions'/item['file']
            self.assertEqual(hashlib.sha256(file.read_bytes()).hexdigest(),item['sha256'])
            self.assertEqual(len(file.read_text().strip()),item['characters'])
            self.assertTrue(item['tinc_verified'])
        for v in a['native_verified'].values():
            self.assertEqual(v['reference_points'],8)
            self.assertEqual(v['reference_enclosed'],8)
if __name__=='__main__': unittest.main()
