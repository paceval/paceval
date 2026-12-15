"""Independent second iteration: activate new JSON formula versions in one SDK session."""
import argparse,json,time
from pathlib import Path
import numpy as np
from pece.cached_native import CachedNative
from pece.text_policy import *

def main():
 p=argparse.ArgumentParser();p.add_argument('--lib',required=True);p.add_argument('--out',default='results/enterprise');a=p.parse_args();out=Path(a.out)
 packs=[json.loads(Path(f'data/policies/procurement_v{i}.json').read_text()) for i in (1,2,3)];rows=np.load(out/'snapshots.npy');form=lambda p:[r['expr'] for r in p['rules']]
 for pack in packs:validate(pack)
 records=[];t=time.perf_counter()
 with CachedNative(a.lib,form(packs[0]),VARS) as en:
  for i in (0,1,2,0):
   start=time.perf_counter();new=en.created if not records else en.activate(form(packs[i]));activate=time.perf_counter()-start
   ref=np.load(out/f'margins_v{i+1}.npy');r=en.evaluate(rows);assert np.array_equal(r,ref)
   records.append(dict(version=i+1,new_graphs=new,reused_graphs=len(form(packs[i]))-new,cumulative_unique_graphs=en.created,outputs=int(r.size),exact_matches=int(np.sum(r==ref)),activation_seconds=activate))
  total=en.created
 report=dict(activations=records,full_recreate_graphs=sum(len(form(packs[i])) for i in (0,1,2,0)),unique_created=total,elapsed_seconds=time.perf_counter()-t,rollback_exact=True,output_count=sum(r['outputs'] for r in records))
 (out/'cache_report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
