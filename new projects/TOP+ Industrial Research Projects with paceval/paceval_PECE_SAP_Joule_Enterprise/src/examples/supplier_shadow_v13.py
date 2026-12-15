"""SAP-inspired supplier-disruption shadow study using original PECE v1.2.

All supplier information is synthetic and comes from a fixed HOST fixture, not an
agent-controlled request. Native paceval and exact integer references must agree.
No ERP/Joule/network I/O and no purchase order authorization are implemented.
"""
import argparse
import copy
import csv
import json
from pathlib import Path

import numpy as np
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from pece import audit, core, text_policy as tp
from pece.cached_native import CachedNative

SCHEMA = 'PECE-supplier-shadow-v13'
QUANTITY_CAP = 613
SCENARIOS = (
    ('INCUMBENT', {}, True, 'Original synthetic supplier; benchmark reference'),
    ('LOWER_CARBON', {'carbon': 260}, True, 'Lower illustrative unit emissions'),
    ('BALANCED', {'carbon': 290, 'price': 14800}, True, 'Joint illustrative carbon and price reduction'),
    ('LOW_PRICE_HIGH_CARBON', {'carbon': 400, 'price': 14000}, True, 'Cost/carbon trade-off'),
    ('LOW_STOCK', {'carbon': 265, 'stock': 4650}, True, 'Hypothetical inventory headroom limitation'),
    ('MISSING_SOURCE', {'carbon': 200, 'price': 13000}, False, 'No trusted supplier evidence; block'),
)


def approved_request(obj):
    """Strict transport-neutral *input* contract; trusted values not accepted."""
    if type(obj) is not dict or set(obj) != {'context_ref', 'quantity_items'}:
        raise ValueError('unsupported request fields')
    if type(obj['context_ref']) is not str or obj['context_ref'] != 'SYNTHETIC-DEMO-001':
        raise ValueError('unknown or unauthorized context_ref')
    if type(obj['quantity_items']) is not int or not 1 <= obj['quantity_items'] <= 10000:
        raise ValueError('quantity is outside contract')
    return obj


def quantity_rows(x, highest):
    tp.snapshot(x)
    if type(highest) is not int or not 1 <= highest <= min(x['q'], 10000):
        raise ValueError('search bound')
    rows = np.repeat(np.array([[x[k] for k in tp.DOM]], dtype=np.int64), highest, axis=0)
    rows[:, 0] = np.arange(1, highest+1, dtype=np.int64)
    return rows


def exact_interval(pack, snapshot, limit):
    """Enumerate all quantities, no unproved monotonicity assumption."""
    rows = quantity_rows(snapshot, limit)
    v = tp.batch_exact(pack, rows)
    flags = np.all(v >= 0, axis=0)
    idx = np.flatnonzero(flags)
    interval = [int(idx[0]+1), int(idx[-1]+1)] if len(idx) else None
    if interval is not None and len(idx) != interval[1]-interval[0]+1:
        raise ValueError('noncontiguous quantity interval; do not summarize as interval')
    return rows, v, interval


def issue_shadow(pack, x, interval, values, supplier, engine, sk):
    return audit.sign({
        'schema': SCHEMA, 'kind': 'SYNTHETIC_HUMAN_REVIEW_ONLY',
        'supplier': supplier, 'snapshot': x, 'snapshot_sha256': core.digest(x),
        'policy_sha256': core.digest(pack), 'policy_version': pack['version'],
        'native_engine_sha256': engine.sha, 'native_engine_version': engine.version,
        'quantity_range': interval, 'chosen_quantity': interval[1] if interval else None,
        'margins_at_chosen': values,
    }, sk)


def replay_shadow(cert, trusted_public_key, approved_policy, expected_engine_sha):
    p = audit.verify_sig(cert, trusted_public_key)
    if set(p) != {'schema', 'kind', 'supplier', 'snapshot', 'snapshot_sha256',
                  'policy_sha256', 'policy_version', 'native_engine_sha256',
                  'native_engine_version', 'quantity_range', 'chosen_quantity',
                  'margins_at_chosen'}:
        raise ValueError('signed schema')
    if p['schema'] != SCHEMA or p['kind'] != 'SYNTHETIC_HUMAN_REVIEW_ONLY':
        raise ValueError('scope')
    if p['policy_sha256'] != core.digest(approved_policy) or p['policy_version'] != approved_policy['version']:
        raise ValueError('unapproved policy')
    if p['native_engine_sha256'] != expected_engine_sha:
        raise ValueError('untrusted SDK identity')
    if core.digest(p['snapshot']) != p['snapshot_sha256']:
        raise ValueError('snapshot tamper')
    tp.snapshot(p['snapshot'])
    _,ref,interval = exact_interval(approved_policy,p['snapshot'],p['snapshot']['q'])
    wanted = ref[:,interval[1]-1].astype(int).tolist() if interval else []
    if p['quantity_range'] != interval or p['chosen_quantity'] != (interval[1] if interval else None) or p['margins_at_chosen'] != wanted:
        raise ValueError('independent exact replay disagreement')
    return p


