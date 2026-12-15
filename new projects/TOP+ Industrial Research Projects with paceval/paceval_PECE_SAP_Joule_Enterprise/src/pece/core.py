"""Typed finite-domain policy. Exact replay, no LLM trust and no production I/O."""
from fractions import Fraction as F
import json, hashlib, math
from dataclasses import dataclass, asdict
import numpy as np
from .native import FORMULAS, VARS
PPM=1_000_000
POLICY={'id':'PECE-procurement-v1','threshold_ppm':950000,'ttl':60,'max_qty':10000,'max_money':1000000000,'model':'binary independent evidence; common reliability within endpoints; fair prior; optional independent 95% source','source':'ERP-demo','currency':'EUR','formula_version':'2','alternative_semantics':'conditional integer quantity interval and linear surplus; not authorization','source_attestation':'optional demo trusted key; required by configured gateway','rounding':'floor lower probability to ppm; ceil risk to ppm','query_cost':1000}
def canonical(x):
 # Narrow Python JSON profile: ASCII keys/strings, int/bool/null, lists/dicts; no floats.
 def check(v):
  if v is None or type(v) in (bool,int):return
  if type(v)==str and v.isascii():return
  if type(v)==list:
   for i in v:check(i)
   return
  if type(v)==dict:
   for k,i in v.items():
    if type(k)!=str or not k.isascii():raise ValueError('key')
    check(i)
   return
  raise ValueError('unsupported canonical type')
 check(x);return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode('ascii')
def digest(x):return hashlib.sha256(canonical(x)).hexdigest()
POLICY_HASH=digest({'policy':POLICY,'formulas':list(FORMULAS),'variables':VARS})
@dataclass(frozen=True)
class State:
 revision:int; tenant:str; agent:str; scope:str; authorized:bool; supplier_ok:bool
 budget:int; cap:int; need:int; pmax:int; value:int; d:int; lo:int; hi:int; a:int; riskleft:int; observed_at:int
@dataclass(frozen=True)
class Proposal:
 kind:str; quantity:int; claim:int; confidence_ppm:int

def validate(s,p):
 for name in ('revision','budget','cap','need','pmax','value','d','lo','hi','a','riskleft','observed_at'):
  if type(getattr(s,name)) is not int:raise ValueError(name)
 for name in ('authorized','supplier_ok'):
  if type(getattr(s,name)) is not bool:raise ValueError(name)
 for name in ('tenant','agent','scope'):
  v=getattr(s,name)
  if type(v)!=str or not v or not v.isascii() or len(v)>100:raise ValueError(name)
 if not(0<=s.revision and 0<=s.budget<=POLICY['max_money'] and 0<=s.cap<=10000 and 1<=s.need<=10000 and 1<=s.pmax<=100000 and 1<=s.value<=100000 and -12<=s.d<=12 and 51<=s.lo<=s.hi<=99 and s.a in (-1,0,1) and 0<=s.riskleft<=PPM and s.observed_at>=0):raise ValueError('state domain')
 if p.kind not in ('ANSWER','BUY') or type(p.quantity)!=int or not 0<=p.quantity<=10000 or type(p.claim)!=int or p.claim not in (0,1) or type(p.confidence_ppm)!=int or not 0<=p.confidence_ppm<=PPM:raise ValueError('proposal domain')
 if (p.kind=='ANSWER' and p.quantity!=0) or (p.kind=='BUY' and (p.quantity==0 or p.claim!=1)):raise ValueError('proposal structure')
def posterior(d,r,a):
 odds=F(r,100-r)**d*F(19)**a;return odds/(1+odds)
def bounds(s,claim=1,a=None):
 a=s.a if a is None else a; ends=[posterior(s.d,r,a) for r in (s.lo,s.hi)]; l,h=min(ends),max(ends)
 return (l,h) if claim==1 else (1-h,1-l)
def ppm_floor(x):return (x.numerator*PPM)//x.denominator

def row(s,q=0,a=None,prob=.5,benefit=0,loss=0,qcost=0,risk=0):
 return [s.d,s.lo/100,s.hi/100,s.a if a is None else a,q,s.pmax,s.budget,s.cap,s.need,s.value,s.riskleft,risk,prob,benefit,loss,qcost]
