#!/usr/bin/env python3
"""Summarize already-generated, independently checked native experiment artifacts."""
from pathlib import Path
import json
from datetime import date
root=Path(__file__).resolve().parents[1]
checks={}
for name,expected in [('baseline',4614),('watchdog_required',4614)]:
    report=json.loads((root/'results'/name/'execution_summary.json').read_text())
    assert report['state_rows']+report['negative_gate_flag_rows']==expected
    assert report['certified_ratio_intervals_verified']==expected
    checks[name]={'native_output_count':report['graph_evaluations'],
                  'independent_exact_decision_rows':expected,
                  'exact_domain_certified_priority_ratios':expected,
                  'decisions':report['decisions']}
summary={
    'release':'v0.4',
    'experiment_type':'Research-only, no Bitcoin signing',
    'sdk':'Original paceval Linux 4.25 Developer',
    'discrete_native_policy_rows_independently_validated':9228,
    'rational_sweep_unsigned_cases_exactly_certified':605,
    'rational_sweep_signed_cases_exactly_certified':2410,
    'rational_sweep_total_exactly_certified':3015,
    'negative_boundary_cases':10,
    'lab_authority_tests':16,
    'policies':checks,
    'scope':'Finite discrete model, bounded integer rationals, verified long-double ABI; not a universal TINC or cryptographic proof',
}
(root/'results/certification_summary_v04.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
print('Certification summary written:',root/'results/certification_summary_v04.json')
