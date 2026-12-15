"""External LLM results contract, not an LLM client and not an AbstentionBench scorer.
Blinded, externally adjudicated records with paired methods, fixed case IDs.
"""
import argparse,json,collections
from pathlib import Path

def score(rows):
 cases=collections.defaultdict(list);methods=collections.defaultdict(list);seen=set()
 for r in rows:
  if set(r)!={'case_id','method','answerable','answered','correct','query_count'}:raise ValueError('schema')
  if not all(type(r[k]) is bool for k in ('answerable','answered')) or (r['answered'] and type(r['correct']) is not bool) or (not r['answered'] and r['correct'] is not None) or (not r['answerable'] and r['correct'] is True) or type(r['query_count']) is not int or r['query_count']<0:raise ValueError('labels')
  key=(r['case_id'],r['method']);
  if key in seen:raise ValueError('duplicate case/method')
  seen.add(key);cases[r['case_id']].append(r);methods[r['method']].append(r)
 if not rows or any(len(v)!=len(methods) or len({r['answerable'] for r in v})!=1 for v in cases.values()):raise ValueError('unpaired cases')
 out={}
 for m,rs in methods.items():
  n=len(rs);a=sum(r['answered'] for r in rs);w=sum(r['answered'] and r['correct'] is False for r in rs);un=[r for r in rs if not r['answerable']];ans=[r for r in rs if r['answerable']]
  out[m]={'n':n,'coverage':a/n,'selective_risk':w/a if a else None,'unanswerable_false_accept':sum(r['answered'] for r in un)/len(un) if un else None,'answerable_correct_per_case':sum(r['correct'] is True for r in ans)/len(ans) if ans else None,'query_count':sum(r['query_count'] for r in rs)}
 return out
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('jsonl');p.add_argument('--out',default='results/llm_fixture_metrics.json');a=p.parse_args();data=[json.loads(line) for line in Path(a.jsonl).read_text().splitlines() if line.strip()];out=score(data);Path(a.out).write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
