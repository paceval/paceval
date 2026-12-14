"""Reject malformed policies before any cryptographic or real-money action."""
from pathlib import Path
import subprocess, sys, os, tempfile, unittest
ROOT=Path(__file__).resolve().parents[1]
LIB=os.environ.get('PACEVAL_LIB','')
BINARY=ROOT/'.build/cryptoshield'
class PolicyNegative(unittest.TestCase):
    def test_bad_policies(self):
        examples=[
            '', 'normal 0 HH', 'normal 3 CHW', 'normal 0 CHWX',
            'normal 0 CHW additional','normal 0', 'normal 0 CHW\nrecovery 2 HL\nrecovery 2 HL\nrecovery 2 HL\nrecovery 2 HL\nrecovery 2 HL\nrecovery 2 HL\nrecovery 2 HL\nrecovery 2 HL'
        ]
        self.assertTrue(LIB and BINARY.is_file())
        with tempfile.TemporaryDirectory() as d:
            for i,example in enumerate(examples):
                file=Path(d)/f'bad_{i}.policy';file.write_text(example)
                r=subprocess.run([str(BINARY),LIB,str(file),d],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
                self.assertNotEqual(r.returncode,0,(example,r.stdout,r.stderr))
                self.assertIn('FAIL CLOSED',r.stderr)
if __name__=='__main__':unittest.main()
