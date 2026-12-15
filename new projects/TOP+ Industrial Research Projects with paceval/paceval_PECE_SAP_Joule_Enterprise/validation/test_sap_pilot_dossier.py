import copy,json,unittest
from pathlib import Path
from examples.sap_pilot_dossier import dossier

class PilotDossierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=json.loads((Path(__file__).resolve().parents[1]/'results/enterprise/joint_review_bundle.json').read_text())
        b=cls.bundle;cls.anchors=dict(keys=b['demo_keys'],registry=b['approved_policy_registry'],engine_sha=b['engine_sha'])
    def test_exact_case(self):
        d=dossier(self.bundle,self.anchors)
        self.assertEqual(d['changed_formula_count'],63)
        self.assertEqual(d['stages']['changed_policy']['failed_rule_count'],30)
        self.assertEqual(d['stages']['repaired']['quantity'],567)
        self.assertEqual(d['larger_quantities_checked'],46)
        self.assertEqual(d['next_quantity_failed_rules'],['S31-carbon'])
        self.assertFalse(d['external_transaction'])
    def test_modified_snapshot(self):
        b=copy.deepcopy(self.bundle);b['repaired']['text_assessment']['payload']['snapshot']['q']=568
        with self.assertRaises(Exception):dossier(b,self.anchors)
    def test_wrong_receipt(self):
        b=copy.deepcopy(self.bundle);b['receipt']['payload']['quantity']=568
        with self.assertRaises(Exception):dossier(b,self.anchors)
    def test_untrusted_registry(self):
        a=copy.deepcopy(self.anchors);a['registry']={}
        with self.assertRaises(Exception):dossier(self.bundle,a)