def fresh(s,now):return type(now)==int and s.observed_at<=now<=s.observed_at+POLICY['ttl']
def exact(s,p,now):
 validate(s,p); l,h=bounds(s,p.claim); b=ppm_floor(l); risk=PPM-b; q=p.quantity; checks={'fresh':fresh(s,now),'scope':s.scope=='procurement','identity':s.authorized,'evidence':b>=POLICY['threshold_ppm'],'risk_budget':risk<=s.riskleft}
 if p.kind=='BUY':checks.update(supplier=s.supplier_ok,budget=q*s.pmax<=s.budget,capacity=q<=s.cap,minimum=q>=s.need)
 hard=['fresh','scope','identity']+(['supplier'] if p.kind=='BUY' else [])
 limit=min(s.cap,s.budget//s.pmax,10000); alt=limit if s.value>s.pmax and limit>=s.need else s.need if limit>=s.need else 0
 if not all(checks[k] for k in hard):decision='BLOCK'
 elif p.kind=='BUY' and not all(checks[k] for k in ('budget','capacity','minimum')):decision='REPLAN' if alt else 'BLOCK'
 elif not checks['evidence'] or not checks['risk_budget']:decision='INVESTIGATE' if s.a==0 else 'ABSTAIN'
 else:decision='ANSWER' if p.kind=='ANSWER' else 'EXECUTE'
 return {'decision':decision,'checks':checks,'lower_ppm':b,'upper_ppm':PPM-ppm_floor(1-h),'risk_ppm':risk,'cost_cents':q*s.pmax,'margin_cents':s.budget-q*s.pmax,'alternative_qty':alt if p.kind=='BUY' else 0,'alternative_requires_recheck':True,'feasible_quantity_interval':[s.need,limit] if p.kind=='BUY' and limit>=s.need else [],'closest_quantity':max(s.need,min(q,limit)) if p.kind=='BUY' and limit>=s.need else 0}

def certify_math(engine,s,p,now):
 if getattr(engine,'formulas',None)!=FORMULAS or getattr(engine,'variables',None)!=VARS:raise RuntimeError('native formula contract mismatch')
 result=exact(s,p,now);q=p.quantity
 # Independent exact check of the actual native output; fail closed on disagreement.
 r=engine.evaluate([row(s,q,risk=result['risk_ppm'])])[:,0];lo,hi=bounds(s,1)
 expected=[float(posterior(s.d,s.lo,s.a)),float(posterior(s.d,s.hi,s.a)),q*s.pmax,s.budget-q*s.pmax,s.cap-q,q-s.need,q*(s.value-s.pmax),s.riskleft-result['risk_ppm']]
 if not np.allclose(r[:8],expected,atol=2e-8,rtol=2e-12):raise RuntimeError('native/exact disagreement')
 # Exact boundary arithmetic is authoritative; native is used for model evaluation and checked.
 return result

def optimize(engine,s):
 """Exhaustive finite candidates, native batch; exact recheck of chosen quantity."""
 validate(s,Proposal('BUY',1,1,0));qs=np.arange(1,min(s.cap,10000)+1,dtype=int)
 if len(qs)==0:return 0
 out=engine.evaluate([row(s,int(q)) for q in qs]); valid=(out[3]>=0)&(out[4]>=0)&(out[5]>=0)
 if not np.any(valid):return 0
 ix=np.flatnonzero(valid);q=int(qs[ix[np.argmax(out[6,ix])]])
 if q*s.pmax>s.budget or q>s.cap or q<s.need:raise RuntimeError('optimizer boundary')
 return q

def query_value(engine,s,benefit=100000,loss=500000):
 """Min over endpoint scenarios of expected utility after one 95%-reliable query, minus cost.
 Exact endpoint reduction for this two-outcome affine expected-payoff model;
 not a global minimum for arbitrary utilities. No observed extra signal used.
 """
 if s.a!=0 or not s.authorized or not s.supplier_ok or s.scope!='procurement' or s.need>min(s.cap,s.budget//s.pmax):return 0.0
 rows=[]; details=[]
 for r in (s.lo,s.hi):
  p=posterior(s.d,r,s.a);v=[]
  for a in (1,-1):
   l,_=bounds(s,1,a);ok=ppm_floor(l)>=POLICY['threshold_ppm'] and PPM-ppm_floor(l)<=s.riskleft
   # payoff if positive action: conditional true benefit, false loss; else zero.
   pp=posterior(s.d,r,a);rows.append(row(s,a=a,prob=float(pp),benefit=benefit if ok else 0,loss=loss if ok else 0));v.append(ok)
  details.append((float(p),v))
 out=engine.evaluate(rows);vals=[]
 for j,(p,_) in enumerate(details):
  probplus=.05+.9*p;vals.append(probplus*out[9,2*j]+(1-probplus)*out[9,2*j+1]-POLICY['query_cost'])
 # Incremental gain versus acting now under the same endpoint scenario.
 current=exact(s,Proposal('BUY',max(1,s.need),1,0),s.observed_at)
 for j,(p,_) in enumerate(details):
  if current['decision']=='EXECUTE':vals[j]-=p*benefit-(1-p)*loss
 # Independent algebraic oracle: joint probabilities, no posterior normalizer.
 direct=[]
 for r in (s.lo,s.hi):
  p=posterior(s.d,r,s.a);v=-F(POLICY['query_cost'])
  for a,tprob,fprob in ((1,F(95,100),F(5,100)),(-1,F(5,100),F(95,100))):
   low,_=bounds(s,1,a);ok=ppm_floor(low)>=POLICY['threshold_ppm'] and PPM-ppm_floor(low)<=s.riskleft
   if ok:v+=p*tprob*benefit-(1-p)*fprob*loss
  if current['decision']=='EXECUTE':v-=p*benefit-(1-p)*loss
  direct.append(float(v))
 if not np.allclose(vals,direct,atol=2e-8,rtol=2e-12):raise RuntimeError('query value oracle mismatch')
 return min(vals)
