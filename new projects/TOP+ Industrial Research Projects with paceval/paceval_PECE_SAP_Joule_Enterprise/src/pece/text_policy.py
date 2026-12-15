"""Textual quantitative rule packs. Narrow integer grammar, exact independent replay.
Not an authorization gateway: only signed numerical assessment, separate from PMDC v2.
"""
import ast, operator
from .core import digest, canonical
from .audit import sign, verify_sig
import numpy as np
DOM={'q':(1,10000),'price':(1,100000),'budget':(0,2000000000),'stock':(0,10000),'capacity':(0,30000),'exposure':(0,1000000000),'riskcap':(0,2000000000),'carbon':(0,10000),'carboncap':(0,200000000),'need':(1,10000)}
VARS=' '.join(DOM)
OPS={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul}
LIMIT=2**53-1

def expression(text):
 if type(text)!=str or len(text)>400 or not text.isascii():raise ValueError('expression length/encoding')
 tree=ast.parse(text,mode='eval').body
 def bounds(n):
  if isinstance(n,ast.Constant) and type(n.value)==int:lo=hi=n.value
  elif isinstance(n,ast.Name) and n.id in DOM:lo,hi=DOM[n.id]
  elif isinstance(n,ast.BinOp) and type(n.op) in OPS:
   a,b=bounds(n.left);c,d=bounds(n.right);v=[OPS[type(n.op)](x,y) for x in (a,b) for y in (c,d)];lo,hi=min(v),max(v)
  else:raise ValueError('unsupported expression node')
  if max(abs(lo),abs(hi))>LIMIT:raise ValueError('integer precision bound')
  return lo,hi
 bounds(tree);return tree

def calc(n,x):
 if isinstance(n,ast.Constant):return n.value
 if isinstance(n,ast.Name):return x[n.id]
 return OPS[type(n.op)](calc(n.left,x),calc(n.right,x))

def validate(pack):
 if set(pack)!={'schema','id','version','variables','rules'} or pack['schema']!='PECE-text-policy-1' or pack['variables']!=list(DOM) or type(pack['version'])!=int or type(pack['id'])!=str or not 1<=len(pack['rules'])<=512:raise ValueError('pack schema')
 ids=set();trees=[]
 for r in pack['rules']:
  if set(r)!={'id','unit','description','expr'} or not all(type(v)==str and v.isascii() for v in r.values()) or r['id'] in ids:raise ValueError('rule schema')
  ids.add(r['id']);trees.append(expression(r['expr']))
 canonical(pack);return trees

def snapshot(x):
 if set(x)!=set(DOM) or any(type(x[k])!=int or not lo<=x[k]<=hi for k,(lo,hi) in DOM.items()):raise ValueError('snapshot domain')
 return x

def exact(pack,x):
 snapshot(x);return [int(calc(t,x)) for t in validate(pack)]

def outcome(pack,values):
 # Do not compare unlike units to find a single "tightest" margin.
 failed=[r['id'] for r,v in zip(pack['rules'],values) if v<0]
 return {'quantitative_pass':not failed,'failed_rules':failed,'margins':values}

def issue(pack,x,values,engine,key,case_id):
 if exact(pack,x)!=values:raise ValueError('native/exact disagreement')
 return sign({'schema':'PECE-text-assessment-1','case_id':case_id,'policy_sha256':digest(pack),'policy_version':pack['version'],'snapshot':x,'snapshot_sha256':digest(x),'engine_version':engine.version,'engine_sha256':engine.sha,'assessment':outcome(pack,values)},key)

def replay(cert,keyhex,approved_packs):
 p=verify_sig(cert,keyhex)
 if set(p)!={'schema','case_id','policy_sha256','policy_version','snapshot','snapshot_sha256','engine_version','engine_sha256','assessment'} or p['schema']!='PECE-text-assessment-1':raise ValueError('schema')
 pack=approved_packs[p['policy_sha256']]
 if digest(pack)!=p['policy_sha256'] or pack['version']!=p['policy_version'] or digest(p['snapshot'])!=p['snapshot_sha256']:raise ValueError('binding')
 if canonical(outcome(pack,exact(pack,p['snapshot'])))!=canonical(p['assessment']):raise ValueError('replay mismatch')
 return p

def batch_exact(pack,rows):
 # Every intermediate is interval-checked to be exactly representable in binary64;
 # NumPy int64 arithmetic is exact on this domain. No SDK call here.
 trees=validate(pack)
 if rows.dtype!=np.int64 or rows.ndim!=2 or rows.shape[1]!=len(DOM):raise ValueError('batch type')
 for i,(lo,hi) in enumerate(DOM.values()):
  if np.any((rows[:,i]<lo)|(rows[:,i]>hi)):raise ValueError('batch domain')
 x=dict(zip(DOM,rows.T));return np.array([np.broadcast_to(calc(t,x),(len(rows),)) for t in trees],dtype=np.int64)
