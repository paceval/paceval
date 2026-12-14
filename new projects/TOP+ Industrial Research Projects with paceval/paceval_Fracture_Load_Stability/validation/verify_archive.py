import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import json,hashlib,pathlib
p=pathlib.Path(__file__).resolve().parents[1]
from scripts.prepare_assets import prepare
prepare()
m=[x for f in (p/'functions').glob('*manifest.json') for x in json.loads(f.read_text())]
for x in m:
 b=(p/'functions'/x['file']).read_bytes();assert hashlib.sha256(b).hexdigest()==x['sha256'];assert len(b.decode().rstrip('\n'))==x['characters']
r=[json.loads((p/'results'/f).read_text()) for f in ['summary.json','geometry_sensitivity.json','additional.json']];stats=[s for x in r for s in x['engine_stats']];print('Verified',len(m),'functions',sum(x['characters'] for x in m),'characters',sum(x.get('evaluations',0) for x in stats),'evaluations')
assert r[0]['energy_error']<1e-9 and r[2]['energy_error']<1e-9
assert abs(r[2]['equal_torsion_cases'][0]['VTR']-r[2]['equal_torsion_cases'][1]['VTR'])<1e-8
assert r[2]['tinc']['host_in_intervals']==8
