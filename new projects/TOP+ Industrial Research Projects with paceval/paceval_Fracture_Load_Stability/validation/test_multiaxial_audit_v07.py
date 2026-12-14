"""Independent checks of the V0.7 replay of archived V0.6 FE results."""
import json, math, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from multiaxial_audit_v07 import reference, formulas, MODES

class TestV07Audit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a,cls.b=json.loads((ROOT/'results/additional.json').read_text())['equal_torsion_cases']
    def test_exact_equal_torsion(self):
        self.assertAlmostEqual(self.a['VTR'],self.b['VTR'],delta=1e-8)
    def test_ratios_document_nonidentifiability(self):
        r=reference(self.a,self.b)['ratios']
        self.assertAlmostEqual(r[5],1,delta=1e-9)
        self.assertGreater(r[3],1.6)
        self.assertLess(r[0],1.0) # not uniformly stronger
        self.assertLess(r[4],1.0) # bending Y counterexample
    def test_energy_identity(self):
        r=reference(self.a,self.b)
        for i in range(6):
            self.assertAlmostEqual(r['energies_A'][i], .5 * (100 if i<3 else 1000)**2 / self.a['stiffness'][i],delta=1e-10)
    def test_graph_manifest_unique_and_references(self):
        variables,expressions=formulas()
        self.assertEqual(len(expressions),20)
        self.assertEqual(len(set(n for n,_ in expressions)),20)
        self.assertEqual(len(variables),20)
        self.assertTrue(all('kA' in expr or 'kB' in expr or 'vB' in expr for _,expr in expressions))
    def test_no_strength_claims(self):
        p=json.loads((ROOT/'results/multiaxial_audit_v07.json').read_text())
        self.assertIn('NOT failure',p['label'])
        self.assertIn(p['sdk']['status'],('not_run','run_verified'))
    def test_perturbation_property_of_energy(self):
        r=reference(self.a,self.b)
        doubled=reference({**self.a,'stiffness':[2*v for v in self.a['stiffness']]},self.b)
        for a,b in zip(r['energies_A'],doubled['energies_A']): self.assertAlmostEqual(a/b,2,delta=1e-9)

if __name__=='__main__':unittest.main()
