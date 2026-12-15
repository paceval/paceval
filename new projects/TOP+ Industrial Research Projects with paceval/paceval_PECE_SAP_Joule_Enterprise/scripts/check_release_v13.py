"""Repository self-check: release SHA file, core links and result provenance."""
from pathlib import Path
import hashlib,json,re,sys
ROOT=Path(__file__).resolve().parents[1]
MAN=ROOT/'SHA256SUMS.txt'
assert MAN.exists(),'run release packaging first'
checks=0
for line in MAN.read_text().splitlines():
 expected,rel=line.split('  ',1)
 p=ROOT/rel
 assert p.exists(),f'missing {rel}'
 assert hashlib.sha256(p.read_bytes()).hexdigest()==expected,f'hash mismatch {rel}'
 checks+=1
readme=(ROOT/'README.md').read_text()
links=re.findall(r'(?<!!)\[[^]]+\]\(([^)]+)\)',readme)+re.findall(r'!\[[^]]*\]\(([^)]+)\)',readme)
verified=0
for link in links:
 if link.startswith(('https://','http://','#')):continue
 assert (ROOT/link.split('#',1)[0]).exists(),f'broken README link: {link}'
 verified+=1
study=json.loads((ROOT/'results/sap_shadow_v13/report.json').read_text())
full=json.loads((ROOT/'results/native_reproduction_20261214/rerun_summary.json').read_text())
assert study['total_native_graph_outputs']==395772
assert full['original_repro_total_including_repeated_outputs']==19017954
assert study['dossiers_replayed_independently']==5
assert not study['purchase_transaction_created']
print(f'OK: {checks} release SHA checks, {verified} local README links, full native result lineage and no SAP purchase')
