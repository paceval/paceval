"""Linux x86-64 SDK 4.25 FFI. No silent fallback; graph-major output layout."""
import ctypes as C, hashlib, time
from pathlib import Path
import numpy as np
H=C.c_void_p; P=C.POINTER(C.c_double); I=C.POINTER(C.c_int)
FORMULAS=(
 '1/(1+exp(-d*ln(lo/(1-lo))-a*ln(19)))',
 '1/(1+exp(-d*ln(hi/(1-hi))-a*ln(19)))',
 'q*pmax', 'budget-q*pmax', 'cap-q', 'q-need',
 'q*value-q*pmax', 'riskleft-risk',
 '0.05+0.9*prob', 'prob*benefit-(1-prob)*loss-querycost',
)
VARS='d lo hi a q pmax budget cap need value riskleft risk prob benefit loss querycost'
class Native:
 def __init__(self,path,formulas=FORMULAS,variables=VARS):
  self.formulas=tuple(formulas);self.variables=variables
  self.path=Path(path).resolve(); self.sha=hashlib.sha256(self.path.read_bytes()).hexdigest(); self.lib=C.CDLL(str(self.path)); self.hs=[]; self.calls=0; self.outputs=0; self.seconds=0
  def b(n,r,args):
   f=getattr(self.lib,'pacevalLibrary_'+n);f.restype=r;f.argtypes=args;return f
  self.init=b('Initialize',C.c_bool,[C.c_char_p]);self.free=b('Free',C.c_bool,[]);self.create=b('CreateComputation',H,[C.c_char_p,C.c_ulong,C.c_char_p,C.c_bool,H]);self.err=b('GetIsError',C.c_bool,[H]);self.delete=b('DeleteComputation',C.c_bool,[H]);self.batch=b('dGetMultipleComputationsResultsExt',C.c_bool,[C.POINTER(H),C.c_ulong,P,C.c_ulong,P,P,P,I]);self.ver=b('GetComputationVersionString',C.c_int,[H,C.c_char_p]);
  if not self.init(None): raise RuntimeError('init failed')
  try:
   for f in self.formulas:
    h=self.create(f.encode(),len(self.variables.split()),self.variables.encode(),False,None)
    if h:self.hs.append(h)
    if not h or self.err(h):raise RuntimeError('create failed: '+f)
   buf=C.create_string_buffer(1024);self.ver(self.hs[0],buf);self.version=buf.value.decode()
  except Exception:self.close();raise
 def evaluate(self,rows):
  x=np.ascontiguousarray(rows,dtype=np.float64)
  if x.ndim!=2 or x.shape[1]!=len(self.variables.split()) or not len(x) or not np.isfinite(x).all():raise ValueError('bad inputs')
  m,n=len(self.hs),len(x);r=np.full((m,n),np.nan);e=np.full((m,n),-999,dtype=np.int32)
  t=time.perf_counter();bad=self.batch((H*m)(*self.hs),m,x.ctypes.data_as(P),n,r.ctypes.data_as(P),None,None,e.ctypes.data_as(I));self.seconds+=time.perf_counter()-t;self.calls+=1
  if bad or np.any(e) or not np.isfinite(r).all():raise RuntimeError(f'native evaluation failed: {np.unique(e)}')
  self.outputs+=m*n;return r
 def close(self):
  for h in self.hs:self.delete(h)
  self.hs=[];self.free()
 def __enter__(self):return self
 def __exit__(self,*args):self.close()

def reference(rows):
 x=np.asarray(rows,dtype=float);d,lo,hi,a,q,p,b,c,n,v,rl,r,pr,be,ls,qc=x.T
 def sig(z):return 1/(1+np.exp(-z))
 return np.array([sig(d*np.log(lo/(1-lo))+a*np.log(19)),sig(d*np.log(hi/(1-hi))+a*np.log(19)),q*p,b-q*p,c-q,q-n,q*v-q*p,rl-r,.05+.9*pr,pr*be-(1-pr)*ls-qc])
