"""Reuse immutable calculation objects across approved formula-pack revisions.
Single-threaded experiment: not a concurrent activation or production cache.
"""
from .native import Native
class CachedNative(Native):
 def __init__(self,path,formulas,variables):
  # The SDK owns these handles; do not delete the same handle twice.
  self.cache=None
  super().__init__(path,formulas,variables)
  self.cache=dict(zip(self.formulas,self.hs));self.created=len(self.hs)
  if len(self.cache)!=len(self.hs):
   self.cache=None;self.close();raise ValueError('initial formulas must be unique')
 def activate(self,formulas):
  formulas=tuple(formulas);new=0
  for f in formulas:
   if f not in self.cache:
    h=self.create(f.encode(),len(self.variables.split()),self.variables.encode(),False,None)
    if not h:raise RuntimeError('create failed')
    if self.err(h):self.delete(h);raise RuntimeError('create error')
    self.cache[f]=h;self.created+=1;new+=1
  self.formulas=formulas;self.hs=[self.cache[f] for f in formulas]
  return new
 def close(self):
  if self.cache is not None:
   self.hs=list(self.cache.values());self.cache=None
  super().close()
