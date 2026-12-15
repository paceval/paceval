"""Offline Joule pilot review dossier from a joint review bundle, no SAP calls.
Demo trust must be explicitly selected; production trust provisioning is not implemented.
"""
import argparse, json
from pathlib import Path
from pece import core, audit, text_policy as tp
from pece.joint_review import replay_joint

def require(ok, message):
    if not ok: raise ValueError(message)

def dossier(b, anchors):
    keys, registry, sha = (anchors[k] for k in ('keys','registry','engine_sha'))
    records = {}
    for name in ('original','changed_policy','repaired'):
        source, p, t = replay_joint(b[name], keys, registry, sha)
        pack = registry[t['policy_sha256']]
        records[name] = dict(source=source, pmdc=p, assessment=t, pack=pack)
    old, new, fixed = (records[k] for k in ('original','changed_policy','repaired'))
    x, y, z = (r['assessment']['snapshot'] for r in (old,new,fixed))
    require(x==y, 'policy impact requires identical numeric inputs')
    require({k:v for k,v in y.items() if k!='q'}=={k:v for k,v in z.items() if k!='q'}, 'repair changed nonquantity inputs')
    require(new['assessment']['policy_sha256']==fixed['assessment']['policy_sha256'], 'repair policy changed')
    require(z['q'] < y['q'], 'not downward repair')
    old_rules={r['id']:r for r in old['pack']['rules']}
    new_rules={r['id']:r for r in new['pack']['rules']}
    require(old_rules.keys()==new_rules.keys(), 'rule IDs changed')
    require(all(old_rules[k]['unit']==new_rules[k]['unit'] for k in old_rules), 'unit changed')
    old_m=dict(zip(old_rules,old['assessment']['assessment']['margins']))
    new_m=dict(zip(new_rules,new['assessment']['assessment']['margins']))
    repaired_m=dict(zip(new_rules,fixed['assessment']['assessment']['margins']))
    diffs=[dict(rule=k, unit=new_rules[k]['unit'], old_expression=old_rules[k]['expr'], new_expression=new_rules[k]['expr'], original_margin=old_m[k], changed_margin=new_m[k], repaired_margin=repaired_m[k]) for k in new_rules if old_rules[k]['expr']!=new_rules[k]['expr'] or new_m[k]<0]
    # The existing proof is affine; check every integer between repair and original
    # (finite exact enumeration, independent of native code, no monotonicity assumption).
    require(all(v>=0 for v in repaired_m.values()), 'repair infeasible')
    pack=fixed['pack']; trees=tp.validate(pack)
    def margins(q):
        x=tp.snapshot(dict(z,q=q));return [tp.calc(t,x) for t in trees]
    for q in range(z['q']+1,y['q']+1):
        require(any(v<0 for v in margins(q)), 'larger feasible quantity exists')
    edge=[r['id'] for r,v in zip(pack['rules'],margins(z['q']+1)) if v<0]
    rec=audit.verify_sig(b['receipt'],keys['receipt'])
    require(rec['kind']=='SUBMITTED_FOR_HUMAN_REVIEW_NOT_PURCHASE' and rec['joint_hash']==core.digest(b['repaired']) and rec['policy_sha256']==fixed['assessment']['policy_sha256'] and rec['pmdc_id']==fixed['pmdc']['id'] and rec['quantity']==z['q'] and rec['before_revision']==fixed['pmdc']['state']['revision'] and rec['after_revision']==rec['before_revision']+1 and fixed['pmdc']['issued_at']<=rec['time']<=fixed['pmdc']['expires_at'], 'receipt binding')
    summaries={k:dict(quantity=r['assessment']['snapshot']['q'], policy_version=r['assessment']['policy_version'],policy_sha256=r['assessment']['policy_sha256'], quantitative_pass=r['assessment']['assessment']['quantitative_pass'], failed_rule_count=len(r['assessment']['assessment']['failed_rules']), epistemic_lower_ppm=r['pmdc']['result']['lower_ppm'], core_decision=r['pmdc']['result']['decision']) for k,r in records.items()}
    return dict(schema='PECE-pilot-review-dossier-1',synthetic=True,external_transaction=False,snapshot=x,stages=summaries,changed_formula_count=sum(old_rules[k]['expr']!=new_rules[k]['expr'] for k in old_rules),rule_differences=diffs,larger_quantities_checked=y['q']-z['q'],next_quantity_failed_rules=edge,receipt=rec,decision='HUMAN_REVIEW_ONLY')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('bundle',type=Path);p.add_argument('--out',type=Path,required=True);g=p.add_mutually_exclusive_group(required=True);g.add_argument('--demo',action='store_true');g.add_argument('--anchors',type=Path);a=p.parse_args()
    b=json.loads(a.bundle.read_text());anchors=dict(keys=b['demo_keys'],registry=b['approved_policy_registry'],engine_sha=b['engine_sha']) if a.demo else json.loads(a.anchors.read_text());d=dossier(b,anchors);d['trust_mode']='IN_BUNDLE_DEMO_ONLY' if a.demo else 'CALLER_SUPPLIED_ANCHORS';a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(d,indent=2)+'\n');print(json.dumps({k:v for k,v in d.items() if k not in ('rule_differences','snapshot','receipt')},indent=2));print('No SAP or LLM call; no purchase authorization.')
if __name__=='__main__':main()