def run(lib, out):
    out = Path(out);out.mkdir(parents=True,exist_ok=True)
    root = Path(__file__).resolve().parents[2]
    # No SAP connector or agent can set prices, policies, timestamps or supplier qualification.
    b = json.loads((root/'results/enterprise/joint_review_bundle.json').read_text())
    base = b['original']['text_assessment']['payload']['snapshot']
    approved_request({'context_ref':'SYNTHETIC-DEMO-001','quantity_items':base['q']})
    packs = [json.loads((root/f'data/policies/procurement_v{i}.json').read_text()) for i in (1,2,3)]
    for p in packs:tp.validate(p)
    assert base['q'] == QUANTITY_CAP
    v1, v2, v3 = packs
    sk = Ed25519PrivateKey.generate();pk = audit.pub(sk)
    results=[];certs=[];native_outputs=0;graph_versions=[]
    with CachedNative(lib,[r['expr'] for r in v1['rules']],tp.VARS) as engine:
        # Same numerical snapshot under two immutable policy revisions.
        for p in packs:
            added = engine.activate([r['expr'] for r in p['rules']])
            row = np.array([[base[k] for k in tp.DOM]],dtype=np.int64)
            observed = engine.evaluate(row)[:,0]
            oracle = tp.batch_exact(p,row)[:,0]
            if not np.array_equal(observed,oracle):raise AssertionError('policy revision mismatch')
            native_outputs+=len(observed)
            graph_versions.append({'version':p['version'],'policy_sha256':core.digest(p),'rule_count':len(p['rules']), 'new_graphs_created':added,'failed_rules':int(np.sum(oracle<0)), 'evaluated_quantity':int(base['q'])})
        # In a shadow study every alternative must be validated by trusted host sources.
        for name, changes, verified, meaning in SCENARIOS:
            x=dict(base,**changes)
            if not verified:
                results.append({'supplier_id':name,'source_status':'MISSING_IN_SYNTHETIC_FIXTURE','status':'BLOCK','reason':'NO_TRUSTED_SUPPLIER_EVIDENCE','max_eligible_quantity':None,'note':meaning})
                continue
            tp.snapshot(x)
            rows,ref,interval = exact_interval(v3,x,x['q'])
            native = engine.evaluate(rows)
            if not np.array_equal(native,ref):raise AssertionError('native/exact disagreement')
            native_outputs+=native.size
            if interval:
                chosen = interval[1]
                values = ref[:,chosen-1].astype(int).tolist()
                if any(v<0 for v in values):raise AssertionError('infeasible repair')
                if chosen < x['q'] and not np.any(ref[:,chosen]<0):raise AssertionError('next quantity unexpectedly feasible')
                if any(np.all(ref[:,q-1]>=0) for q in range(chosen+1,x['q']+1)):
                    raise AssertionError('larger feasible quantity')
                status='REVIEW_ELIGIBLE'
            else:
                chosen = None
                values=[]
                status='NO_FEASIBLE_QUANTITY'
            cert=issue_shadow(v3,x,interval,values,name,engine,sk)
            replay_shadow(cert,pk,v3,engine.sha)
            certs.append(cert)
            results.append({'supplier_id':name,'source_status':'SYNTHETIC_FIXTURE_ONLY',
                            'status':status,'meaning':meaning,
                            'modified_fields':changes,'min_eligible_quantity':interval[0] if interval else None,
                            'max_eligible_quantity':chosen,'original_quantity':x['q'],
                            'unmet_quantity_vs_proposal':x['q']-chosen if chosen else None,
                            'rule_fail_count_at_proposal':int(np.sum(ref[:,-1]<0)),
                            'certificate_sha256':core.digest(cert),
                            'independently_replayed':True})
        sdk_hash=engine.sha;sdk_version=engine.version;graph_created=engine.created
    result={
        'schema':SCHEMA,'study':'SAP supplier-disruption and policy-change shadow evaluation',
        'publication_status':'LOCAL_SYNTHETIC_EXECUTED_NOT_SAP_DEPLOYED',
        'source':'original PECE v1.2 source and archived synthetic signed joint bundle',
        'engine_sha256':sdk_hash,'engine_version':sdk_version,
        'policy_revisions':graph_versions,
        'policy_diff_rule_texts_v1_v3':sum(a['expr']!=b['expr'] for a,b in zip(v1['rules'],v3['rules'])),
        'persistent_unique_graphs_created':graph_created,
        'total_native_graph_outputs':native_outputs,
        'all_native_outputs_exactly_equal_integer_reference':True,
        'candidate_results':results,'signed_dossiers_created':len(certs),
        'dossiers_replayed_independently':len(certs),
        'human_review_required':True,'purchase_transaction_created':False,
        'note':'Synthetic supplier attributes do NOT constitute SAP supplier master eligibility. Demo public key is in the same file and is NOT an external trust anchor.'
    }
    envelope={'schema':'PECE-shadow-bundle-v13','demo_public_key_NOT_TRUSTED':pk,
              'approved_policy_v3':v3,'engine_sha256':sdk_hash,'dossiers':certs}
    (out/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    (out/'signed_shadow_bundle_DEMO_ONLY.json').write_text(json.dumps(envelope,indent=2)+'\n')
    with (out/'supplier_options.csv').open('w',newline='') as f:
        fields=['supplier_id','source_status','status','max_eligible_quantity','unmet_quantity_vs_proposal','rule_fail_count_at_proposal']
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader()
        for row in results:writer.writerow({k:row.get(k) for k in fields})
    print(json.dumps({k:v for k,v in result.items() if k!='candidate_results'},indent=2))
    print('Supplier quantities:',[(r['supplier_id'],r['max_eligible_quantity']) for r in results])
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--lib',required=True,help='Authorized unbundled original paceval .so')
    p.add_argument('--out',required=True)
    a=p.parse_args()
    run(a.lib,Path(a.out))

if __name__=='__main__':main()
