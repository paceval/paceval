"""Read-only native SDK smoke test of an archived long graph; independent polynomial summation."""
import sys, pathlib, os, re, json, math
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
sys.path.insert(0,str(ROOT))
from engine import Engine
f=(ROOT/'functions/selected_energy_0000.txt').read_text().strip()
terms=re.findall(r'\(([-+0-9.eE]+)\)\*(u[xyz]|r[xyz])\*(u[xyz]|r[xyz])',f)
assert len(terms)==4200
names='ux uy uz rx ry rz'.split()
x=np.random.default_rng(42).normal(size=(8,6))*[.03,.03,.03,.002,.002,.002]
ref=np.array([math.fsum(float(c)*row[names.index(a)]*row[names.index(b)] for c,a,b in terms) for row in x])
e=Engine()
try:
 h=e.create([f],' '.join(names),True); v,lo,hi=e.batch(h,x); e.drop(h)
 error=float(np.max(abs(v[:,0]-ref)/np.maximum(1,abs(ref))))
 assert error<1e-10
 assert np.all((lo[:,0]<=ref)&(ref<=hi[:,0])), 'TINC failed to enclose independent reference'
 print(json.dumps({'sdk':e.version,'characters':len(f),'terms':len(terms),'points':len(x),'max_scaled_error':error,'reference_in_tinc':int(np.sum((lo[:,0]<=ref)&(ref<=hi[:,0]))),'max_interval_width':float(np.max(hi-lo))},indent=2))
finally:e.close()
